# Light over Chang'an

English | [简体中文](./README.zh-CN.md)

Light over Chang'an is a 3D tour of Xidian University’s south campus. Open the [East Gate scene](./east-revision/east-gate.blend) in Blender 4.5 to edit the full 6 minute 36 second flight. Jump to frame 577 for the inscription. Collection `19B` holds the stone, lettering and columns.

![East Gate plaza and monument](./east-revision/plaza.jpg)

## Choose a scene

| Edition | Files and purpose |
| --- | --- |
| Campus revision | [Six comparisons](./campus-revision/review/compare.jpg) · [Rebuild notes](./campus-revision/README.md) · [Scene builder](./campus-revision/src/rebuild.py). The standalone `corrected.blend` was unavailable for this archive. Start from the East Gate scene. |
| East Gate revision | [Packed scene](./east-revision/east-gate.blend) · [Project notes](./east-revision/README.md). All 9,504 frames, the upright monument and both rows of columns. |
| Original panorama | [Scene](./panorama/长安光影-全景漫游.blend) · [Route](./panorama/南校区-全景漫游路线.png) · [Viewing notes in Chinese](./panorama/沿途看点.md) · [Project notes](./panorama/README.md). The East Gate edition uses the same [score](./panorama/光阴-全景漫游.wav). |
| Shorter cuts | [120 seconds](./tour/长安光影-两分钟版.blend) · [78 seconds](./long/长安光影-连续漫游版.blend) · [33-second editable copy](./output/长安光影-可编辑.blend). The [original montage](./长安光影.blend) retains the fingerprint of the first render. |
| Modelling stages | [Two-minute tour](./tour/build/setting.blend) · [Panorama](./panorama/build/setting.blend). These scenes precede the two camera passes. |

The archive contains scenes, production scripts, scores, subtitles and review material. Movie exports, temporary render caches and Python environments are stored separately. The video specifications and commands below document the original production process. Movie checks need the corresponding exports. Run `shasum -a 256 -c SHA256SUMS` at the repository root to verify the project files. The `SHA256SUMS.production` files in the edition folders preserve the original delivery lists, including separately stored movies and the original documentation.

## 120-second south campus tour

[Route map](./tour/南校区-两分钟路线.png) · [Cover](./output/西电南校区-两分钟版封面.jpg)

The camera crosses the Haitang and Zhuyuan residences, follows the central axis past the ceremonial square and clock tower, circles the library and looks back from the lake. It passes the cybersecurity and administration buildings before pulling away from the gymnasium. The 1920 × 816 master and 1280 × 544 mobile copy run at 24 fps. Select the optional Chinese guide in your player or load the [SRT file](./tour/建筑导览.srt) separately. The clean edit keeps the score and chapter marks and omits the titles, guide and final colour grade.

| Time | Details to look for |
| --- | --- |
| 00:03 | Residence courtyards, balconies and glazed stairs |
| 00:27 | Clock faces, platform railings and elevated walkways |
| 00:43 | Library rotunda glazing, entrance braces and steps |
| 01:00 | Timber bridge, planted islands and the red facade of the student centre |
| 01:28 | Screens, projecting auditorium and sculpture in the cybersecurity building’s north court |
| 01:46 | Curved cladding, roof lights and the training hall at Invengo Gymnasium |

The [Blender scene](./tour/长安光影-两分钟版.blend) uses one camera for all 2,880 frames. The [camera log](./tour/path.csv) gives a virtual flight of about 2,269 m at heights from 6.6 to 119.1 m. The [timeline](./tour/timeline.json) divides the flight into 20 consecutive six-second chapters for navigation and resumable rendering. The [original 40-bar score](./tour/光阴-两分钟版.wav) cues the clock chime at 27 seconds. Music, titles, subtitles and grading are added in post.

## 78-second continuous tour

[Route map](./long/南校区-漫游路线.png) · [Cover](./output/西电南校区-漫游版封面.jpg)

The camera rises over the ceremonial square and passes the clock tower. It circles the library rotunda at about 30 seconds, looks back along the campus axis at 42 seconds and reveals the gymnasium at 55 seconds. It approaches the copper facade and pulls back at sunset. Both the 1920 × 816 main film and the 1280 × 544 mobile copy run at 24 fps.

The [Blender scene](./long/长安光影-连续漫游版.blend) uses one camera for frames 1 through 1,872. The [timeline](./long/timeline.json) divides this continuous move into 13 six-second chapters for seeking and resumable rendering. The [camera log](./long/path.csv) records each frame’s time, position in metres, orientation and focal length. Sunlight changes in time lapse. The [26-bar arrangement](./long/光阴-漫游版.wav) develops the original theme and pans the bell to the right with the tower. Titles, colour and music are added in post.

## 33-second montage

- The 33-second master runs at 1920 × 816 and 24 fps with 11 chapters and separate title layers. The mobile copy is 1280 × 544. The clean edit keeps the original shots and music without overlaid titles.
- The [cover](./output/西电南校区-封面.jpg) uses a separate 3840 × 1632 render of frame 93.
- Open the [editable scene](./output/长安光影-可编辑.blend) in Blender 4.5. Timeline markers switch between 11 cameras across frames 1 through 792. Sign lettering is geometry. The score, grade and titles were added in post.
- The [original track](./光阴.wav) is 48 kHz stereo at 80 BPM. The bells, piano, strings, wind and birds were synthesized for this film. No university song or field recordings were used.

## Interpreting scale

This is an approximate exterior reconstruction of selected landmarks. One scene unit represents one metre. No as-built drawings, LiDAR or field survey were available to verify an exact campus-wide replica. Interiors are outside the model.

