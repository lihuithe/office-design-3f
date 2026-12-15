from pypdf import PdfReader
import re,os,sys
from reportlab.pdfgen.canvas import Canvas
src=PdfReader(os.environ['PDF']).pages[4].get_contents().get_data()
def plan(inc):
 def f(m):
  n=int(m[1]);value=m[2]
  if n in inc: return b'\n'+value+b'\n'
  return b'\n'+b'\n'.join(re.findall(rb'(?:\b[0-9.]+ w|\b[0-9.]+ [0-9.]+ [0-9.]+ (?:RG|rg))\b',value))[-100:] +b'\n' if False else b'\n'
 return re.sub(rb'/OC /oc(\d+) BDC(.*?)EMC',f,src,flags=re.S).decode('latin-1')
basic={1,2,3,5,6,9,12,13,15,16,21,24,25,26,28,29,30,31,33,41,42,43}
if __name__=='__main__':
 can=Canvas("work/test.pdf",pagesize=(1695,2395))
 for extra in (set(),{4},{4,11}):
  can._code.append(plan(basic|extra));can.showPage()
 can.save()
 import pypdfium2 as p
 for j,pg in enumerate(p.PdfDocument('work/test.pdf')):
  pg.render(scale=1800/1695,crop=(285,2395-856,1695-1400,236)).to_pil().save('work/check'+str(j)+'.png')
