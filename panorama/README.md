# Light over Chang’an · Xidian University

English | [简体中文](./README.zh-CN.md)

A 6 minute 36 second flight through Xidian University’s south campus. The camera starts outside the east gate, follows the main axis from the north, visits the library and the model test site, turns past the west gate and ends at the gymnasium. The film combines architectural references from several years. Dimensions and landscaping are approximate.

## Watch

Open the full film in this folder. Its name ends in `南校区全景漫游.mp4`. The smaller movie ending in `轻量版.mp4` has the same timing. Select the optional Chinese track to show 49 labels. The adjacent SRT file works with players that ignore embedded subtitles. The short gate previews contain only the opening.

| Position | What to look for |
| --- | --- |
| 00:11 | The eight characters on the east entrance stone |
| 01:38 | North gate and the view down the avenue |
| 02:12 | The clock, accompanied by a bell |
| 02:32 | Library rotunda and glass fins |
| 03:01 | Suspended feed cabin of the 50 m test model |
| 03:48 | Red screens at the student activity center |
| 04:06 | West gate and arcade |
| 05:12 | Lake and timber footbridge |
| 05:48 | Sculpture in the research courtyard |
| 06:22 | The gymnasium’s curved metal skin |

## Files and accuracy

The [timeline](./timeline.json) defines 66 six-second render ranges on one continuous camera track. Both movies use 24 fps and 48 kHz stereo audio. The master is 1920 × 816, the lightweight copy is 1280 × 544. The [camera log](./path.csv) records the position, orientation and focal length for each of the 9,504 frames. The route spans about 6.43 virtual kilometres, from 3.77 to 111.24 metres above the model datum.

Open the compressed Blender scene to edit the camera, geometry, walkers or sunlight. The movie titles, subtitles and original 132-bar instrumental score are separate. The WAV holds 19,008,000 samples per channel. The PNG map shows six timed viewpoints. The Chinese viewing notes identify landmarks and link to the [reference index](./references.tsv). The last column in that index gives a SHA-256 digest when a local reference was available.

The entrance lettering follows a photograph. The second stone uses a substitute typeface. The [west gate study](https://news.xidian.edu.cn/info/2106/213976.htm) shows a proposed renovation. Details of the north gate, the reflector, outlying elevations, pool, vegetation and skyline are illustrative. The open pool reflects an earlier period. The scene covers selected public exteriors. No complete set of as-built measurements was available.

## Reproduce in this workspace

The project uses Python 3.11, Blender Python 4.5.3, NumPy, SciPy, imageio-ffmpeg, the local colab-blender-film scripts and Apple Metal on macOS. The title and map scripts use Swift with AppKit. The saved scene opens independently. Rebuilding the geometry uses the adjacent project’s original scene, the site data and its mesh helpers. The render cache sits in this folder’s build directory. The project pins the [render script](./build/toolkit/film.py) from revision 979d392 so that cache fingerprints remain reproducible.

<details>
<summary>Render and verification commands</summary>

Run from the parent film directory with its existing Python environment. To keep the supplied scene intact, run the modelling steps only in a working copy. The last commands expect the movies in the current folder structure. The finishing script validates existing output files before reusing them.

```sh
PY="$PWD/.venv/bin/python"
export FILM_TOOLS="$PWD/panorama/build/toolkit"
"$PY" panorama/src/model.py
"$PY" panorama/src/flight.py
"$PY" panorama/src/score.py
"$PY" panorama/src/guide.py
(cd panorama && swift -module-cache-path build/swift-modules src/titles.swift)
"$PY" "$FILM_TOOLS/film.py" plan panorama/timeline.json
"$PY" panorama/src/review.py
"$PY" src/render.py render panorama/timeline.json
"$PY" panorama/src/finish.py
"$PY" panorama/src/cover.py
"$PY" panorama/src/map.py
"$PY" panorama/src/audit.py
"$PY" panorama/src/audit.py --movies
```

</details>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
