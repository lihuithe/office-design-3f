"""用 bpy 渲染装修视图，参数为相机序号，9 起为人视角。"""
import bpy as B,os,sys
from pathlib import Path
out=Path(os.environ['OUT']).resolve()
B.ops.wm.open_mainfile(filepath=str(out/'三楼服装直播基地.blend'))
sc=B.context.scene
if os.getenv('METAL','1')=='1':
 prefs=B.context.preferences.addons['cycles'].preferences
 if prefs.get_devices_for_type('METAL'):
  prefs.compute_device_type='METAL'
  for dev in prefs.devices:dev.use=dev.type=='METAL'
  sc.cycles.device='GPU'
sc.render.resolution_x=int(os.getenv('RES',1440));sc.render.resolution_y=sc.render.resolution_x*5//8
sc.cycles.samples=int(os.getenv('SAMPLES',24));sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=3;sc.render.film_transparent=False
sc.render.use_persistent_data=True;sc.cycles.adaptive_threshold=.055
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
sc.render.image_settings.color_mode='RGB'
cams=sorted([o for o in sc.objects if o.type=='CAMERA'],key=lambda ob:ob.name)
folder=Path(os.environ.get('IMAGES',out/'室内视角'));folder.mkdir(exist_ok=True,parents=True)
for n in map(int,sys.argv[1:]):
 sc.camera=cams[n-1]
 sc.render.filepath=str(folder/('%02d.jpg'%n))
 B.ops.render.render(write_still=True)
