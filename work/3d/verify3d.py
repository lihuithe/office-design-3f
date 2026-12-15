import bpy as B,json,os,struct,collections
from pathlib import Path
f=Path(os.environ['OUT']).resolve()
B.ops.wm.open_mainfile(filepath=str(f/'三楼服装直播基地.blend'))
orig=B.context.scene
assert orig['工位']==50 and orig['直播间']==15
assert len([c for c in B.data.collections if c.name.startswith('直播间')])==15
for n in range(1,16):
 coll=B.data.collections['直播间 %02d'%n]
 for item in ['直播相机','中控台','样衣挂架']:
  assert any(item in ob.name for ob in coll.objects)
 assert len([o for o in coll.objects if '柔光箱' in o.name])==2
assert len([o for o in B.data.collections['运营办公区'].objects if '电脑与键盘' in o.name])==50
print('blender audit',len(orig.objects),'objects',len(B.data.cameras),'cameras',flush=True)
for m in B.data.materials:
 if not m.use_nodes:continue
 slot=m.node_tree.nodes.get('Principled BSDF')
 if slot:
  inp=slot.inputs['Base Color']
  for link in list(inp.links):m.node_tree.links.remove(link)
  inp.default_value=m.diffuse_color
B.ops.export_scene.gltf(filepath=str(f/'三楼服装直播基地.glb'),export_format='GLB',export_apply=False,export_yup=True,export_extras=True)
B.ops.wm.read_factory_settings(use_empty=True)
B.ops.import_scene.gltf(filepath=str(f/'三楼服装直播基地.glb'))
print('glb audit',len(B.context.scene.objects),'objects',len(B.data.materials),'materials',flush=True)
for n in range(1,16):
 assert sum('直播间 %02d'%n in ob.name and '直播相机' in ob.name for ob in B.context.scene.objects)==1
for k in ['hall','oak','teal','carpet','walnut']:
 m=B.data.materials[k]
 print(k,list(m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value))
print('checked OK')
