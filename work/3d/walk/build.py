"""在 work/3d 执行 python walk/build.py。仅生成独立漫游页，不改原网页和原模型。"""
from pathlib import Path
import sys, os, subprocess, json, base64, io, tempfile, hashlib
from PIL import Image
from lighting import lighting
here=Path(__file__).resolve().parent
os.chdir(here.parent)
sys.path.insert(0,str(here.parent))
from finishes import shots,bake,backrest,shapes,additions
target=Path(os.getenv('WALK_OUT','../../三楼建模'))
def encode(blob):
    return base64.b64encode(blob).decode()
def photo(img,size,quality=86):
    img.thumbnail((size,size),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    img.convert('RGB').save(buf,format='JPEG',quality=quality)
    return encode(buf.getvalue())
def assets(D,cache):
    lighting(D,cache)
    import bpy
    im=bpy.data.images.load(str(Path('textures/homecoming_center_rooftop.exr').resolve()))
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG'
    sc.view_settings.exposure=4
    im.save_render(str(cache/'sky.jpg'),scene=sc)
    maps={};normals={};album=[]
    for key,spec in D['surfaces'].items():
        f=cache/(key+'.jpg')
        bake(key,spec,D['palette'][key],f)
        maps[key]=photo(Image.open(f),768 if key in ('planks','brick','cement','hall','slab') else 512,88)
        if spec[0] not in normals:
            normals[spec[0]]=photo(Image.open(Path('textures')/spec[0]/'nor_gl.jpg'),512 if key=='brick' else 384,89)
    for j,(name,*_) in enumerate(shots,9):
        im=Image.open(target/'室内视角'/('%02d.jpg'%j))
        album.append([name,photo(im.copy(),1200,83),photo(im,256,80),additions[j-26][-1] if j>=26 else ''])
    return dict(maps=maps,normals=normals,album=album,sky=encode((cache/'sky.jpg').read_bytes()),
                light=encode((cache/'light.webp').read_bytes()),uv=encode((cache/'uv.bin').read_bytes()))
def build(cache):
    cache.mkdir(parents=True,exist_ok=True)
    D=json.loads(Path('data.json').read_text())
    D.update(shots=shots[:17],angles=[a[:5] for a in additions],forms=dict(back=backrest(),**shapes(lambda n: ([],[]))))
    files=[Path('data.json'),Path('finishes.py'),Path('perspectives.py'),*here.glob('*.py'),here/'bake.cpp',*Path('textures').glob('*/*jpg'),*target.glob('室内视角/*.jpg')]
    key=hashlib.sha256(str([(str(p),p.stat().st_mtime_ns) for p in sorted(files)]).encode()).hexdigest()
    assetfile=cache/(key+'.json')
    if not assetfile.exists():
        assetfile.write_text(json.dumps(assets(D,cache),ensure_ascii=False,separators=(',',':')))
    # 两版共用房间说明与效果图顺序，只读取原版文案。
    old=Path('app.js').read_text()
    notes=old[old.index('const materialNotes='):old.index('function src(')]
    js=subprocess.check_output(['esbuild','walk/main.js','--bundle','--target=es2020','--minify','--charset=utf8']).decode()
    page=(here/'index.html').read_text().replace('@@css@@',(here/'style.css').read_text())
    page=page.replace('@@js@@',(notes+';\n'+js).replace('</script>','<\\/script>'))
    page=page.replace('@@data@@',json.dumps(D,ensure_ascii=False,separators=(',',':'))).replace('@@assets@@',assetfile.read_text())
    out=target/'三楼第一人称漫游.html'
    out.write_text(page)
    print(out,out.stat().st_size)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(os.environ.get('WALK_CACHE',tmp)))
