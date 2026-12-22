#!/usr/bin/env python3
"""Frame-based editing with packed Blender scenes, FFmpeg and an optional WAV score."""

import argparse
import functools
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def child(root, name):
    require(isinstance(name, str) and name and not Path(name).is_absolute(),
            f"Expected a relative project file, got {name!r}")
    p = (root / name).resolve()
    require(p.is_relative_to(root) and p.is_file(), f"Missing or external input: {name!r}")
    return p


def line(value):
    require(isinstance(value, str) and value.strip() and value.isprintable(),
            f"Expected nonempty, single-line text, got {value!r}")


def positive(value):
    return type(value) is int and value > 0


def read_timeline(path):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    require(isinstance(doc, dict), "Expected a JSON object")
    fields = {"title", "fps", "width", "height", "samples", "music", "shots"}
    require(not (doc.keys() - fields), f"Unknown fields: {doc.keys() - fields}")
    line(doc.get("title"))
    for name in ("width", "height", "fps", "samples"):
        require(positive(doc.get(name)), f"Invalid {name}, expected a positive integer")
    require(doc["width"] % 2 == doc["height"] % 2 == 0, "H.264 needs even dimensions")
    if "music" in doc:
        line(doc["music"])
    require(isinstance(doc.get("shots"), list) and doc["shots"], "No shots")
    ids = set()
    for shot in doc["shots"]:
        require(isinstance(shot, dict), "Expected shot objects")
        extra = shot.keys() - {"id", "title", "first", "frames", "blend", "scene"}
        require(not extra, f"Unknown shot fields: {extra}")
        key = shot.get("id")
        require(isinstance(key, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", key)
                and key not in ids, f"Duplicate or invalid shot ID: {key!r}")
        ids.add(key)
        for name in ("title", "blend"):
            line(shot.get(name))
        if "scene" in shot:
            line(shot["scene"])
        require(shot["blend"].endswith(".blend"), f"{key}: expected .blend")
        require(positive(shot.get("frames")) and positive(shot.get("first")),
                f"{key}: first and frames must be positive integers")
    return doc


def cuts(doc):
    start = 0
    for shot in doc["shots"]:
        end = start + shot["frames"]
        yield start, end, shot
        start = end


def select(doc, keys):
    unknown = set(keys) - {s["id"] for s in doc["shots"]}
    require(not unknown, f"Unknown shots: {sorted(unknown)}")
    return [s for s in doc["shots"] if not keys or s["id"] in keys]


def total(doc):
    return sum(s["frames"] for s in doc["shots"])


def score(root, doc):
    if "music" not in doc:
        return None
    path = child(root, doc["music"])
    with wave.open(str(path), "rb") as audio:
        count = math.ceil(total(doc) * audio.getframerate() / doc["fps"])
        require(audio.getnframes() >= count, "Score too short for this edit")
        audio.setpos(count-1)
        require(audio.readframes(1), "Truncated WAV")
    return path


def plan(doc):
    for a, b, shot in cuts(doc):
        print(f'{a:6d}..{b-1:<6d} {a/doc["fps"]:8.3f}s  {shot["id"]}  {shot["title"]}')
    print(f'{total(doc)} frames at {doc["fps"]} fps, {total(doc)/doc["fps"]:.6f} s')


@functools.cache
def ffmpeg():
    try:
        import imageio_ffmpeg
    except ImportError:
        binary = shutil.which("ffmpeg")
        require(binary, "Install imageio-ffmpeg or put FFmpeg on PATH")
        return binary
    return imageio_ffmpeg.get_ffmpeg_exe()


def ff(*args):
    args = [str(s) for s in args]
    proc = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-nostats", "-xerror", *args],
                          text=True, encoding="utf-8", errors="replace", capture_output=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr[-1600:])
    return proc.stdout, proc.stderr


