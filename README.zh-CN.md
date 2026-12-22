# 长安光影

[English](./README.md) | 简体中文

《长安光影》是西安电子科技大学南校区的三维漫游工程。用 Blender 4.5 打开[东门修订版](./east-revision/east-gate.blend)，即可编辑完整的 6 分 36 秒航线。第 577 帧正对题词碑，碑体、文字和文化柱在集合 `19B` 中。

![东门广场与题词碑](./east-revision/plaza.jpg)

## 挑选工程

| 版本 | 文件和用途 |
| --- | --- |
| 校园修订版 | [六处修订对照](./campus-revision/review/compare.jpg) · [重建说明](./campus-revision/README.zh-CN.md) · [建模脚本](./campus-revision/src/rebuild.py)。本次归档未找到该版独立的 `corrected.blend`，重建起点为东门版。 |
| 东门修订版 | [独立场景](./east-revision/east-gate.blend) · [工程说明](./east-revision/README.zh-CN.md)。全程 9,504 帧，含广场竖碑和两排文化柱。 |
| 全景漫游原版 | [场景](./panorama/长安光影-全景漫游.blend) · [航线](./panorama/南校区-全景漫游路线.png) · [沿途看点](./panorama/沿途看点.md) · [工程说明](./panorama/README.zh-CN.md)。与东门版共用[配乐](./panorama/光阴-全景漫游.wav)。 |
| 短版 | [120 秒](./tour/长安光影-两分钟版.blend) · [78 秒](./long/长安光影-连续漫游版.blend) · [33 秒可编辑副本](./output/长安光影-可编辑.blend)。根目录的[原始场景](./长安光影.blend)用于核对早期渲染记录。 |
| 建模底稿 | [两分钟版](./tour/build/setting.blend) · [全景版](./panorama/build/setting.blend)。两个文件均保留生成漫游机位之前的场景。 |

仓库保存场景、制作脚本、配乐、字幕和核验资料。视频成片、临时渲染缓存和 Python 环境另存。下文的视频规格和检查命令记录原制作流程，检查视频时需要对应成片。在仓库根目录运行 `shasum -a 256 -c SHA256SUMS` 可核对工程文件。各版本目录下的 `SHA256SUMS.production` 保留原交付清单，其中包括另存的成片和当时的说明文件。

## 120 秒南校区漫游

[路线图](./tour/南校区-两分钟路线.png)　·　[封面](./output/西电南校区-两分钟版封面.jpg)

镜头从海棠和竹园上空进入校园主轴，经过礼仪广场和钟楼，绕图书馆飞向人工湖，再回望主轴。后半程经过网安大楼和行政楼，在远望谷体育馆前拉远。高清版为 1920 × 816，轻量版为 1280 × 544，均为每秒 24 帧。两版均带有可选的中文建筑导览。播放器支持字幕时，可以选择这条轨道，也可单独加载 [SRT 文件](./tour/建筑导览.srt)。无字幕版保留配乐和章节，省去题字、导览字幕和后期调色。

| 时间 | 画面中的建筑细节 |
| --- | --- |
| 00:03 | 公寓院落、生活阳台和玻璃楼梯间 |
| 00:27 | 钟楼表盘、平台栏杆和连廊 |
| 00:43 | 图书馆圆厅的玻璃分格、入口斜撑和台阶 |
| 01:00 | 湖上的木栈道、绿岛和大学生活动中心红墙 |
| 01:28 | 网安大楼格栅、悬挑圆厅和北庭雕塑 |
| 01:46 | 远望谷弧形外墙、屋顶采光环和训练馆 |

[Blender 工程](./tour/长安光影-两分钟版.blend)在第 1 至 2880 帧使用同一台相机。沿[机位记录](./tour/path.csv)计算，虚拟航线长约 2269 米，高度约为 6.6 至 119.1 米。[帧表](./tour/timeline.json)将航线分为 20 个连续的六秒章节，便于跳转和断点续渲。[《光阴》两分钟版](./tour/光阴-两分钟版.wav)是项目原创的 40 小节器乐曲，钟声在第 27 秒进入。音乐、题字、字幕与调色在后期合成。

