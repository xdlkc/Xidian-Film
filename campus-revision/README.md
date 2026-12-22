# Light over Chang’an · South campus revision

English | [简体中文](./README.zh-CN.md)

This revision keeps the upright inscription stone, steps and columns from the [East Gate edition](../east-revision/README.md). Both the 1920 × 816 master and the 1280 × 544 mobile cut run for 6 minutes 36 seconds at 24 fps. They share 66 chapters and the original 48 kHz stereo score, *Guangyin*. The [optional guide in Chinese](./guide.srt) has 49 cues. Cue 46 adds the position of the Zhongnan swimming centre.

## Recover the editable scene

This archive preserves the modelling inputs and verification records. The original `corrected.blend` was unavailable. Open the [East Gate scene](../east-revision/east-gate.blend) to see the starting point. Rebuilding the scene alone requires no movie files.

1. In hosted Google Colab, prepare the `film-*/scripts` directory under `/content` using [colab-blender-film](https://github.com/xdlkc/colab-blender-film/tree/cb7afeb5a730a491f0a036fea4f99521d471e57d/skills/colab-blender-film) and install the dependencies listed below. Copy this folder’s `src/` to `/content/src/`.
2. Copy the [East Gate scene](../east-revision/east-gate.blend) to `/content/campus.blend` and the [emblem](./refs/logo.png) to `/content/emblem.png`. Use a fresh workspace to avoid overwriting existing outputs.
3. From `/content`, run `src/rebuild.py` with the interpreter that has Blender Python 4.5.3 to produce `corrected.blend`. Run [`src/confirm_scene.py`](./src/confirm_scene.py) and compare the new `camera.json` with the [original camera record](./review/camera.json). The rendering and movie checks below describe the original production.

## Six places to check

| Time | View | Evidence and limits |
| --- | --- | --- |
| 01:38 | North Gate | The entrance follows the [mapped access point](https://www.openstreetmap.org/node/8985096454). The freestanding gate stone has been removed. A clear frontal reference was unavailable, so the booths, hedges and crossing are schematic. |
| 02:54 to 03:06 | FAST test site | The [university account](https://news.xidian.edu.cn/info/1024/32654.htm) and [site photo](https://news.xidian.edu.cn/images/16/06/12/54uebjasfe/2925AF487EFD8A36E553B444F94B496C.jpg) informed the six numbered white columns, cables and hemispherical feed cabin. The lawn and foundations are approximate. |
| 03:48 | Student Activity Centre | A [campus photograph](https://www.xidian.edu.cn/images/13/08/08/1rhrgmdqj3/x46.jpg) shows the white side wing, vertical lettering, red horizontal cladding and glazed ground floor. |
| 04:06 | West Gate | The crest, vertical name, retractable gate and guard room follow the [gate photograph](https://tyb.xidian.edu.cn/__local/C/F1/34/587DE483C3AF3B3F29BD2065614_49B5292B_17169.gif) and the [university emblem](https://www.xidian.edu.cn/2016zhuzhanxin/images/logo.png). |
| 05:48 | Cybersecurity building | The two ribbons, cubes, spheres and split ends follow the university’s [description](https://news.xidian.edu.cn/info/1014/314826.htm) and [photograph](https://news.xidian.edu.cn/__local/1/74/FA/1FD82FCC49BD01681D5B52CAB1B_FA8B0515_6EBD7.jpg). The back and code patterns are approximate. |
| 06:06 to 06:12 | Zhongnan swimming centre | The new hall is visible to the right of the gym. The [project brief](https://jjc.xidian.edu.cn/info/1039/2391.htm), [exterior photo](https://jjc.xidian.edu.cn/__local/3/B8/3A/F15B3C95508E9847114CDD0BC73_0262058A_B8734.jpg) and [opening report](https://news.xidian.edu.cn/info/1371/305006.htm) informed its estimated scale, roof and spacing. |

The references span different years. Other buildings, trees and pedestrians retain the stylised treatment of the previous film. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## Scene and checks

The [six test views](./review/main.jpg) and [alternate angles](./review/angles.jpg) show how the framing was chosen. The [FAST comparison](./review/fastraw.jpg) places the previous film on the left and new frames before grading on the right. The [scene check](./review/scene.log) compares all 9,504 camera positions, sunlight and 66 chapter markers. Selected pan, tilt and lens changes preserve the flight path.

The [scene builder](./src/rebuild.py) uses Blender 4.5.3 and Cycles OptiX on a hosted NVIDIA T4 in Google Colab. Inputs include the packed East Gate scene, its master, the [emblem](./refs/logo.png) and the [panorama timeline](../panorama/timeline.json). The six new collections start with `24 ·`. The scripts use the colab-blender-film tools in the hosted `/content` workspace with FFmpeg, PyAV, OpenCV, NumPy, SciPy and Pillow. A fresh Blender save can have a different SHA-256. Verify the scene before updating the expected file hashes in the render scripts.

The [schedule](./src/schedule.py) uses zero-based frame numbers and excludes the end of each interval. Five full-frame passes cover 2,352 frames. Nine distant passes cover portions of 1,976 other frames. To preserve keyframe boundaries, [assembly](./src/assemble.py) replaces eight complete ranges of H.264 footage spanning 6,000 frames and copies 3,504 frames directly from the East Gate edition.

The [frame inventory](./review/render.json) records the reviewed scene hash, ranges, counts and device. The [clearance check](./review/clearance.log) measures the distance from 9,504 camera positions to the surfaces of the six new collections. The closest approach was about 6.27 metres at the West Gate. See the ungraded comparisons of the [student centre and gate](./review/west-draft.jpg) and the [sculpture and swimming centre](./review/late-draft.jpg), as well as [the first composite](./review/first-composite.jpg) and [24 consecutive frames of the feed cabin](./review/second.jpg).

## Finished film checks

The [master report](./review/master.json) and [mobile report](./review/phone.json) give each file’s size and SHA-256. Both versions decoded through all 9,504 frames in Colab. The 18,564 AAC packets and their timestamps match the East Gate edition. Six listening samples covered the North Gate, test site, West Gate, sculpture, gym and final fade. The [mobile crops](./review/legibility.jpg) include the East Gate inscription at 24 seconds, the student centre lettering and the West Gate crest.

The [six revisions](./review/compare.jpg) show the previous film on the left and the new one on the right. The last two digits of each corner timecode count frames from 00 to 23. See the [chapter overview](./review/journey.jpg), [35 edit boundaries](./review/alljoins.jpg), [early distant views](./review/nearfar.jpg) and [late distant views](./review/returnfar.jpg). The [rapid turn](./review/speed.jpg) around 03:43 also sweeps across the trees in the previous edition. Visual inspection covered the illustrated samples. Automated checks covered timing and luminance across the full film.

## Baidu Netdisk delivery

Open `长安光影 · 南校区全景漫游/校园修订版-20261215-cecf98/` in Baidu Netdisk. Both files were downloaded into a separate temporary folder for a byte-by-byte comparison. Their SHA-256 values also match the originals on Colab. See the [verification record](./review/baidu.json). Local staging and verification copies of the videos were removed.
