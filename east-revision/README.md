# Light over Chang'an · Xidian South Campus, East Gate revision

English | [简体中文](./README.zh-CN.md)

[Blender scene](./east-gate.blend) · [Cover](./cover.jpg) · [Matched frame](./compare.jpg) · [Chapter overview](./review/journey.jpg)

The low university name stone remains at the front of the East Gate. Beyond it the camera approaches an upright monument on the plaza axis. The red calligraphy reads vertically from right to left, with the signature at the lower left. The original film is preserved separately.

## Watch and compare

| Time | What to look for |
| --- | --- |
| 00:09.5 | The [opening view](./cover.jpg) shows the name stone in front and the taller monument behind it. |
| 00:22 | The [plaza view](./plaza.jpg) shows the dark platform, broad stairway, potted plants and five pillars on each side. |
| 00:24 | The [close view](./stone.jpg) and [matched frame](./compare.jpg) show the stone silhouette, lettering and signature. The original appears above the revision. |
| 00:26 to 00:28 | The [frame sequence](./review/overflight.jpg) follows the camera over the stone. |

Both editions run for 6 minutes 36 seconds at 24 fps. The master is 1920 × 816 and the mobile copy is 1280 × 544. Both retain 66 chapters, the [48 kHz stereo score](../panorama/光阴-全景漫游.wav) and [49 guide cues](./guide.srt). Movies and the offline comparison player are stored separately.

## References and estimates

[Xidian University News](https://news.xidian.edu.cn/info/1482/197780.htm) describes the inscription. The [university feature](https://www.thepaper.cn/newsDetail_forward_8164344) includes a [plaza view](https://imagepphcloud.thepaper.cn/pph/image/76/399/654.jpg) and a [facsimile](https://imagepphcloud.thepaper.cn/pph/image/76/399/702.jpg) used to trace the lettering. A [front photograph](https://www.shiyizhang.com/shiyiwenhua/409.shtml) informed the silhouette. The 2 m platform follows the [People's Daily account](https://edu.people.com.cn/n1/2017/0925/c1053-29556916.html). The ten pillars follow the [campus design description](https://ygb.ruc.edu.cn/qggxyjsdjhsxzzgzlm/ztjj/1b2aa3f0df134d68a4171ecd529b58a2.htm).

The modeled stone rises approximately 6.35 m above the platform, estimated from the photographs. Its depth and rear face, column spacing and landscaping are approximations. Color bands and seams suggest the sculpted panels. The permanent plaza omits the temporary anniversary display. The rest of the campus retains the original architectural approximations.

## Project and checks

The [self-contained Blender scene](./east-gate.blend) includes the entire flight. Collection `19B` contains separate objects for the stone, three groups of calligraphic outlines, stairs, planting and pillars. Blender frame 577 corresponds to second 24. Titles, score and guide captions are composited separately.

To rebuild the model, stage the [original panorama](../panorama/长安光影-全景漫游.blend) as `/content/east.blend` and the [lettering reference](./refs/scripture.jpg) as `/content/scripture.jpg` for [monument.py](./src/monument.py) in the hosted environment.

The [production scripts](./src/) ran in hosted Google Colab on an NVIDIA L4 with Blender 4.5.3, Cycles OptiX, FFmpeg and PyAV. The scripts expect the original inputs staged under `/content`. The packed scene can be edited independently. The five zero-based, end-exclusive ranges [0, 750), [4500, 4750), [7250, 7750), [8000, 8250) and [8500, 8750) account for 2,000 rendered frames. The other 7,504 compressed frame packets were copied directly from the original master.

The [line-of-sight check](./review/lines.log) and [conservative occlusion check](./review/visibility.log) locate the distant views. The [chapter overview](./review/journey.jpg), [distant views](./review/distance.jpg) and [camera comparison](./review/scene.log) document the visual checks. The [master report](./review/master.json), [smaller file report](./review/phone.json) and [join sheet](./review/joins.jpg) document the result. Use the [SHA-256 manifest](./SHA256SUMS) to check the local files.