| Location | Evidence and decisions |
| --- | --- |
| Square and teaching complex | The centre of building D defines the origin. Local X points east along the campus grid. Footprints informed the positions of buildings A through G. The plaque for E gives five floors and 24 m. Tower height, clock faces, walkways and terraces were estimated from photographs. |
| Library | The map envelope measures approximately 186 × 74 m. The plaque suggests four above-ground floors and a main roof near 26 m, with roof details modelled separately. The rotunda, window bands, bracing and steps follow plans and photos. |
| Gymnasium | The official 23.6 m height was assigned to the fascia. Estimated skylights reach 24.55 m. The outline fits a circle of radius about 55.09 m. The main hall is centred near (487.5, −348) m in local coordinates. Facade seams, plaza and training hall details are approximate. |
| Additional areas in the two-minute tour | Public footprints informed the placement of the residences, Xinyuan building, engineering training centre, administration block and cybersecurity building. Residence wings share balcony and stair designs. Some numbers, wings and orientations are estimates. The internal court, bridges and sculpture follow photographs. Parts of the lakeshore and crossing were designed for the scene. |
| Surroundings | Trees, people, bicycles, mountains, skyline, lighting and time of day were art directed. The references span multiple years, so the film has no single survey date. |

## References

Consulted on 14 December 2026. Photographs informed proportions and viewpoints. The frames were rendered from three-dimensional geometry.

- [University building plaques](https://news.xidian.edu.cn/info/2105/94684.htm) cover the teaching complex, building E and library. The [university gallery](https://www.xidian.edu.cn/xxgk/xydy/xyfj/7.htm) shows the square and teaching buildings.
- The [library wayfinding plans](https://map.xidian.cc/htmls/lib.html) show the rotunda and reading wings. A [university foundation report](https://jjh.xidian.edu.cn/info/1108/1014.htm) supplies the main hall height and two photographs.
- The [two-minute reference index](./research/extended.tsv) records sources, uses and hashes for 43 reference images. These include the [university gallery](https://www.xidian.edu.cn/xxgk/xydy/xyfj/4.htm), [teaching and administration buildings](https://www.xidian.edu.cn/xxgk/xydy/xyfj/5.htm) and [north court](https://news.xidian.edu.cn/info/1014/314826.htm). An older site plan informed placement only.
- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The local extract is in `research/site.osm`. Key ways include `159349111`, `159457645`, `158043094`, `1434552854` and `1434552862`. Geographic coordinates use local ellipsoid scales and a 27.35° rotation to match the campus grid.

## Project and verification

The `src/` directory contains the scene, audio and title scripts. The [timeline](./timeline.json) specifies shot order. Working files live in `build/`. The root scene retains the original montage fingerprint for clip validation. Use its copy in `output/` for handoff. The tour scene, music and timeline live in `long/` and its cache lives in `long/build/`. The two-minute scene, audio, captions, route and timeline live in `tour/`, with a separate cache in `tour/build/`.

For verification, run the following from this directory with the existing Python 3.11 environment and local `colab-blender-film` tools. Rendering used Blender 4.5.3 Cycles on Apple M6 Metal, with 8 samples per frame and 32 for the cover. The build also used NumPy 1.26.4, SciPy 1.17.1, imageio-ffmpeg 0.8.2 and macOS Swift. Playback requires none of these tools.

```sh
.venv/bin/python src/audit120.py --movies
.venv/bin/python ~/.codex/skills/colab-blender-film/scripts/film.py check tour/timeline.json "output/长安光影-南校区两分钟版.mp4"
.venv/bin/python src/journey_audit.py --movies
.venv/bin/python ~/.codex/skills/colab-blender-film/scripts/film.py check long/timeline.json "output/长安光影-连续漫游版.mp4"
.venv/bin/python src/audit.py
.venv/bin/python ~/.codex/skills/colab-blender-film/scripts/film.py check timeline.json "output/长安光影-西安电子科技大学南校区.mp4"
```

To rebuild the two-minute version in a copy, keep the montage handoff scene, `research/site.osm`, `tour/建筑导览.srt` and the title plates in `build/`. Start with no existing two-minute movies or cover. The camera audit checks all 2,880 frames. With `--movies`, it decodes the three new exports and checks their timing and adjacent images.

```sh
.venv/bin/python src/campus120.py
.venv/bin/python src/flight.py
.venv/bin/python src/score120.py
.venv/bin/python src/render.py render tour/timeline.json
.venv/bin/python src/finish120.py
.venv/bin/python src/route120.py
PASS=tourposter WIDTH=3840 SPP=32 .venv/bin/python src/render.py tour/长安光影-两分钟版.blend 390
.venv/bin/python src/finish120.py poster
```

To rebuild the montage in a working copy, run `src/direct.py`, `src/score.py`, `swift src/titles.swift`, `src/render.py render timeline.json` and `src/finish.py` in order. Use the interpreter above for Python files. Rebuilding writes the scene, timeline, titles and score. Existing videos are preserved, so use an empty output folder for a revised edit. Run `src/portable.py` to save the handoff scene.

To rebuild the tour in a working copy, keep the montage handoff scene and the title plates in `build/`. Start with no existing tour exports. The commands below regenerate the tour scene, music and cache. The audit checks all 1,872 camera poses. With `--movies`, it also decodes both editions to check presentation intervals and compare consecutive frames.

```sh
.venv/bin/python src/journey.py
.venv/bin/python src/journey_score.py
.venv/bin/python src/render.py render long/timeline.json
.venv/bin/python src/journey_finish.py
.venv/bin/python src/journey_route.py
PASS=journey WIDTH=3840 SPP=32 .venv/bin/python src/render.py long/长安光影-连续漫游版.blend 39
.venv/bin/python src/journey_finish.py poster
```
