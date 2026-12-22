# 长安光影 · 西电南校区东门修订版

[English](./README.md) | 简体中文

[打开 Blender 工程](./east-gate.blend) · [封面](./cover.jpg) · [同帧对照](./compare.jpg) · [章节总览](./review/journey.jpg)

东门前方的横向校名石保留了。越过校名石，镜头正对广场中轴上的竖碑。碑面从右向左竖排“全心全意为人民服务”，左下有落款。原片和本次修订版分开保存。

## 观看与对照

| 时间 | 可核对的画面 |
| --- | --- |
| 00:09.5 | [校名石和后方竖碑](./cover.jpg)同框，前后两块石头的朝向和位置清楚可见。 |
| 00:22 | [广场全景](./plaza.jpg)能看到深色台基、正面石阶、盆栽和两侧各五根文化柱。 |
| 00:24 | [题词近景](./stone.jpg)与[同帧对比](./compare.jpg)展示碑形、字迹和落款。对比图上方为原片，下方为修订版。 |
| 00:26 至 00:28 | [连续画面](./review/overflight.jpg)记录飞越碑顶的过程。 |

原片和修订版均长 6 分 36 秒，每秒 24 帧。主片为 1920 × 816，轻量版为 1280 × 544。两版都保留 66 个章节、48 kHz 立体声[配乐《光阴》](../panorama/光阴-全景漫游.wav)和 [49 条导览字幕](./guide.srt)。视频和离线对比播放器另存。

## 还原依据

[西电新闻网](https://news.xidian.edu.cn/info/1482/197780.htm)记载题词来历。[校方图文](https://www.thepaper.cn/newsDetail_forward_8164344)中的[广场照片](https://imagepphcloud.thepaper.cn/pph/image/76/399/654.jpg)和[题词手迹](https://imagepphcloud.thepaper.cn/pph/image/76/399/702.jpg)用来核对布局和笔画。[正面近照](https://www.shiyizhang.com/shiyiwenhua/409.shtml)用来拟合石材轮廓。台基高 2 米，依据[人民网报道](https://edu.people.com.cn/n1/2017/0925/c1053-29556916.html)。文化柱数量依据[西电校园文化建设介绍](https://ygb.ruc.edu.cn/qggxyjsdjhsxzzgzlm/ztjj/1b2aa3f0df134d68a4171ecd529b58a2.htm)。

碑身按照片比例估高约 6.35 米。厚度、背面、柱距和绿化均为估算，柱身浮雕只表现了色带和分层。画面只保留常设景观，未加入截图中的校庆临时展牌。其余建筑沿用原片的示意模型。

## 工程与检查

[独立 Blender 场景](./east-gate.blend)包含完整的飞行路径。打开集合 `19B  东门广场 · 题词碑`，可分别修改碑体、三组文字轮廓、台阶、植物和文化柱。第 577 帧对应第 24 秒。片头、配乐和字幕在场景外合成。

重建时，按 [monument.py](./src/monument.py) 的约定，将[原版场景](../panorama/长安光影-全景漫游.blend)和[题词底图](./refs/scripture.jpg)分别放在托管环境的 `/content/east.blend` 和 `/content/scripture.jpg`。

[制作脚本](./src/)在 Google Colab 托管的 NVIDIA L4 上运行，使用 Blender 4.5.3、Cycles OptiX、FFmpeg 和 PyAV。脚本以托管环境的 `/content` 和原片素材为输入，独立场景可直接编辑。以零起点、左闭右开区间计，重新渲染了 [0, 750)、[4500, 4750)、[7250, 7750)、[8000, 8250) 和 [8500, 8750)，共 2,000 帧。主片其余 7,504 帧直接复用原片的压缩数据。

[视线检查](./review/lines.log)和[保守遮挡检查](./review/visibility.log)用于定位远景。另附[章节总览](./review/journey.jpg)、[远景对照](./review/distance.jpg)和[机位核对记录](./review/scene.log)。[主片检验记录](./review/master.json)、[轻量版检验记录](./review/phone.json)和[接点检查图](./review/joins.jpg)记录交付结果。[SHA-256 清单](./SHA256SUMS)可用于核对本地文件。
