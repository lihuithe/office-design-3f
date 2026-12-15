"""A 方案的可平铺表面。生成基础色、OpenGL 切线法线和粗糙度，沿用工程色板。"""
from pathlib import Path
import numpy as np
from PIL import Image

N = 1024

def smooth_noise(rng, n, width=None):
    # 周期插值保证跨 UV 边界的色调和法线连续。
    a = rng.standard_normal((n, width or n), dtype=np.float32)
    for axis, count in enumerate(a.shape):
        x = np.arange(N, dtype=np.float32) * count / N
        left = x.astype(int)
        u = (x-left).astype(np.float32)
        w = (u*u*(3-2*u)).reshape((-1,1) if axis==0 else (1,-1))
        a = np.take(a,left,axis)*(1-w) + np.take(a,(left+1)%count,axis)*w
    return a

def write(name, albedo, height, roughness):
    path = Path('textures') / name
    path.mkdir(exist_ok=True)
    dx,dy = ((np.roll(height,1,i)-np.roll(height,-1,i))*.5 for i in (1,0))
    normals = np.stack([dx,-dy,np.ones_like(dx)], axis=2)
    normals /= np.linalg.norm(normals,axis=2,keepdims=True)
    def output(file, values):
        v = np.clip(np.rint(values),0,255).astype(np.uint8)
        Image.fromarray(v).save(path/file, quality=96, subsampling=0)
    output('Diffuse.jpg',170*albedo)
    output('nor_gl.jpg',127.5*(1+normals))
    # finishes.py 的粗糙度映射以 2/3 为色板给出的中值。
    output('Rough.jpg',170+roughness)

def generate():
    rng = np.random.default_rng(301)
    sand = smooth_noise(rng,320)
    grain = rng.standard_normal((N,N), dtype=np.float32)
    base = .006*smooth_noise(rng,16)+.004*smooth_noise(rng,61)
    write('microcement',1+base+.009*sand+.008*grain,.11*sand+.06*grain,9*sand+7*grain)
    write('honed_floor',1+.004*smooth_noise(rng,66)+.004*grain,.052*sand+.043*grain,8*sand)
    write('powder_steel',1+.006*grain,.055*grain,7*grain)
    line = smooth_noise(rng,930,7)
    write('satin_metal',1+.013*line+.004*grain,.044*line+.02*grain,10*line+3*grain)
    # 310×77.5 mm 模数，半砖错缝。砖口倒角与凹入填缝共用高度场。
    y,x = np.indices((N,N))
    row = y//64
    u = (x + (row%2)*128)%N
    d = np.minimum(128-np.abs((u+.5)%256-128),32-np.abs((y+.5)%64-32))
    a = np.clip((d-1.)/3.3,0,1)
    edge = a*a*(3-2*a)
    tile = rng.uniform(.968,1.032,(16,4))[row,u//256]
    write('matte_terracotta',.64+(tile-.64)*edge+.005*grain,
          2.48*edge+.042*grain,7*grain+50*(1-edge))

if __name__=='__main__':
    generate()
