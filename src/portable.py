"""Make a self-contained editable copy without changing the render cache."""
import bpy as b
from pathlib import Path
root=Path(__file__).resolve().parents[1]
b.ops.wm.open_mainfile(filepath=str(root/'长安光影.blend'),load_ui=False,use_scripts=False)
print('font references',[(x.name,x.users) for x in b.data.fonts])
assert all(o.type!='FONT' for o in b.data.objects)
for font in list(b.data.fonts):
 if font.filepath and font.filepath!='<builtin>':b.data.fonts.remove(font,do_unlink=True)
assert not b.utils.blend_paths(absolute=True,packed=False)
s=b.context.scene;s.frame_set(1)
s['地图参考']='© OpenStreetMap contributors • https://www.openstreetmap.org/copyright'
s['精度说明']='按公开资料近似复原。局部校园坐标，单位为米。仅供视觉展示。'
s['时间线']='1–792，24 fps。镜头由时间线标记切换。配乐和字幕独立合成。'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'output'/'长安光影-可编辑.blend'),compress=True)
