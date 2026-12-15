"""按 data.json 中构件顺序分配灯光图集。输出原坐标 XYZ 对应的六个面。"""
import json,math,subprocess
from pathlib import Path
from PIL import Image
import numpy as np

def lighting(D,work):
    walls,lamps,faces=[],[],[]
    def fmt(*args):
        return ' '.join('%.6g'%float(n) for n in args)
    for i,(g,l,k,x,y,z,w,d,h,a,c,idx,b) in enumerate(D['S']):
        if l in ['door','g','light'] or c in ['led','glow','light','glass']:continue
        p=np.array([x,y,z])
        ang=math.radians(a)
        axes=np.array([[math.cos(ang),math.sin(ang),0],[-math.sin(ang),math.cos(ang),0],[0,0,1]])
        dims=[w,d,h]
        if l not in ('p','r','roof','rail') and k not in ('e','leaf','bell') and (l!='decor' or max(dims)>.17):
            half=np.abs(axes).T@np.array(dims)*.5
            if k=='shirt':half*=.84
            if (a%90)==0 or max(w,d)<.55:
                walls.append(fmt(*(p-half),*(p+half)))
        if k!='b' or (l=='decor' and max(dims)<.35):continue
        density={'p':13,'w':14,'wall':17,'top':7,'c':13,'roof':5,'s':10,'r':16,'decor':10}.get(l,14)
        if l=='p' and g=='原建 · 楼板':density=10
        for j in range(6):
            if l in ['p','r'] and j!=4:continue
            if l=='roof' and j!=5:continue
            axis=j//2
            u,v=((1,2),(0,2),(0,1))[axis]
            if dims[u]*dims[v]<.015:continue
            n=axes[axis]*(1-2*(j%2))
            du,dv=axes[u]*dims[u],axes[v]*dims[v]
            sx,sy=[max(2,math.ceil(dims[m]*density)) for m in (u,v)]
            faces.append((sx,sy,i,j,fmt(*(p+n*dims[axis]/2),*du,*dv,*n)))
    for g,x,y,z,w,d,power,warm,point in D['lights']:
        p=np.array([x,y,z])
        aim=(point-p) if point else np.array([0.,0.,-1.])
        aim=aim/np.linalg.norm(aim)
        u=[w,0,0]
        v=[0,d,0]
        if abs(aim[1])>.7:v=[0,0,d]
        if abs(aim[0])>.7:u=[0,0,w]
        rgb=np.array([1.15,.88,.61] if warm else [.93,.98,1.06])*power*.022
        lamps.append(fmt(*p,*u,*v,*aim,*rgb))
    # 由外围窗补充散射天光
    for g,l,k,x,y,z,w,d,h,*_ in D['S']:
        if g!='原建 · 外围护' or l!='g':continue
        size=max(w,d)
        for i in range(math.ceil(size/2.5)):
            t=size*((i+.5)/math.ceil(size/2.5)-.5)
            nx,ny=((1 if x<28 else -1),0) if d>w else (0,(1 if y<10 else -1))
            lamps.append(fmt(x+ny*t+nx*.15,y+nx*t+ny*.15,z,ny*2.5,nx*2.5,0,0,0,h,nx,ny,0,4,4.5,5))
    coords=np.zeros((len(D['S']),6,4),dtype='<u2')
    width=3072
    px=py=0;line=0;tiles=[]
    for sx,sy,i,j,data in sorted(faces,key=lambda f:-f[1]):
        if px+sx+2>width:py+=line;px=line=0
        coords[i,j]=[px+1,py+1,sx,sy]
        tiles.append(f'{px+1} {py+1} {sx} {sy} '+data)
        px+=sx+2;line=max(line,sy+2)
    height=py+line
    assert height<=4096
    print('光照图',width,height,'面数',len(tiles),'灯数',len(lamps),flush=True)
    blob='\n'.join([f'{width} {height}',str(len(walls)),*walls,str(len(lamps)),*lamps,str(len(tiles)),*tiles])
    bin=work/'bake'
    subprocess.run(['c++','-std=c++17','-O3','-ffast-math',str(Path(__file__).with_name('bake.cpp')),'-o',str(bin)],check=True)
    rgb=subprocess.check_output([str(bin)],input=blob.encode())
    Image.frombytes('RGB',(width,height),rgb).save(work/'light.webp',quality=93,method=4)
    coords.tofile(work/'uv.bin')

if __name__=='__main__':
    import sys
    lighting(json.loads(Path('data.json').read_text()),Path(sys.argv[1]))