def validate(path, doc, frames, master=False):
    args = ["-i", path, "-map", "0:v:0"]
    if master:
        args.extend(["-vf", "blackdetect=d=0.20,freezedetect=n=-60dB:d=0.5"])
        if "music" in doc:
            args.extend(["-map", "0:a:0", "-af", "ebur128=peak=true:framelog=verbose"])
    report, log = ff(*args, "-fps_mode", "passthrough", "-progress", "pipe:1", "-f", "null", "-")
    header = log.split("Stream mapping:")[0]
    video = next((v for v in header.splitlines() if "Video: h264" in v), "")
    require(re.search(rf'\b{doc["width"]}x{doc["height"]}\b', video)
            and re.search(rf'(?<![\d.]){doc["fps"]} fps\b', video), f"Format mismatch: {video}")
    numbers = re.findall(r"^frame=(\d+)", report, re.M)
    require(numbers and int(numbers[-1]) == frames, f"{path.name}: expected {frames} frames")
    if master:
        times = re.findall(r"Chapter #0:\d+: start ([\d.]+), end ([\d.]+)", header)
        require(len(times) == len(doc["shots"]), "Chapter count mismatch")
        for (a, b), (start, end, shot) in zip(times, cuts(doc)):
            require(abs(float(a)-start/doc["fps"]) < .002 and
                    abs(float(b)-end/doc["fps"]) < .002, f"Chapter boundary: {shot['id']}")
        if "music" in doc:
            require("Audio: aac" in header and "48000 Hz" in header, "Expected 48 kHz AAC")
        match = re.search(r"Duration: (\d+):(\d+):([\d.]+)", header)
        require(match, "No duration reported")
        duration = sum(float(x)*scale for x, scale in zip(match.groups(), (3600, 60, 1)))
        require(abs(duration - frames/doc["fps"]) <= 0.02, "Duration mismatch")
        for v in log.splitlines():
            if "black_start:" in v or "freeze_start:" in v:
                print("REVIEW", v)
        if "Summary:" in log:
            print(log.rsplit("Summary:", 1)[1].split("[out#")[0].strip())
        print(f"OK {frames} frames, {duration:.2f} s, sha256={digest(path)}")


def recipe(doc, shot, source_hash):
    # Neither score changes nor reordering invalidate the rendered pixels.
    inputs = {k: doc[k] for k in ("fps", "width", "height", "samples")}
    inputs.update({k: shot[k] for k in ("first", "frames", "scene") if k in shot})
    inputs.update(blend=source_hash, renderer=digest(__file__))
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def clip(root, shot, fingerprint):
    return root / "build" / "clips" / f'{shot["id"]}-{fingerprint[:16]}.mp4'


def receipt(path):
    return path.with_suffix(".json")


