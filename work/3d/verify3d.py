import bpy as B,json,os,struct,collections
import numpy as np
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
assert '员工休息室' not in B.data.collections
assert all(n in B.data.collections for n in ['员工休息区','经理室 A','经理室 B','财务室','拍摄间'])
def check_shoot(objects):
 assert not any('化妆与更衣' in ob.name for ob in objects)
 for label in ['员工休息区 · 卡座坐垫','员工休息区 · 微波炉','员工休息区 · 咖啡机','员工休息区 · 直饮机','经理室 A · 桌几','经理室 B · 桌几']:
  assert any(ob.name.startswith(label) for ob in objects),label
 space=[o for o in objects if o.name.startswith('拍摄间 · ')]
 assert not any(o.get('category')=='f' for o in space)
 for item in ['线性地漏','洗头盆排水预留口','冷热水预留']:
  assert any(item in o.name for o in space),item
check_shoot(orig.objects)
print('blender audit',len(orig.objects),'objects',len(B.data.cameras),'cameras',flush=True)
images=[img for img in B.data.images if img.source=='FILE']
assert len(images)>=30 and all(img.packed_file for img in images)
print('packed textures',len(images),'lights',len(B.data.lights),flush=True)
# GLB 以开顶模式展示，保留灯具和管线。带顶板与真实灯光的版本在 Blender 中。
for ob in orig.objects:
 ob.hide_set(ob.get('category')=='roof')
 for mod in ob.modifiers:
  if mod.type=='BEVEL':mod.segments=2
# GLB 的金属度/粗糙度纹理分别使用 B/G 通道。只在导出副本中
# 烘焙 Map Range，避免导出器将微水泥和陶砖压成一个常量。
finish_keys={'cement','plaster','slab','hall','store','tile','studio','brick','steel','silver'}
for m in B.data.materials:
 if not m.use_nodes:continue
 node=m.node_tree.nodes.get('Principled BSDF')
 if not node:continue
 r=node.inputs['Roughness']
 if not r.is_linked:continue
 src=r.links[0].from_node
 if src.type!='MAP_RANGE':continue
 lo,hi=(src.inputs[i].default_value for i in [3,4])
 tree=m.node_tree
 tree.links.remove(r.links[0])
 if m.name not in finish_keys:
  r.default_value=(lo+hi)/2
  continue
 original=src.inputs[0].links[0].from_node.image
 width,height=original.size
 pixels=np.empty(width*height*4,dtype=np.float32)
 original.pixels.foreach_get(pixels)
 pixels[1::4]=lo+pixels[1::4]*(hi-lo)
 pixels[0::4]=1
 pixels[2::4]=node.inputs['Metallic'].default_value
 packed=B.data.images.new(m.name+'-MetallicRoughness',width,height,alpha=False,is_data=True)
 packed.colorspace_settings.name='Non-Color'
 packed.pixels.foreach_set(pixels)
 packed.update()
 tex=tree.nodes.new('ShaderNodeTexImage');tex.image=packed
 channels=tree.nodes.new('ShaderNodeSeparateColor')
 tree.links.new(tex.outputs['Color'],channels.inputs[0])
 tree.links.new(channels.outputs[1],r)
 tree.links.new(channels.outputs[2],node.inputs['Metallic'])
B.ops.export_scene.gltf(filepath=str(f/'三楼服装直播基地.glb'),export_format='GLB',use_visible=True,export_apply=True,export_yup=True,export_extras=True)
B.ops.wm.read_factory_settings(use_empty=True)
B.ops.import_scene.gltf(filepath=str(f/'三楼服装直播基地.glb'))
check_shoot(B.context.scene.objects)
print('glb audit',len(B.context.scene.objects),'objects',len(B.data.materials),'materials',flush=True)
for n in range(1,16):
 assert sum('直播间 %02d'%n in ob.name and '直播相机' in ob.name for ob in B.context.scene.objects)==1
assert len(B.data.images)>=20
assert not any(o.get('category')=='roof' for o in B.context.scene.objects)
for k in ['hall','oak','teal','carpet','walnut']:
 m=B.data.materials[k]
 if k!='teal':
  assert m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].is_linked,k
for key in finish_keys:
 inputs=B.data.materials[key].node_tree.nodes['Principled BSDF'].inputs
 assert all(inputs[i].is_linked for i in ['Base Color','Normal','Roughness']),key
print('checked OK')
