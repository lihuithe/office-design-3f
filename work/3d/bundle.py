"""所有资源内嵌，双击即可离线查看平面、选址与室内效果图。"""
from pathlib import Path
import os,json,base64,tempfile,io
from PIL import Image
from finishes import shots,bake,additions
out=Path(os.environ['OUT'])
D=json.loads(Path('data.json').read_text())
def encode(b):return base64.b64encode(b).decode()
maps={};normals={}
with tempfile.TemporaryDirectory() as tmp:
 for key,spec in D['surfaces'].items():
  f=Path(tmp)/(key+'.jpg')
  bake(key,spec,D['palette'][key],f)
  im=Image.open(f);im.thumbnail((512,512))
  buf=io.BytesIO();im.save(buf,'JPEG',quality=86)
  maps[key]=encode(buf.getvalue())
  name=spec[0]
  if name not in normals and name in ('microcement','honed_floor','matte_terracotta','satin_metal','powder_steel'):
   normal=Image.open(Path('textures')/name/'nor_gl.jpg')
   normal.thumbnail((512,512), Image.Resampling.LANCZOS)
   buf=io.BytesIO();normal.save(buf,'JPEG',quality=90,subsampling=0)
   normals[name]=encode(buf.getvalue())
album=[]
for j,(name,*_) in enumerate(shots,9):
 f=out/'室内视角'/('%02d.jpg'%j)
 if not f.exists() and os.getenv('DRAFT'):f=Path(os.environ['DRAFT'])/f.name
 im=Image.open(f);im.thumbnail((240,150))
 buf=io.BytesIO();im.save(buf,'JPEG',quality=80)
 album.append([name,encode(f.read_bytes()),encode(buf.getvalue()),additions[j-26][-1] if j>=26 else ''])
h=Path('viewer.html').read_text().replace('@@js@@',Path('app.bundle.js').read_text().replace('</script>','<\\/script>')).replace('@@data@@',Path('data.json').read_text()).replace('@@img@@',encode(Path('v1.png').read_bytes()))
# 保留原 17 视角版的入口与机位顺序，两版始终共用同一套饰面和新渲染图。
for count,file in [(17,'三楼互动模型.html'),(36,'三楼互动模型-36视角.html'),(37,'三楼互动模型-37视角.html')]:
 assert len(album)>=count
 assets=dict(maps=maps,normals=normals,album=album[:count])
 page=h.replace('@@count@@',str(count)).replace('@@assets@@',json.dumps(assets,ensure_ascii=False,separators=(',',':')))
 (out/file).write_text(page)
