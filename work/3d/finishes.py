"""按轴向投影米制 UV。贴图来自 textures/，构建时烘焙色调并嵌入 .blend。"""
from pathlib import Path
from PIL import Image,ImageStat
import numpy as np,math,tempfile

def bake(name,spec,tint,target):
 directory=Path('textures')/spec[0]
 img=Image.open(directory/'Diffuse.jpg').convert('RGB')
 mean=np.array(ImageStat.Stat(img).mean)
 # 保留扫描的明度与色差；同种木材、织物可作不同色号。
 rgb=np.asarray(img,dtype=np.float32)/mean
 strength=1.23 if name in ['hide','cocoa','timber','walnut','carpet'] else 1
 rgb=(1+(rgb-1)*strength)*np.array(list(bytes.fromhex(tint)))
 Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save(target,quality=96 if name=='brick' else 93)

def materials(B,D,lin):
 mats={}
 with tempfile.TemporaryDirectory() as path:
  for label,hexcol in D['palette'].items():
   m=B.data.materials.new(label);m.use_nodes=True
   col=[lin(int(hexcol[j:j+2],16)) for j in (0,2,4)]
   shader=m.node_tree.nodes.get('Principled BSDF');s=shader.inputs
   s['Base Color'].default_value=(*col,1);m.diffuse_color=(*col,1)
   s['Roughness'].default_value=.58;s['Specular IOR Level'].default_value=.34
   if label=='mirror':s['Metallic'].default_value=1;s['Roughness'].default_value=.04
   if label=='glass':
    s['Alpha'].default_value=.096;m.diffuse_color=(*col,.16);s['Roughness'].default_value=.11
   if label in ['light','led','glow','screen']:
    s['Emission Color'].default_value=(*col,1);s['Emission Strength'].default_value={'led':6,'glow':4,'light':2.2,'screen':.57}[label]
    m.cycles.emission_sampling='NONE'
   if label in ['brass','silver','steel','copper','black']:
    s['Metallic'].default_value=.72 if label!='black' else .42
    s['Roughness'].default_value=.32
   if label in ['rug','carpet','linen','felt']:s['Sheen Weight'].default_value=.28
   if label=='steel':s['Coat Weight'].default_value=.15
   if label=='silver':
    s['Anisotropic'].default_value=.31
    s['Metallic'].default_value=.78
   if label=='brick':s['Coat Weight'].default_value=.065
   if label in D['surfaces']:
    spec=D['surfaces'][label];directory=Path('textures')/spec[0]
    ns=m.node_tree.nodes;lk=m.node_tree.links
    def texture(f,y,raw=True):
     im=B.data.images.load(str(f.resolve()),check_existing=True)
     if raw:im.colorspace_settings.name='Non-Color'
     if not im.packed_file:im.pack()
     t=ns.new('ShaderNodeTexImage');t.image=im;t.location=(-890,y)
     return t.outputs[0]
    file=Path(path)/(label+'.jpg');bake(label,spec,hexcol,file)
    lk.new(texture(file,450,False),s['Base Color'])
    norm=ns.new('ShaderNodeNormalMap');norm.location=(-516,-311);norm.inputs['Strength'].default_value=spec[2]
    lk.new(texture(directory/'nor_gl.jpg',-285),norm.inputs['Color']);lk.new(norm.outputs[0],s['Normal'])
    remap=ns.new('ShaderNodeMapRange');remap.location=(-516,105)
    remap.inputs[3].default_value=spec[3]-.19;remap.inputs[4].default_value=spec[3]+.095
    lk.new(texture(directory/'Rough.jpg',82),remap.inputs[0]);lk.new(remap.outputs[0],s['Roughness'])
   mats[label]=m
 return mats

