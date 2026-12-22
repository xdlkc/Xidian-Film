# 长安光影 · 西电南校区校园修订版

[English](./README.md) | 简体中文

本版接续[东门修订版](../east-revision/README.zh-CN.md)，保留广场竖碑、碑前台阶和文化柱。片长 6 分 36 秒，共 66 章，每秒 24 帧。主片画幅为 1920 × 816，轻量版为 1280 × 544。配乐沿用《光阴》的 48 kHz 立体声音轨。[可选中文导览](./guide.srt)共 49 条，第 46 条补充终南游泳馆的位置。

## 恢复可编辑场景

本次归档保留了原始建模输入和核验记录，未找到当时的 `corrected.blend`。可直接打开[东门版](../east-revision/east-gate.blend)查看修订前的场景。只重建场景时无需成片。

1. 在 Google Colab 托管环境的 `/content` 下准备 [colab-blender-film](https://github.com/xdlkc/colab-blender-film/tree/cb7afeb5a730a491f0a036fea4f99521d471e57d/skills/colab-blender-film) 的 `film-*/scripts` 目录和下文所列依赖。将本目录的 `src/` 复制为 `/content/src/`。
2. 将[东门版](../east-revision/east-gate.blend)复制为 `/content/campus.blend`，将[校徽](./refs/logo.png)复制为 `/content/emblem.png`。使用空的输出目录，避免覆盖同名文件。
3. 在 `/content` 下用装有 Blender Python 4.5.3 的解释器运行 `src/rebuild.py` 生成 `corrected.blend`，再运行 [`src/confirm_scene.py`](./src/confirm_scene.py)。将新生成的 `camera.json` 与[原始机位记录](./review/camera.json)比对。下文的渲染与成片核验结果来自原制作过程。

## 看片时可以核对的六处变化

| 时间 | 画面 | 参考与还原范围 |
| --- | --- | --- |
| 01:38 | 北门 | 按[地图入口位置](https://www.openstreetmap.org/node/8985096454)接回校园道路，撤去孤立的“北门”石。尚无足够的正面照片，门亭、绿篱和过街线按示意处理。 |
| 02:54 至 03:06 | FAST 试验场 | 参照[西电介绍](https://news.xidian.edu.cn/info/1024/32654.htm)和[试验场照片](https://news.xidian.edu.cn/images/16/06/12/54uebjasfe/2925AF487EFD8A36E553B444F94B496C.jpg)，改为六根带编号的白色立柱、拉索和半球形馈源舱。草地与基座形状为推估。 |
| 03:48 | 大学生活动中心 | 参照[校方照片](https://www.xidian.edu.cn/images/13/08/08/1rhrgmdqj3/x46.jpg)，恢复白色侧楼、竖排楼名、横向红色饰板和玻璃底层。 |
| 04:06 | 西门 | 依据[西门照片](https://tyb.xidian.edu.cn/__local/C/F1/34/587DE483C3AF3B3F29BD2065614_49B5292B_17169.gif)和[校徽图样](https://www.xidian.edu.cn/2016zhuzhanxin/images/logo.png)调整校徽、竖排校名、伸缩门和门卫室。 |
| 05:48 | 网安北庭 | 参照[雕塑说明](https://news.xidian.edu.cn/info/1014/314826.htm)和[现场照片](https://news.xidian.edu.cn/__local/1/74/FA/1FD82FCC49BD01681D5B52CAB1B_FA8B0515_6EBD7.jpg)重建双曲带、方块、球体和端部分叉。背面与编码纹样为近似表现。 |
| 06:06 至 06:12 | 终南游泳馆 | 按[工程介绍](https://jjc.xidian.edu.cn/info/1039/2391.htm)、[完工照片](https://jjc.xidian.edu.cn/__local/3/B8/3A/F15B3C95508E9847114CDD0BC73_0262058A_B8734.jpg)和[启用报道](https://news.xidian.edu.cn/info/1371/305006.htm)在体育馆右侧补入新馆。体量、屋面和楼间距据图估算。 |

这些资料的拍摄年份不同。其余建筑、树木和行人沿用原片的示意模型。地图位置数据来自 [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。

## 工程与复核

[六处试渲](./review/main.jpg)和[不同视角](./review/angles.jpg)用于选择构图。[FAST 同帧对照](./review/fastraw.jpg)左侧为旧片，右侧为调色前的新渲染。[场景核对记录](./review/scene.log)比对了 9,504 帧相机位置、太阳和 66 个章节标记。调整局部朝向和焦距后，飞行路径保持不变。

[建模脚本](./src/rebuild.py)在 Google Colab 托管的 NVIDIA T4 上用 Blender 4.5.3 和 Cycles OptiX 制作场景。输入包括东门版的打包工程、成片、[校徽](./refs/logo.png)以及[全景时间线](../panorama/timeline.json)。新版的六组模型位于名称以 `24 ·` 开头的集合中。脚本在托管环境的 `/content` 中调用 colab-blender-film 工具，使用 FFmpeg、PyAV、OpenCV、NumPy、SciPy 和 Pillow。新的 Blender 存档可能有不同的 SHA-256，重跑时需在核对场景后更新渲染脚本中的存档指纹。

[帧区间表](./src/schedule.py)使用从零开始、含首帧不含末帧的区间。5 段全画幅共 2,352 帧，9 段远景局部共 1,976 帧。为保证 H.264 能从关键帧解码，[合成脚本](./src/assemble.py)按 8 个完整区间拼接，共重编码 6,000 帧，另有 3,504 帧直接沿用东门版的视频数据。

[逐帧文件核对](./review/render.json)记录了补渲区间、文件数、场景指纹和设备。[相机距离检查](./review/clearance.log)按新版六组模型的表面计算，9,504 个相机位置中距离最近的是西门，约 6.27 米。该项检查只覆盖新增模型。另附[活动中心和西门](./review/west-draft.jpg)、[网安雕塑和游泳馆](./review/late-draft.jpg)的调色前对照，以及[合成接点](./review/first-composite.jpg)和[馈源舱连续 24 帧](./review/second.jpg)。

## 成片核验

[主片记录](./review/master.json)和[轻量版记录](./review/phone.json)列出各自的文件大小和 SHA-256。两版均已在 Colab 解码全部 9,504 帧。逐包比对的 18,564 个 AAC 数据包及其时间戳与东门版相同。试听了北门、试验场、西门、雕塑、体育馆和片尾的六段音乐。[轻量版抽查](./review/legibility.jpg)包含第 24 秒的东门题词、活动中心楼名和西门校徽。

[六处修订对照](./review/compare.jpg)左旧右新。左下角时间码最后两位为帧号，每秒从 00 计到 23。另见[章节总览](./review/journey.jpg)、[35 个接点](./review/alljoins.jpg)、[前半段远景](./review/nearfar.jpg)和[后半段远景](./review/returnfar.jpg)。[快速转向](./review/speed.jpg)集中在 03:43 前后，原片也在此时快速掠过树梢。图像检查覆盖所列抽帧，全部帧的时间戳和亮度变化另由程序检查。

## 百度网盘交付

在百度网盘打开 `长安光影 · 南校区全景漫游/校园修订版-20261215-cecf98/`。其中的高清版和轻量版均已从网盘回读，逐字节比对一致，SHA-256 也与 Colab 生成记录相同。详见[网盘核验记录](./review/baidu.json)。本机的中转与回读视频已清理。
