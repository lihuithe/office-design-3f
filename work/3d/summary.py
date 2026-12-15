"""两区概览，使用图册同一套标注与模型相机。"""
from pathlib import Path
import os
dst=Path(os.environ['OUT'])
exec(Path('sheets.py').read_text().split('\ndef plan():')[0].replace("str(OUT/'三楼平面与建模图册.pdf')","str(dst/'南北调整总览.pdf')"))
W,H=1280,1846
c.setPageSize((W,H))
c.setTitle('三楼办公空间 · 南北两区调整')
rec(0,0,W,H,'#FCFCF9')
def block(y,no,title,detail):
 txt(48,y,no,23,'N',warm)
 txt(104,y,title,27,'M')
 txt(W-48,y-1,detail,18,'R',mut,'r')
def label(ix,iy,x,y,t,col):
 width=pdfmetrics.stringWidth(t,'M',18)+32
 ly=y-5
 for co,th in [(white,4.8),(col,1.6)]:ln([(ix,iy),(ix,ly),(x,ly)],co,th)
 disc(ix,iy,5,col,white)
 rec(x-width/2,ly-18,width,36,col,rad=4)
 txt(x,ly+6,t,18,'M',white,'c')
def view(x,y,w,h,n):
 c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0,fill=0)
 rec(x,y,w,h,'#EEEFEA')
 im=Image.open('v%d.png'%n)
 height=w*im.height/im.width
 c.drawImage(embedded(im,'#EEEFEA'),x,H-y-(h+height)/2,w,height)
 c.restoreState()
def photo(n,x,y,w,h,text,code):
 c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0,fill=0)
 ww=max(w,h*1536/960);hh=ww*960/1536
 c.drawImage(str(OUT/'室内视角'/('%02d.jpg'%n)),x+(w-ww)/2,H-y-(h+hh)/2,ww,hh)
 c.restoreState()
 txt(x,y+h+31,text,18,'M')
 txt(x+w,y+h+31,'进入漫游  ›',16,'M',teal,'r')
 c.linkURL('http://office-design.qitingai.com/#'+code,(x,H-y-h-41,x+w,H-y),relative=0,thickness=0)
txt(48,53,'1 号厂房     /     三楼服装直播基地',19,'M',teal)
txt(W-48,53,'无缝微水泥     /     哑光陶砖',19,'M',mut,'r')
txt(46,121,'南北两区调整总览',49,'H')
txt(W-47,119,'北侧办公     ·     南侧茶水、用餐与拍摄',22,'R',ink,'r')
ln([(48,147),(1232,147)],ink,1.4)
block(199,'01','北侧管理区','楼梯西侧三室沿走廊对齐，经理室 B 位于楼梯东侧、会议室旁。')
view(48,227,1184,461,2)
def north(x,y,z):
 a=math.atan2(2.3,10);b=math.atan2(math.hypot(2.3,10),17)
 u=math.cos(a)*(x-12)+math.sin(a)*(3.9-y)
 v=-math.sin(a)*math.cos(b)*(x-12)+math.cos(a)*math.cos(b)*(3.9-y)+math.sin(b)*(z-2.2)
 return 640+1184*u/29.1,457.5-1184*v/29.1
for x,y,z,dx,dy,s,col in [(4.95,3.52,1.9,352,267,'老板办公室   60.8 ㎡',blue),(12,4.55,1.9,627,653,'财务室   60.8 ㎡',blue),(20,2.32,1.9,1017,267,'经理室 A   60.8 ㎡',teal)]:label(*north(x,y,z),dx,dy,s,col)
photo(10,48,706,382,266,'财务室  /  两组四人桌','finance')
photo(20,449,706,382,266,'经理室 A  /  60.8 ㎡','manager')
photo(21,850,706,382,266,'经理室 B  /  43.7 ㎡','managerB')
ln([(48,1032),(1232,1032)],rule,1)
block(1086,'02','南侧休息区与拍摄间','茶水台设在休息区的两扇门之间，取水、热餐分开。')
view(48,1115,1184,369,7)
def south(x,y,z):
 b=math.atan2(9,23)
 return 640+(x-28)*1184/42.8,1299.5-1184*(math.cos(b)*(83.36-y)+math.sin(b)*(z-.7))/42.8
for x,y,z,dx,dy,s,col in [(13.67,80,1.2,248,1154,'双微波炉热餐台',warm),(19.55,80,1.14,414,1154,'茶水台',teal),(13.6,84.28,.45,240,1452,'员工休息区   105.3 ㎡',teal),(20.56,84.73,.7,438,1452,'用餐   12 席',warm),(36,83.41,.1,835,1154,'拍摄间   187.2 ㎡',teal),(46.1,84.64,.07,1120,1452,'湿景与排水',blue)]:label(*south(x,y,z),dx,dy,s,col)
photo(24,48,1502,382,204,'茶水台  /  咖啡与直饮','tea')
photo(42,449,1502,382,204,'员工用餐区','dining')
photo(18,850,1502,382,204,'主场  /  24 × 7.8 m','studio')
ln([(48,1774),(1232,1774)],ink,1.2)
txt(48,1813,'面积按轴线估算。两处原卫生间改用，保留东北侧卫生间。隔墙、厕位与设备条件待现场复核。',16,'R',mut)
txt(1232,1813,'概念方案    /    非施工图',16,'M',teal,'r')
c.save()