## 78 秒连续漫游版

[漫游路线图](./long/南校区-漫游路线.png)　·　[封面](./output/西电南校区-漫游版封面.jpg)

镜头沿礼仪广场升起，从钟楼侧面转向图书馆。约第 30 秒绕过圆厅，第 42 秒从高处回望校园主轴，第 55 秒带出远望谷体育馆，随后靠近铜色幕墙，在夕照中拉远。影片以 24 帧每秒播放，高清版为 1920 × 816，轻量版为 1280 × 544。

[Blender 工程](./long/长安光影-连续漫游版.blend)从第 1 帧到第 1872 帧只使用一台相机。[帧表](./long/timeline.json)每 6 秒记录一章，便于定位和断点续渲。13 个章节共用连续的运动曲线。[机位记录](./long/path.csv)逐帧列出时间、米制位置、朝向和焦距。光线变化采用延时表现。[配乐《光阴》漫游版](./long/光阴-漫游版.wav)保留原主题，新编 26 小节，其中包括随钟楼向右移动的钟声。片头、片尾、调色和音乐在后期合成。

## 33 秒剪辑版

- 主片长 33 秒，1920 × 816，24 帧每秒，共 11 个章节。片名与校名使用单独的字幕层。轻量版为 1280 × 544。无字幕版保留原始镜头和配乐。
- [封面](./output/西电南校区-封面.jpg)　取自第 93 帧的独立渲染，3840 × 1632。
- [可编辑工程](./output/长安光影-可编辑.blend)　用 Blender 4.5 打开。时间线标记驱动 11 台相机，场景为第 1 至 792 帧。字体轮廓已转换为模型。配乐、调色和题字在后期合成。
- [配乐《光阴》](./光阴.wav)　80 BPM，48 kHz 双声道。钟声、钢琴、弦乐、风和鸟声由本项目合成，未使用校歌或实地录音。

## 哪些尺寸可以核实

本片按公开资料近似复原南校区重点建筑的外观。工程中 1 个单位代表 1 米。没有竣工图、激光点云或现场实测，无法保证全校逐处一比一吻合。没有建造室内空间。

| 位置 | 依据与取舍 |
| --- | --- |
| 礼仪广场和巨构 | D 楼平面中心作为局部原点，校园向东为 X 正向。沿路轮廓确定 A 至 G 楼的位置。E 楼按铭牌取 5 层、24 米。钟塔高度、表盘、连廊和看台按照片估计。 |
| 图书馆 | 地图外包范围约 186 × 74 米。按铭牌照片估读主屋面约 26 米，地上四层，局部屋顶构件另计。圆厅直径、窗带间隔、斜撑和台阶由导引图和照片推算。 |
| 远望谷 | 采用校方公布的 23.6 米建筑高度作为外檐标高。屋顶采光带按照片估建，最高约 24.55 米。地图外轮廓拟合半径约 55.09 米，主馆中心在局部坐标约（487.5，−348）米。幕墙分缝、广场和训练馆细节为近似。 |
| 两分钟版新增区域 | 按公开轮廓布置学生生活区、信远楼、工程训练中心、行政楼和网安大楼。宿舍重复使用阳台和楼梯间构件，个别楼号、分翼与朝向经推估。网安大楼的内院、连桥和雕塑比例按照片近似，湖岸和栈道有艺术调整。 |
| 环境 | 绿化、行人、车辆、远山、城市背景、光线和时刻为艺术设计。资料跨越不同年份，画面不对应某一天的校园现状。 |

## 取材记录

2026 年 12 月 14 日查阅。照片用于比对形体和机位，影片画面由三维场景计算生成。