def uv(mesh,verts,faces,cols,inds,D):
 coords=[]
 for poly,face,idx in zip(mesh.polygons,faces,inds):
  label=cols[idx]
  size=D['surfaces'].get(label,[None,1])[1]
  axis=max(range(3),key=lambda i:abs(poly.normal[i]))
  a,b=[(1,2),(0,2),(0,1)][axis]
  # 橡木纹理沿 V 轴，细长台面沿长边铺纹。
  if label in ['timber','walnut','oak'] and axis==2:
   if max(verts[t][0] for t in face)-min(verts[t][0] for t in face)>max(verts[t][1] for t in face)-min(verts[t][1] for t in face):a,b=b,a
  for t in face:coords.extend((verts[t][a]/size,verts[t][b]/size))
 mesh.uv_layers.new().data.foreach_set('uv',np.array(coords,dtype='f'))

def shapes(roundmesh):
 def spin(profile,n=32):
  vs=[(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z) for z,r in profile for j in range(n)]
  fs=[list(range(n))[::-1],list(range(len(vs)-n,len(vs)))]
  for i in range(len(profile)-1):
   for j in range(n):fs.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
  return vs,fs
 vs,fs=roundmesh(24)
 leaf=[];polys=[]
 for j in range(10):
  u=j/9;w=max(.003,.49*math.sin(math.pi*u)**.76);h=.74*math.sin(2.57*u)-.55*u**4
  for i in (-1,0,1):leaf.append((u,w*i,h-.22*abs(i)*w))
  if j:
   for i in [j*3-3,j*3-2]:polys.append((i,i+3,i+4,i+1))
 return dict(tx=([(z,x,y) for x,y,z in vs],fs),ty=([(y,z,x) for x,y,z in vs],fs),leaf=(leaf,polys),
             bell=spin([(-.5,.5),(-.42,.5),(.08,.325),(.26,.24),(.37,.14),(.5,.14)]))

def lighting(B,M,D,sc):
 def point(x,y,z):return M.Vector((x-28,43.65-y,z))
 group=B.data.collections.new('01 · 分区照明');sc.collection.children.link(group)
 for g,x,y,z,w,d,power,warm,target in D['lights']:
  a=B.data.lights.new(g+' · 面光','AREA');a.shape='RECTANGLE';a.size=w;a.size_y=d
  a.energy=power;a.color=(1,.76,.54) if warm else (1,.917,.822)
  o=B.data.objects.new(a.name,a);group.objects.link(o);o.location=point(x,y,z);o['category']='source'
  if target:o.rotation_euler=(point(*target)-o.location).to_track_quat('-Z','Y').to_euler()
 group=B.data.collections.new('02 · 空间标识');sc.collection.children.link(group)
 for g,word,x,y,z,size,ang,col in D['signs']:
  t=B.data.curves.new(word,'FONT');t.body=word;t.align_x='CENTER';t.align_y='CENTER';t.size=size;t.extrude=.003;t.space_character=1.12
  ob=B.data.objects.new(g+' · '+word,t);group.objects.link(ob);ob.location=point(x,y,z)
  ob.rotation_euler=(math.pi/2,0,math.radians(ang));t.materials.append(B.data.materials[col]);ob['category']='wall'
  B.context.view_layer.objects.active=ob;ob.select_set(True)
 B.ops.object.convert(target='MESH');B.ops.object.select_all(action='DESELECT')
 for i,(name,eye,aim,lens) in enumerate(shots,9):
  a=B.data.cameras.new(name);o=B.data.objects.new('%02d · '%i+name,a);group.objects.link(o)
  a.lens=lens;a.clip_end=350;a.clip_start=.045;o.location=point(*eye)
  o.rotation_euler=(point(*aim)-o.location).to_track_quat('-Z','Y').to_euler()
