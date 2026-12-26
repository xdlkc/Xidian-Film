"""Streaming frame and audio checks shared by both continuous tours."""
import re
import subprocess
import wave

import imageio_ffmpeg
import numpy as np

PIXELS = 224 * 96


def adjacent_changes(stream, frames, batch=32):
    """Read buffered gray8 frames and include each cross-batch pair exactly once."""
    if frames < 1 or batch < 1:
        raise ValueError("Expected positive frame and batch counts")
    changes = np.empty(frames - 1, dtype=np.float64)
    previous = None
    for start in range(0, frames, batch):
        count = min(batch, frames - start)
        raw = stream.read(count * PIXELS)
        if len(raw) != count * PIXELS:
            raise ValueError(f"Truncated video at frame {start + len(raw) // PIXELS + 1}")
        block = np.frombuffer(raw, dtype=np.uint8).reshape(count, PIXELS).astype(np.int16)
        if previous is not None:
            changes[start - 1] = np.abs(block[0] - previous).mean()
        changes[start:start + count - 1] = np.abs(np.diff(block, axis=0)).mean(axis=1)
        previous = block[-1].copy()
    if stream.read(1):
        raise ValueError(f"More than {frames} frames")
    return changes


def check_score(path, frames, fps):
    expected = frames * 48000 // fps
    with wave.open(str(path)) as audio:
        if audio.getparams()[:4] != (2, 2, 48000, expected):
            raise ValueError("Expected 48 kHz 16-bit stereo matching the timeline")
        peak = 0
        for start in range(0, expected, 48000):
            count = min(48000, expected - start)
            data = audio.readframes(count)
            if len(data) != count * 4:
                raise ValueError("Truncated audio")
            samples = np.abs(np.frombuffer(data, dtype='<i2').astype(np.int32))
            peak = max(peak, int(samples.max()))
        if peak / 32768 >= .95:
            raise ValueError("Score peak too high")
        print('Score: %d samples/channel at 48 kHz. Peak %.3f. Ending %.7f' %
              (expected, peak / 32768, samples[-2:].max() / 32768))


def movie(path, frames, joins, fps):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    args = [ffmpeg, '-loglevel', 'error', '-xerror', '-i', str(path), '-map', '0:v:0',
            '-vf', 'scale=224:96,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-']
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        step = adjacent_changes(proc.stdout, frames)
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode, args)
    jumps = np.where(step > 30)[0] + 1
    frozen = np.where(step == 0)[0] + 1
    print(path.name, frames, 'frames | largest adjacent mean luma differences (8 bit):')
    print([(int(i + 1), round(float(step[i]), 2)) for i in np.argsort(step)[-6:][::-1]])
    print('Adjacent changes above 30 levels:', jumps.tolist(), 'identical pairs:', frozen.tolist())
    if joins:
        timing = subprocess.run([
            ffmpeg, '-hide_banner', '-nostats', '-xerror', '-i', str(path),
            '-map', '0:v:0', '-map', '0:a:0', '-vf', 'vfrdet',
            '-af', 'astats=metadata=0:reset=0:measure_perchannel=none:measure_overall=Number_of_samples',
            '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
        if f'VFR:0.000000 (0/{frames - 1})' not in timing:
            raise ValueError("Expected uniform presentation intervals")
        match = re.search(r'Number of samples: (\d+)', timing)
        if not match or not 0 <= int(match[1]) - frames * 48000 // fps < 1024:
            raise ValueError("Audio duration outside one AAC packet of the timeline")
        print('Uniform presentation intervals:', frames - 1, '| decoded audio samples/channel:', match[1])
        print('Adjacent mean changes across all chapter boundaries:', np.round(step[np.asarray(joins) - 1], 2))
        if jumps.size or frozen.size:
            raise ValueError("Unexpected cut or frozen frame in continuous tour")
    return jumps.tolist()