- [西电新闻网的建筑铭牌照片](https://news.xidian.edu.cn/info/2105/94684.htm)给出了巨构、E 楼和图书馆的信息。[校方校园风景](https://www.xidian.edu.cn/xxgk/xydy/xyfj/7.htm)提供了广场和教学楼的实景参考。
- [图书馆导引图](https://map.xidian.cc/htmls/lib.html)用于比对圆厅和阅览区布局。[学校教育基金会报道](https://jjh.xidian.edu.cn/info/1108/1014.htm)提供了主馆高度和两张场馆照片。
- [两分钟版资料索引](./research/extended.tsv)记录了 43 份参考图像的来源、用途和文件摘要，含[学校建筑相册](https://www.xidian.edu.cn/xxgk/xydy/xyfj/4.htm)、[教学区与行政楼照片](https://www.xidian.edu.cn/xxgk/xydy/xyfj/5.htm)及[网安大楼北庭实景](https://news.xidian.edu.cn/info/1014/314826.htm)。早期校区示意图仅辅助判断位置。
- 地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。原始摘录位于 `research/site.osm`。重点轮廓编号为 `159349111`、`159457645`、`158043094`、`1434552854`、`1434552862`。底图坐标按当地椭球尺度展开后旋转 27.35°，便于沿校园轴线建模。

## 工程结构与复核

`src/` 保存场景、声音与字幕的生成脚本。[帧表](./timeline.json)包含剪辑顺序。`build/` 是工作缓存。短版交接工程保存在 `output/`。根目录的场景文件保留短版缓存所需的原始指纹。漫游版的场景、配乐和帧表在 `long/`，其工作缓存在 `long/build/`。两分钟版的工程、配乐、字幕、路线及帧表在 `tour/`，工作缓存在 `tour/build/`。

在项目目录复核时使用原有 Python 3.11 环境以及本机安装的 `colab-blender-film` 工具。画面使用 Blender 4.5.3 的 Cycles 和 Apple M6 Metal，主片每帧 8 采样，封面 32 采样。另用 NumPy 1.26.4、SciPy 1.17.1、imageio-ffmpeg 0.8.2 和 macOS Swift。观看成片无需安装这些工具。

```sh
.venv/bin/python src/audit120.py --movies
.venv/bin/python ~/.codex/skills/colab-blender-film/scripts/film.py check tour/timeline.json "output/长安光影-南校区两分钟版.mp4"
.venv/bin/python src/journey_audit.py --movies
.venv/bin/python ~/.codex/skills/colab-blender-film/scripts/film.py check long/timeline.json "output/长安光影-连续漫游版.mp4"
.venv/bin/python src/audit.py
.venv/bin/python ~/.codex/skills/colab-blender-film/scripts/film.py check timeline.json "output/长安光影-西安电子科技大学南校区.mp4"
```

在副本中重建两分钟版时，保留短版交接工程、`research/site.osm`、`tour/建筑导览.srt` 和 `build/` 中的字幕层，使用没有同名两分钟版成片和封面的目录。摄像机检查覆盖全部 2880 帧，`--movies` 还会解码三份两分钟版视频并检查时间间隔和画面变化。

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

在副本中重建短版时依次运行 `src/direct.py`、`src/score.py`、`swift src/titles.swift`、`src/render.py render timeline.json` 和 `src/finish.py`。Python 脚本使用上面的解释器。重建会写入场景、帧表、字幕层和配乐。合成会保留已有视频，重新出片时使用空的输出目录。交接副本由 `src/portable.py` 另存。

重建漫游版时，在副本中保留短版交接工程以及 `build/` 中的字幕层，选用尚无漫游版输出的目录。以下命令会重新生成漫游版工程、配乐和缓存。相机验证会检查全部 1872 帧。加上 `--movies` 时，脚本还会解码两版影片，检查播放时间间隔和相邻画面差异。

```sh
.venv/bin/python src/journey.py
.venv/bin/python src/journey_score.py
.venv/bin/python src/render.py render long/timeline.json
.venv/bin/python src/journey_finish.py
.venv/bin/python src/journey_route.py
PASS=journey WIDTH=3840 SPP=32 .venv/bin/python src/render.py long/长安光影-连续漫游版.blend 39
.venv/bin/python src/journey_finish.py poster
```
