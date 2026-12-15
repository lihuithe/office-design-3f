import bpy as B,mathutils as M,math,json,os,time,sys,collections
from math import sin,cos,radians,pi
T=time.time()
out=os.environ['OUT'];D=json.load(open('data.json'))
B.ops.wm.read_factory_settings(use_empty=True);sc=B.context.scene
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
def lin(x):return ((x/255+.055)/1.055)**2.4 if x>10 else x/3294.6
mats={}
for label,hexcol in D['palette'].items():
 m=B.data.materials.new(label);m.use_nodes=True;col=[lin(int(hexcol[j:j+2],16)) for j in (0,2,4)]
 mat=m.node_tree.nodes.get('Principled BSDF');mat.inputs['Base Color'].default_value=(*col,1);m.diffuse_color=(*col,1)
 mat.inputs['Roughness'].default_value=.65;mat.inputs['Specular IOR Level'].default_value=.26
 if label in ('glass',):
  mat.inputs['Alpha'].default_value=.165;m.diffuse_color=(*col,.165)
 if label in ('light','screen'):
  mat.inputs['Emission Color'].default_value=(*col,1);mat.inputs['Emission Strength'].default_value=1.8 if label=='light' else .28
 if label in ('brass','steel','silver'):
  mat.inputs['Metallic'].default_value=.49;mat.inputs['Roughness'].default_value=.31
 if label in ('oak','walnut','timber','wood','linen','carpet','sand','rug','hall'):
  ns=m.node_tree.nodes;lk=m.node_tree.links
  tex=ns.new('ShaderNodeTexCoord');mapping=ns.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY'
  mapping.inputs[1].default_value=(1.3,26,8) if label in ('oak','walnut','timber','wood') else (12,12,12)
  lk.new(tex.outputs['Object'],mapping.inputs[0]);noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.7
  lk.new(mapping.outputs[0],noise.inputs[0]);ramp=ns.new('ShaderNodeValToRGB')
  amt=.24 if label in ('oak','walnut','timber') else .112
  for j in [0,1]:ramp.color_ramp.elements[j].color=(*[min(1,u*(1+amt*(j*2-1))) for u in col],1)
  lk.new(noise.outputs[0],ramp.inputs[0]);lk.new(ramp.outputs[0],mat.inputs['Base Color'])
  tex.location=(-1030,120);mapping.location=(-850,160);noise.location=(-640,160);ramp.location=(-410,180)
 mats[label]=m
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
 mesh.polygons.foreach_set('material_index',inds)
 ob=B.data.objects.new('%s · %s'%(g,D['objects'][o]),mesh);colls[g].objects.link(ob);ob['category']=l;ob['base']=rs[0][12]
 if l in ('g','door') and 'glass' in cols:ob.visible_shadow=False
 if l=='f' and bevel>.003 and len(rs)<27 and not any(r[2]=='shirt' for r in rs):
  bm=ob.modifiers.new('圆角','BEVEL');bm.width=min(.024,bevel);bm.segments=2;bm.harden_normals=True;bm.limit_method='ANGLE'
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
 cam('02 · 西北管理区',6.08,3.9,2.2,(3.2,-10,17),19.6,1728,1192),
 cam('03 · 直播间',4.22,33.21,1.27,(17,-3,17),20.62,1620,1140),
 cam('04 · 专厅与前台',20.12,14.35,1.24,(3,-18,23),39.4,1740,1130),
 cam('05 · 运营区',28,28.64,.93,(5,-10,18),37.68,1640,1130),
 cam('06 · 仓储区',28,60.15,1.17,(-7,-20,27),45.4,1600,940)]
sc.camera=cameras[0][0];sc.render.resolution_x=1970;sc.render.resolution_y=2310;sc.render.resolution_percentage=100
for scr in B.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.region_3d.view_distance=98;space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
   space.region_3d.view_location=(0,0,1.1);space.shading.color_type='MATERIAL';space.shading.light='STUDIO';space.overlay.show_overlays=False
   space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
sc['项目说明']='1号厂房三层｜米制｜P轴朝北。概念模型，分室集合。楼梯、管井、门窗等原建细部按示意，不用于施工。'
sc['工位']=len(D['desks']);sc['直播间']=len(D['studios'])
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=os.path.abspath(out+'/三楼服装直播基地.blend'),compress=True)
print('Saved',time.time()-T,flush=True)
if 'export' in sys.argv:
 B.ops.export_scene.gltf(filepath=os.path.abspath(out+'/三楼服装直播基地.glb'),export_format='GLB',export_apply=False,export_yup=True,export_extras=True)
 print('Exported',time.time()-T,flush=True)
