import pypdfium2 as p,os,sys
from PIL import Image,ImageDraw,ImageFont
doc=p.PdfDocument(os.environ['PDF'])
def get(n,w,rect=None):
 pg=doc[n-1];pw,ph=pg.get_size()
 if rect is None: rect=0,0,pw,ph
 x,y,X,Y=rect
 return pg.render(scale=w/pw, crop=(x, ph-Y, pw-X, y)).to_pil().convert('RGB')
if __name__=='__main__':
 if len(sys.argv)>1:
  n,w=map(int,sys.argv[1:3]); a=tuple(map(float,sys.argv[4:])) if len(sys.argv)>4 else None; im=get(n,w,a);im.save('work/'+sys.argv[3]+'.png'); print(im.size)
 else:
  chart=Image.new('RGB',(1680,1410),'#cccccc')
  for j in range(len(doc)):
   im=get(j+1,540);im.thumbnail((540,416));x=420*(j%4);y=470*(j//4);im.thumbnail((413,416));chart.paste(im,(x+(420-im.width)//2,y+30));ImageDraw.Draw(chart).text((x+12,y+2),str(j+1),font=ImageFont.load_default(22),fill='#111111')
  chart.save('work/index.png')
