"""使用三维模型生成整层俯视、剖视和独立空间的正交投影。仅切换渲染可见性，不保存场景。"""
import bpy as B,mathutils as M,os,sys
from pathlib import Path
from math import ceil
out=Path(os.environ['OUT']).resolve()
dst=out/'三维视图';dst.mkdir(parents=True,exist_ok=True)
B.ops.wm.open_mainfile(filepath=str(out/'三楼服装直播基地.blend'))
sc=B.context.scene
if os.getenv('METAL','1')=='1':
    prefs=B.context.preferences.addons['cycles'].preferences
    if prefs.get_devices_for_type('METAL'):
        prefs.compute_device_type='METAL'
        for dev in prefs.devices:dev.use=dev.type=='METAL'
        sc.cycles.device='GPU'
sc.cycles.use_denoising=True
sc.cycles.diffuse_bounces=2
sc.cycles.max_bounces=4
sc.cycles.samples=int(os.getenv('SAMPLES',14))
sc.render.resolution_percentage=int(os.getenv('PCT',100))
sc.render.film_transparent=True
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
cam=B.data.cameras.new('正交剖视')
o=B.data.objects.new('正交剖视',cam)
sc.collection.objects.link(o)
cam.type='ORTHO';sc.camera=o
def point(x,y,z):return M.Vector((x-28,43.65-y,z))
def render(label,center,direction,width,height,pixels,near=.05,far=270):
    if len(sys.argv)>1 and label.split('-')[0] not in sys.argv[1:]:return
    q=point(*center)
    dv=M.Vector(direction).normalized()
    o.location=q+dv*120
    o.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler() if abs(dv.z)<.9999 else (0,0,0)
    cam.clip_start=near;cam.clip_end=far
    cam.ortho_scale=max(width,height)
    scale=pixels/cam.ortho_scale
    sc.render.resolution_x=round(scale*width)
    sc.render.resolution_y=round(scale*height)
    sc.render.filepath=str(dst/(label+'.png'))
    B.context.view_layer.update()
    B.ops.render.render(write_still=True)
def visible(mode,name=None,box=None):
    for obj in sc.objects:
        if obj.type=='CAMERA' or obj.type=='LIGHT' and obj.data.type=='SUN':continue
        cat=obj.get('category')
        obj.hide_render=False
        if mode=='plan':
            obj.hide_render=cat in ('roof','light','source','top','door') or cat=='wall' and '标识' in obj.name
        if mode=='axon':
            x,y,X,Y=box
            match=obj.name.startswith(name+' · ')
            obj.hide_render=not match or cat in ('roof','light','source','top','door','d') or '显示屏' in obj.name
            if match and cat in ('wall','w','g'):
                a=obj.location.x+28;b=43.65-obj.location.y
                # 朝向镜头的南墙、东墙移出视线，保留背墙与独立屏风。
                if (a>X-.35 and '背板' not in obj.name) or b>Y-.35 or '北窗百叶' in obj.name or '可收遮光帘' in obj.name or ('共用隔墙' in obj.name and a>x+.25):obj.hide_render=True

visible('plan')
render('floor',(28,43.35,1),(0,0,1),56.4,88.25,3000)
visible('side')
# 正交相机近裁面与目标剖切线重合，远裁面限定剖切深度。
for tag,y,deep,base in [('north',6.65,7.5,1.2),('live',30.65,5.34,0),('south',86.22,6.86,0)]:
    render(tag,(28,y,2.19+base/2),(0,-1,0),56.1,4.7-base,3320,120,120+deep)
render('length',(19.2,43.35,2.16),(-1,0,0),88.2,4.92,4130,120,126.1)
zones=[
 ('boss','老板办公室',(0,-.5,8,7.6),1.2,1,1),
 ('finance','财务室',(8,0,16,7.6),1.2,1,-1),
 ('live01','直播间 01',(0,17.8,8,25.5),0,1,1),
 ('manager','经理室 A',(16,0,24,7.6),1.2,1,1),
 ('managerb','经理室 B',(34.25,0,40,7.6),1.2,1,1),
 ('studio','拍摄间',(24,79.5,48,87.3),0,1,-1),
 ('pantry','员工休息区',(18.15,79.5,21,81.8),0,1,-1),
 ('lounge','员工休息区',(10.5,79.5,24,87.3),0,1,-1)]
def isolate(tag,name,mode):
    visible(mode)
    if tag not in ('lounge','studio','pantry'):return
    # 保留本室围护与结构，避免相邻房间的设备进入剖视。
    for ob in sc.objects:
        if ob.type!='MESH':continue
        if mode=='side' and tag=='studio' and ob.name.startswith('拍摄间 · 共用隔墙'):
            ob.hide_render=True
            continue
        if ob.name.startswith(name+' · '):continue
        if ob.get('category')=='c':continue
        if mode=='side' and ob.name.startswith(('原建 · 外围护','原建 · 东南梯厅 · 墙 037')):continue
        if tag=='lounge' and ob.name.startswith('拍摄间 · 共用隔墙'):continue
        ob.hide_render=True
for tag,name,box,base,front,side in sorted(zones,key=lambda row:row[0]=='pantry'):
    if len(sys.argv)>1 and tag not in sys.argv[1:]:continue
    x,y,X,Y=box
    midx=(x+X)/2;midy=(y+Y)/2;w=X-x;d=Y-y
    h=2.75 if tag=='pantry' else 4.49-base;midz=base+h/2-.06
    isolate(tag,name,'plan')
    render(tag+'-top',(midx,midy,1),(0,0,1),w,d,1536)
    isolate(tag,name,'side')
    render(tag+'-front',(midx,midy,midz),(0,-front,0),w,h,1650,120-d/2+{'finance':.89,'manager':.3,'managerb':.3}.get(tag,.425),120+d/2+.11)
    # 让剖面越过拍摄间西墙、茶桌与沙发，以显示湿景接口、取水台与餐位。
    depth={'boss':.84,'studio':.32,'pantry':.04,'lounge':6.31,'manager':.38,'managerb':.38}.get(tag,.32)
    render(tag+'-side',(midx,midy,midz),(side,0,0),d,h,1500,120-w/2+depth,120+w/2+.11)
    visible('axon',name,box)
    if tag=='pantry':
        # 同一房间的冷热台共用材质与构件，按空间范围裁出茶水台详图。
        import bmesh
        for ob in sc.objects:
            if ob.type!='MESH' or ob.hide_render:continue
            if ob.get('category') in ('p','w','g'):ob.hide_render=True;continue
            ob.data=ob.data.copy()
            mesh=bmesh.new();mesh.from_mesh(ob.data)
            def inside(v):
                a,b,c=ob.matrix_world@v.co
                return x<=a+28<=X and y<=43.65-b<=Y
            bmesh.ops.delete(mesh,geom=[v for v in mesh.verts if not inside(v)],context='VERTS')
            mesh.to_mesh(ob.data);mesh.free()

    render(tag+'-axon',(midx,midy,base+1.02),(5,-11,11),w*.92+d*.42+.78,(w*.42+d*.92)*.707+3.15,1430)