shots=[
 ('老板办公室',(6.05,5.17,2.69),(2.15,2.69,2.69),23),
 ('财务室',(12.75,6.63,2.85),(11.96,2.93,2.39),18),
 ('运营办公区',(19.69,33.62,1.62),(24.04,26.71,1.55),24),
 ('品牌前厅',(51.28,18.26,1.61),(51.74,22.1,1.69),20),
 ('服装专厅',(9.74,19.3,1.58),(15.22,12.83,1.52),26),
 ('接待室',(32.82,17.17,1.53),(36.54,13.58,1.34),23),
 ('管理会议室',(40.64,6.98,2.71),(44.21,3.54,2.62),22),
 ('直播间 01',(6.95,24.7,1.75),(3.44,20.24,1.43),20),
 ('服装仓库',(27.63,77.87,1.89),(28.1,59.45,1.23),26),
 ('拍摄间',(24.69,80.25,1.61),(35,84.32,1.44),20),
 ('员工休息区',(16.45,86.75,1.58),(13.5,81.98,1.22),20),
 ('经理室 A',(22.76,6.78,2.78),(19.18,2.86,2.42),21),
 ('经理室 B',(39.41,6.95,2.73),(36.41,2.87,2.56),22),
 ('湿景位',(43.38,82.15,1.81),(46.68,84.71,.79),25),
 ('直播走道',(9.47,36.18,1.62),(8.85,25.4,1.5),26)]

def environment(B,sc):
 world=sc.world.node_tree;bg=world.nodes.get('Background')
 tex=world.nodes.new('ShaderNodeTexEnvironment')
 tex.image=B.data.images.load(str(Path('textures/homecoming_center_rooftop.exr').resolve()));tex.image.pack()
 tex.location=(-980,-20)
 rays=world.nodes.new('ShaderNodeLightPath');rays.location=(-970,410)
 mix=world.nodes.new('ShaderNodeMixRGB');mix.location=(-410,240)
 mix.inputs[1].default_value=(.93,.97,1,1)
 world.links.new(rays.outputs['Is Camera Ray'],mix.inputs[0])
 gain=world.nodes.new('ShaderNodeVectorMath');gain.operation='SCALE';gain.inputs['Scale'].default_value=15;gain.location=(-704,0)
 world.links.new(tex.outputs[0],gain.inputs[0]);world.links.new(gain.outputs[0],mix.inputs[2])
 world.links.new(mix.outputs[0],bg.inputs[0])

def backrest():
 # 微弧软包靠背，包裹两侧，向上后倾。
 v=[];f=[]
 for j in range(17):
  u=j/16-.5;dz=.19*abs(2*u)**6
  for a,b in [(0,-.5),(1,-.5),(1,.5),(0,.5)]:
   v.append((u,(a-.5)-3.25*u*u+.34*b,b-dz*(b+.5)))
  if j:
   for i in range(4):
    k=j*4;t=(i+1)%4;f.append((k-4+i,k-4+t,k+t,k+i))
 f.extend([(3,2,1,0),(64,65,66,67)])
 return v,f

def landscape(B,M,sc):
 # 西墙上的黄铜日轮和分层山形，独立可编辑浮雕。
 g=B.data.collections['老板办公室']
 for j,col in enumerate(('brass','timber','walnut','felt','ink')):
  vs=[];fs=[];x=.323+j*.009
  for i in range(121):
   u=i/120;y=2.75+2.21*(u-.5)
   h=3.30-.183*j+.17*math.cos(6*u+2*j)+.094*math.sin(10*u+3*j)+.034*math.sin(38*u+j)+.019*math.cos(81*u-3*j)
   vs.extend([(x-28,43.65-y,2.41),(x-28,43.65-y,h)])
   if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
  mesh=B.data.meshes.new('群山');mesh.from_pydata(vs,[],fs);mesh.materials.append(B.data.materials[col])
  ob=B.data.objects.new('西墙 · 山形浮雕',mesh);g.objects.link(ob);ob['category']='wall'
  mod=ob.modifiers.new('浮雕厚度','SOLIDIFY');mod.thickness=.005
shots.extend([
 ('员工茶水台',(20.76,82.96,1.56),(19.33,79.92,1.22),26),
 ('东北电梯厅',(48.56,17.64,1.61),(52.87,16.25,1.52),25)])

from perspectives import additions
shots.extend(row[:4] for row in additions)