def cached(path, doc, shot, fingerprint):
    if not (path.is_file() and receipt(path).is_file()):
        return False
    try:
        info = json.loads(receipt(path).read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        return False
    if info != {"recipe": fingerprint, "sha256": digest(path)}:
        return False
    validate(path, doc, shot["frames"])
    return True


def accept(tmp, path, doc, shot, fingerprint, expected):
    require(digest(tmp) == expected, f"{shot['id']}: transfer checksum mismatch")
    validate(tmp, doc, shot["frames"])
    # Only this content-addressed cache is replaceable. Masters are kept separately.
    path.parent.mkdir(parents=True, exist_ok=True)
    info = tmp.with_suffix(".receipt")
    info.write_text(json.dumps({"recipe": fingerprint, "sha256": expected}), encoding="utf-8")
    os.replace(tmp, path)
    os.replace(info, receipt(path))


def setup_gpu(bpy, scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (TypeError, RuntimeError):
            continue
        devices = [d.name for d in prefs.devices if d.type == backend]
        if devices:
            for dev in prefs.devices:
                dev.use = dev.type == backend
            scene.cycles.device = "GPU"
            print(backend, devices, flush=True)
            return
    raise RuntimeError("No usable OptiX/CUDA device, refusing CPU fallback")


def render(root, doc, shot, gpu=False, preview=False):
    src = child(root, shot["blend"])
    fingerprint = recipe(doc, shot, digest(src))
    dst = clip(root, shot, fingerprint)
    if not preview and cached(dst, doc, shot, fingerprint):
        print("Reusing", dst.name)
        return dst
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    scene = bpy.data.scenes[shot["scene"]] if "scene" in shot else bpy.context.scene
    start = shot["first"]
    stop = start + shot["frames"]
    require(scene.frame_start <= start and stop-1 <= scene.frame_end,
            f'{shot["id"]}: source interval outside scene')
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = min(4, doc["samples"]) if preview else doc["samples"]
    if gpu:
        setup_gpu(bpy, scene)
    r = scene.render
    r.resolution_percentage = 100
    r.resolution_x, r.resolution_y = doc["width"], doc["height"]
    r.pixel_aspect_x = r.pixel_aspect_y = r.fps_base = 1.0
    r.fps = doc["fps"]
    r.use_border = False
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG" if preview else "BMP"
    r.image_settings.color_mode = "RGB"
    r.use_file_extension = True
    if preview:
        dest = root / "build" / "previews" / dst.stem
        dest.mkdir(parents=True, exist_ok=True)
        r.resolution_percentage = min(100, max(1, 96000 // r.resolution_x))
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent if not preview else dest) as tmp:
        frames = sorted({start, (start+stop-1)//2, stop-1}) if preview else range(start, stop)
        for i, frame in enumerate(frames):
            scene.frame_set(frame)
            filename = dest / f"{frame:06}.png" if preview else Path(tmp)/f"{i:06}.bmp"
            r.filepath = str(filename)
            bpy.ops.render.render(write_still=True, scene=scene.name)
            require(filename.is_file(), f"Missing frame {frame}")
            print("FRAME", shot["id"], frame, flush=True)
        if preview:
            print("Preview", dest)
            return dest
        result = Path(tmp)/"take.mp4"
        ff("-framerate", doc["fps"], "-start_number", 0, "-i", Path(tmp)/"%06d.bmp",
           "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
           "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
           "-c:v", "libx264", "-preset", "fast", "-crf", 14, "-an", "-movflags", "+faststart", result)
        require(recipe(doc, shot, digest(src)) == fingerprint, "Scene changed during rendering")
        accept(result, dst, doc, shot, fingerprint, digest(result))
    return dst


def escape(text):
    return re.sub(r"([\\;=#])", r"\\\1", text)


def assemble(root, doc, dst):
    require(dst.suffix.lower() == ".mp4" and not dst.exists(), "Choose a fresh .mp4 output")
    music = score(root, doc)
    files, chapters, hashes = [], [";FFMETADATA1"], {}
    for start, end, shot in cuts(doc):
        src = child(root, shot["blend"])
        if src not in hashes:
            hashes[src] = digest(src)
        key = recipe(doc, shot, hashes[src])
        path = clip(root, shot, key)
        require(cached(path, doc, shot, key), f'Missing or stale take: {shot["id"]}')
        files.append(f"file '{path.name}'")
        files.append(f'duration {(end-start)/doc["fps"]:.9f}')
        chapters.extend(["[CHAPTER]", f'TIMEBASE=1/{doc["fps"]}', f"START={start}",
                         f"END={end}", "title=" + escape(shot["title"])])
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        meta = Path(tmp)/"chapters.txt"
        meta.write_text("\n".join(chapters)+"\n", encoding="utf-8")
        result = Path(tmp)/"film.mp4"
        with tempfile.NamedTemporaryFile(mode="w", dir=root/"build"/"clips", suffix=".ffconcat",
                                         encoding="utf-8") as listing:
            listing.write("\n".join(files)+"\n")
            listing.flush()
            args = ["-f", "concat", "-safe", 1, "-i", listing.name, "-f", "ffmetadata", "-i", meta]
            if music:
                seconds = total(doc)/doc["fps"]
                args.extend(["-i", music, "-map", "2:a:0", "-af", f"atrim=duration={seconds:.9f}",
                             "-c:a", "aac", "-ar", "48000", "-b:a", "256k"])
            ff(*args, "-map", "0:v:0", "-map_chapters", 1, "-metadata", "title="+doc["title"],
               "-c:v", "copy", "-movflags", "+faststart", result)
        validate(result, doc, total(doc), master=True)
        os.link(result, dst)
    print("Saved", dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest="action", required=True)
    for name in ("plan", "preview", "render", "assemble", "check"):
        p = commands.add_parser(name)
        p.add_argument("timeline", type=Path)
        if name in ("preview", "render"):
            p.add_argument("--shot", action="append", default=[])
            p.add_argument("--gpu", action="store_true")
        if name in ("assemble", "check"):
            p.add_argument("movie", type=Path)
    args = ap.parse_args()
    root = args.timeline.resolve().parent
    doc = read_timeline(args.timeline)
    if args.action == "plan":
        plan(doc)
    elif args.action == "assemble":
        assemble(root, doc, args.movie.absolute())
    elif args.action == "check":
        validate(args.movie, doc, total(doc), master=True)
    else:
        for shot in select(doc, args.shot):
            render(root, doc, shot, gpu=args.gpu, preview=args.action == "preview")


if __name__ == "__main__":
    main()
