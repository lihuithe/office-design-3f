import bpy as B,mathutils as M,math,json,os,time,sys,collections
from math import sin,cos,radians,pi
T=time.time()
out=os.environ['OUT'];D=json.load(open('data.json'))
B.ops.wm.read_factory_settings(use_empty=True);sc=B.context.scene
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
def lin(x):return ((x/255+.055)/1.055)**2.4 if x>10 else x/3294.6
import finishes
mats=finishes.materials(B,D,lin)
cube=([(x,y,z) for z in [-.5,.5] for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def roundmesh(n,sphere=False):
 rings=[(-.5,1),(.5,1)] if not sphere else [(sin(pi*i/6)*.5, max(.005,cos(pi*i/6))) for i in range(-3,4)]
 vs=[(.5*k*cos(2*pi*j/n),.5*k*sin(2*pi*j/n),z) for z,k in rings for j in range(n)]
 fs=[list(range(n))[::-1],list(range(len(vs)-n,len(vs)))]
 for i in range(len(rings)-1):
  for j in range(n):fs.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
 return vs,fs
def shirt():
 yz=[(-.37,-.5),(.37,-.5),(.32,.136),(.47,.054),(.5,.316),(.16,.50),(.09,.444),(-.09,.444),(-.16,.50),(-.5,.316),(-.47,.054),(-.32,.136)]
 n=len(yz)
 return [(x,y,z) for x in [-.5,.5] for y,z in yz],[list(range(n))[::-1],list(range(n,2*n))]+[[j,(j+1)%n,(j+1)%n+n,j+n] for j in range(n)]
shapes={'b':cube,'o':roundmesh(22),'e':roundmesh(10,True),'shirt':shirt()}
shapes.update(finishes.shapes(roundmesh),back=finishes.backrest())
colls={};groups=collections.defaultdict(list)
for r in D['S']:
 g,l,k,x,y,z,w,d,h,deg,co,o,el=r
 if g not in colls:
  colls[g]=B.data.collections.new(g);sc.collection.children.link(colls[g])
 groups[(g,l,o)].append(r)
for (g,l,o),rs in groups.items():
 verts=[];faces=[];inds=[];cols=[];bevel=.04
 for _,_,k,x,y,z,w,d,h,deg,co,_,el in rs:
  if co not in cols:cols.append(co)
  ind=cols.index(co);v,f=shapes[k];offset=len(verts);a=radians(deg)
  for i,j,p in v:verts.append((x-28+i*w*cos(a)-j*d*sin(a),43.65-y-i*w*sin(a)-j*d*cos(a),z+h*p))
  for face in f:faces.append(tuple(offset+t for t in reversed(face)));inds.append(ind)
  bevel=min(bevel,min(w,d,h)*.21)
 mesh=B.data.meshes.new(D['objects'][o]);mesh.from_pydata(verts,[],faces);mesh.update()
 for label in cols:mesh.materials.append(mats[label])
 finishes.uv(mesh,verts,faces,cols,inds,D)
 mesh.polygons.foreach_set('material_index',inds)
 ob=B.data.objects.new('%s · %s'%(g,D['objects'][o]),mesh);colls[g].objects.link(ob);ob['category']=l;ob['base']=rs[0][12]
 if l in ('g','door') and 'glass' in cols:ob.visible_shadow=False
 if l in ('wall','decor','light') and len(rs)<55 and bevel>.0015 and all(r[2]=='b' for r in rs):
  bm=ob.modifiers.new('收边','BEVEL');bm.width=min(.006,bevel);bm.segments=2
 if '沙发' in ob.name:bevel=.048
 if '座椅' in ob.name:bevel=.019
 if l=='f' and bevel>.003 and len(rs)<27 and not any(r[2]=='shirt' for r in rs):
  bm=ob.modifiers.new('圆角','BEVEL');bm.width=min(.048,bevel);bm.segments=4;bm.harden_normals=True;bm.limit_method='ANGLE'
 # per-asset pivots
 center=sum((M.Vector(v) for v in ob.bound_box),M.Vector((0,0,0)))/8
 mesh.transform(M.Matrix.Translation(-center));ob.location=center
print('geometry',round(time.time()-T,1),len(groups),flush=True)
sc.world=B.data.worlds.new('日光');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.93,.97,1,1);bg.inputs[1].default_value=1.18
lc=B.data.collections.new('00 · 摄影机与日光');sc.collection.children.link(lc)
def sun(direction,power,angle):
 light=B.data.lights.new('柔光','SUN');light.energy=power;light.angle=radians(angle);light.color=(1,.925,.822)
 ob=B.data.objects.new('柔光',light);lc.objects.link(ob);ob.location=direction;ob.rotation_euler=(-M.Vector(direction)).to_track_quat('-Z','Y').to_euler()
sun((-12,10,19),2.08,17)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=6;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=7
sc.render.threads_mode='FIXED';sc.render.threads=9
sc.render.image_settings.file_format='PNG';sc.render.film_transparent=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.06
def cam(name,x,y,z,offset,width,nx,ny):
 camera=B.data.cameras.new(name);o=B.data.objects.new(name,camera);lc.objects.link(o)
 camera.type='ORTHO';camera.ortho_scale=width;camera.clip_end=500
 point=M.Vector((x-28,43.65-y,z));o.location=point+M.Vector(offset);o.rotation_euler=(point-o.location).to_track_quat('-Z','Y').to_euler()
 return (o,nx,ny)
cameras=[
 cam('01 · 全层鸟瞰',28,43.4,1.7,(19,-65,112),104,1970,2310),
 cam('02 · 西北管理区',12,3.9,2.2,(2.3,-10,17),29.1,1728,1192),
 cam('03 · 直播间',4.22,33.21,1.27,(17,-3,17),20.62,1620,1140),
 cam('04 · 专厅与前台',20.12,14.35,1.24,(3,-18,23),39.4,1740,1130),
 cam('05 · 运营区',28,28.64,.93,(5,-10,18),37.68,1640,1130),
 cam('06 · 仓储区',28,60.15,1.17,(-7,-20,27),45.4,1600,940),
 cam('07 · 南侧拍摄与休息',28,83.36,.7,(0,-9,23),42.8,2568,792),
 cam('08 · 湿景位与排水',46.27,84.7,.25,(-10,-3.6,10),5.84,1536,1170)]
finishes.lighting(B,M,D,sc)
finishes.landscape(B,M,sc)
finishes.environment(B,sc)
B.context.view_layer.update()
for ob in sc.objects:
 if ob.get('category') in ['roof','top','light','source'] or ob.type in ['CAMERA','LIGHT']:ob.hide_set(True)
sc.camera=B.data.objects['09 · 老板办公室'];sc.render.resolution_x=1440;sc.render.resolution_y=900;sc.render.resolution_percentage=100
for scr in B.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.region_3d.view_distance=98;space.region_3d.view_rotation=cameras[0][0].rotation_euler.to_quaternion()
   space.region_3d.view_location=(0,0,1.1);space.shading.color_type='MATERIAL';space.shading.light='STUDIO';space.overlay.show_overlays=False
   space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
sc.render.film_transparent=False;sc.cycles.samples=24;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3
sc['材料方案']='A · 暖灰无缝微水泥，砖红哑光长条陶砖，哑光钢架与拉丝风管。'
sc['项目说明']='1号厂房三层｜米制｜P轴朝北。概念模型，分室集合。楼梯、管井、门窗等原建细部按示意，不用于施工。'
sc['拍摄间说明']='矩形拍摄间 24 × 7.8 m，约 187.2 ㎡。西侧为 105.3 ㎡ 的员工休息区。东侧湿景位仅示意。两处原卫生间的墙体、给排水、防水与剩余厕位需现场复核。'
sc['工位']=len(D['desks']);sc['直播间']=len(D['studios'])
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=os.path.abspath(out+'/三楼服装直播基地.blend'),compress=True)
print('Saved',time.time()-T,flush=True)
if 'export' in sys.argv:
 B.ops.export_scene.gltf(filepath=os.path.abspath(out+'/三楼服装直播基地.glb'),export_format='GLB',export_apply=False,export_yup=True,export_extras=True)
 print('Exported',time.time()-T,flush=True)
