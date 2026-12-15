import bpy as B,os,sys
out=os.environ['OUT']
B.ops.wm.open_mainfile(filepath=os.path.abspath(out+'/三楼服装直播基地.blend'))
sc=B.context.scene
def setup(sc):
 sc.render.threads=9
 sc.render.film_transparent=True
 sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1
 if os.environ.get('METAL')=='1':
  prefs=B.context.preferences.addons['cycles'].preferences
  if prefs.get_devices_for_type('METAL'):
   prefs.compute_device_type='METAL'
   for dev in prefs.devices:dev.use=dev.type=='METAL'
   sc.cycles.device='GPU'

for ix in sys.argv[1:]:
 setup(sc)
 n=int(ix);sc.camera=sorted([o for o in sc.objects if o.type=='CAMERA'],key=lambda a:a.name)[n-1]
 sc.render.resolution_x,sc.render.resolution_y=[(1970,2310),(1728,1192),(1620,1140),(1740,1130),(1640,1130),(1600,940),(2568,792),(1536,1170)][n-1]
 sc.render.resolution_percentage=int(os.environ.get('PCT','100'));sc.cycles.samples=int(os.environ.get('SAMPLES','6'))
 for ob in sc.objects:
  ob.hide_render=False;cat=ob.get('category')
  if cat in ('top','light','source','roof') or (cat=='wall' and n!=1):ob.hide_render=True
  if cat in ('c','w','door','g','d') and n!=1:
   if cat=='door':ob.hide_render=True
   if cat in ('w','g','d') and not ('西侧木饰面' in ob.name or '形象墙' in ob.name):
    low=min([p[2] for p in ob.bound_box])
    base=ob.get('base',0);ob.location.z=base+(ob.location.z-base)*.348;ob.scale.z=.348
 if n!=1:
  # upper and west detail views cut the perimeter down to reveal the interior
  for ob in sc.objects:
   if ob.get('category')=='c':
    ob.location.z=ob.location.z-ob.dimensions.z*.297;ob.scale.z=.406
 sc.render.filepath=os.path.abspath('v'+ix+'.png')
 B.ops.render.render(write_still=True)
 if n!=1:B.ops.wm.open_mainfile(filepath=os.path.abspath(out+'/三楼服装直播基地.blend'));sc=B.context.scene
