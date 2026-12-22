# 长安光影 · 西安电子科技大学南校区

[English](./README.md) | 简体中文

这条连续航线长 6 分 36 秒。从东门外起飞，由北门转向主轴，经过图书馆、模型试验场和西门，最后在远望谷体育馆上空收尾。影片综合了不同年份的校园资料，建筑尺寸和绿化布局有近似处理。

## 打开工程

用 Blender 4.5 打开[全景漫游场景](./长安光影-全景漫游.blend)。[路线图](./南校区-全景漫游路线.png)、[配乐](./光阴-全景漫游.wav)和 [49 条导览字幕](./建筑导览.srt)与工程分开保存。主片、轻量版和开场预览未收录在 Git 仓库中。

| 时间 | 沿途看点 |
| --- | --- |
| 00:11 | 东门校名石的八个红字 |
| 01:38 | 北门与校园主轴 |
| 02:12 | 钟楼和同步的钟声 |
| 02:32 | 图书馆圆厅与玻璃幕墙 |
| 03:01 | 50 米试验模型悬吊的馈源舱 |
| 03:48 | 大学生活动中心的红色格栅 |
| 04:06 | 西门与白色外廊 |
| 05:12 | 人工湖与木栈桥 |
| 05:48 | 网安大楼北庭雕塑 |
| 06:22 | 远望谷弧形金属幕墙 |

## 文件与还原范围

[时间线](./timeline.json)将同一条摄影机轨迹分为 66 个六秒渲染区间。两个版本均为每秒 24 帧、48 千赫兹立体声，主片分辨率为 1920 × 816，轻量版为 1280 × 544。[摄影机记录](./path.csv)包括全部 9,504 帧的位置、朝向和焦距。虚拟航程约 6.43 公里，机位相对模型基准面高 3.77 至 111.24 米。

用 Blender 打开《长安光影-全景漫游.blend》可编辑摄影机、模型、行人和光照。片名、字幕与 132 小节的原创器乐配乐单独合成。WAV 文件每声道有 19,008,000 个采样点。路线图标注了六个带时间的机位。[沿途看点](./沿途看点.md)提供建筑介绍和[资料索引](./references.tsv)。已留存原始参考文件的条目，末列记录了 SHA-256 摘要。

校名石上的字按照片提取轮廓，广场题词石使用替代字体。[西门参考图](https://news.xidian.edu.cn/info/2106/213976.htm)来自改造方案。北门、试验场网面、部分楼宇侧面、泳池、植被和天际线含示意性细节。露天泳池取材于较早的校园风貌。模型覆盖主要公共空间和建筑外观，没有完整的竣工测绘尺寸。

## 在本机复现

工程使用 Python 3.11、Blender Python 4.5.3、NumPy、SciPy、imageio-ffmpeg、本机的 colab-blender-film 脚本和 macOS 的 Apple Metal。片名与路线图使用 Swift 和 AppKit。保存的场景可独立打开。重新建模时会读取上一级项目中已有的场景、地图数据和几何建模工具。渲染缓存位于本目录的 build 子目录。为保持片段指纹一致，本片固定使用本地脚本快照 [film.py](./build/toolkit/film.py)，对应版本 979d392。

<details>
<summary>渲染与核验命令</summary>

从上一级影片目录执行，沿用现有 Python 环境。重建模型会改写工程，建议在工作副本中运行。最后几步按当前目录结构读取影片。合成脚本复用已有输出前会先校验文件。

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

地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。
