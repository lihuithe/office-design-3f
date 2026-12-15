from vector import plan,basic
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from math import cos,sin,atan2,pi
import os
out='三楼风水选址分析.pdf'
for key,name,face in [('R','STHeiti Light',1),('M','STHeiti Medium',1),('H','Supplemental/Songti',0),('N','HelveticaNeue',1),('L','HelveticaNeue',10)]:
 pdfmetrics.registerFont(TTFont(key,'/System/Library/Fonts/'+name+'.ttc',subfontIndex=face))
W,H=1200,994
c=Canvas(out,pagesize=(W,H),pageCompression=1)
c.setTitle('三楼风水选址分析 ｜ 老板办公室与财务室')
c.setAuthor('1号厂房 · 三层选址研究')
ink='#18322E';text='#273D39';dim='#526763';gray='#647675';paper='#F8F8F3';white='#FFFFFF'
teal='#006657';gold='#924607';blue='#225791';slate='#516970';rule='#C8D2CC'
def rect(x,y,w,h,col,alpha=1):
 c.saveState();c.setFillColor(HexColor(col));c.setFillAlpha(alpha);c.rect(x,H-y-h,w,h,stroke=0,fill=1);c.restoreState()
def label(x,y,txt,s=18,ff='R',co=ink,align='left'):
 c.saveState();c.setFillColor(HexColor(co));c.setFont(ff,s)
 width=pdfmetrics.stringWidth(txt,ff,s)
 if align=='center':x-=width/2
 if align=='right':x-=width
 c.drawString(x,H-y,txt);c.restoreState()
def stroke(pts,col,width=1,dash=None):
 c.saveState();c.setLineWidth(width);c.setLineJoin(1);c.setLineCap(1);c.setStrokeColor(HexColor(col))
 if dash:c.setDash(dash)
 p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
 for a,b in pts[1:]:p.lineTo(a,H-b)
 c.drawPath(p,stroke=1,fill=0);c.restoreState()
def shape(pts,co):
 c.saveState();c.setFillColor(HexColor(co));p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
 for a,b in pts[1:]:p.lineTo(a,H-b)
 p.close();c.drawPath(p,stroke=0,fill=1);c.restoreState()
def circle(x,y,r,fill,edge=None,width=1,dash=None):
 c.saveState()
 if fill:c.setFillColor(HexColor(fill))
 if edge:c.setStrokeColor(HexColor(edge));c.setLineWidth(width)
 if dash:c.setDash(dash)
 c.circle(x,H-y,r,stroke=int(bool(edge)),fill=int(bool(fill)));c.restoreState()
def arrow(x,y,a,col,size=11):
 def pos(b,l):return (x+l*cos(a+b),y+l*sin(a+b))
 shape([(x,y),pos(2.61,size),pos(pi,.68*size),pos(-2.61,size)],col)
rect(0,0,W,H,paper)
label(51,37,'1 号厂房    /    三楼北段',16,'M',teal)
label(1148,37,'服装直播公司     /     风水与通行分析',16,'R',dim,'right')
label(49,94,'老板办公室与财务室选址',41,'H')
label(1148,90,'西北角比电梯厅高 1.2 米，进出要走台阶。',20,'M',ink,'right')
stroke([(51,117),(1149,117)],ink,1.45)
rect(51,132,1098,556,white)
# Superimpose CAD geometry from page 5, preserving vector walls, columns, doors and stairs.
scale=.892
def X(x):return 600+(x-898.5)*scale
def Y(y):return 208+(y-319)*scale
def xy(x,y):return X(x),Y(y)
def cad():
 c.saveState()
 p=c.beginPath();p.rect(X(317),H-Y(846),scale*(1478-317),scale*(846-274));c.clipPath(p,stroke=0,fill=0)
 ratio=scale*1800/1695
 c.translate(X(0),H-Y(0)-2395*ratio);c.scale(ratio,ratio)
 c._code.append(plan(basic))
 c.restoreState()
cad()
rect(X(316),Y(273),scale*1164,scale*576,white,.31)
rect(X(341),Y(324),scale*1115,scale*191,'#7CB698',.075)
for n,x in enumerate([336.6,497,657.6,818.2,978.8,1139.3,1299.8,1460.4]):
 circle(X(x),159,11.1,white,'#A9BAB7',1);label(X(x),164,str(n+1),14,'N',dim,'center')
for n,y in zip('PNMLK',[319,471.2,520,676,830.7]):
 circle(71,Y(y),11.1,white,'#A9BAB7',1);label(71,Y(y)+4.6,n,13.7,'N',dim,'center')
# North arrow with small eastward deviation as in original
nx,ny=1124,185
label(nx+1,154,'北',15,'M',ink,'center')
c.saveState();c.translate(nx,H-ny);c.rotate(-3)
c.setFillColor(HexColor(ink));p=c.beginPath();p.moveTo(0,23);p.lineTo(-7,-15);p.lineTo(0,-11);p.lineTo(7,-15);p.close();c.drawPath(p,stroke=0,fill=1)
c.setFillColor(HexColor(white));p=c.beginPath();p.moveTo(.3,16);p.lineTo(.3,-9.8);p.lineTo(5.3,-12.6);p.close();c.drawPath(p,stroke=0,fill=1);c.restoreState()
def note(x,y,txt,s=15,ff='M',co=slate,bg=white,extra=5):
 xx,yy=xy(x,y)
 w=pdfmetrics.stringWidth(txt,ff,s)
 if bg:rect(xx-w/2-extra,yy-s*.72,w+2*extra,s*1.44,bg,.975)
 label(xx,yy+s*.344,txt,s,ff,co,'center')
def marker(x,y,r,txt,sub,co,fill,alt=False):
 xx,yy=xy(x,y)
 if alt:
  circle(xx,yy,r,white,co,1.7,[5,4]);label(xx,yy-3.5,txt,15.5,'M',co,'center');label(xx,yy+16.8,sub,13.2,'R',co,'center')
 else:
  circle(xx,yy,r+4,fill);circle(xx,yy,r,co);label(xx,yy-3.5,txt,16.4,'M',white,'center');label(xx,yy+18.3,sub,13.6,'R',white,'center')
marker(417,393,55,'老板办公室','背西朝东',teal,'#D3E9DF')
marker(557,397,46,'财务室','靠近 2 轴',gold,'#F3E2CB')
marker(417,757,43,'老板室','平层备选',teal,None,True)
marker(557,757,43,'财务室','平层备选',gold,None,True)
# Reading route only. It stays in the existing open floor.
def route(pts,co,width,dash=None):
 p=[xy(*pt) for pt in pts]
 stroke(p,white,width+3)
 stroke(p,co,width,dash)
route([(1159,725),(1108,761),(633,761)],slate,2.6,[6,6])
arrow(*xy(624,761),pi,slate,13)
route([(1400,645),(1340,645),(1340,725),(1159,725),(1159,495),(480,495)],blue,3.8)
for x,y,a in [(1340,704,pi/2),(1203,725,pi),(1159,576,-pi/2),(1006,495,pi),(703,495,pi),(471,495,pi)]:arrow(*xy(x,y),a,blue,16)
circle(*xy(1159,725),5,blue,white,1.4)
circle(*xy(1430,645),18.4,blue,white,1.5)
label(X(1430),Y(645)+5.9,'梯',16.6,'M',white,'center')
note(1351,762,'常用入口',18,'M',blue)
note(1351,791,'东北侧电梯',14,'R',blue)
note(1058,557,'台阶高差 1.2 米',16,'M',blue)
stroke([xy(1133,557),xy(1148,557)],blue,1.4)
note(480,584,'西侧台阶',14.2,'R',dim)
stroke([xy(431,584),xy(404,584),xy(372,551)],gray,1)
note(1066,377,'北侧高区',20,'M',ink,None)
note(1066,411,'+8.700 m',17,'L',teal,None)
note(902,600,'电梯所在主区',20,'M',ink,None)
note(902,634,'+7.500 m',17,'L',slate,None)
note(771,370,'1 号卫',14,'R',dim)
note(1240,649,'盥洗室',13.6,'M',dim)
note(884,800,'平走到备选位置',15.5,'M',slate)
stroke([(51,688),(1149,688)],rule,1)
label(53,716,'实心圈为首选，虚线圈为备选。圆圈只标位置，不代表房间大小。',15,'R',dim)
stroke([(803,710),(845,710)],blue,3.4);arrow(850,710,0,blue,12);label(859,715,'去高区',15,'M',blue)
stroke([(958,710),(1003,710)],slate,2.4,[5,5]);label(1017,715,'同标高路线',15,'M',slate)
stroke([(51,737),(1149,737)],rule,1)
blocks=[
 (52,'老板室放在西北角','1 至 2 轴，N 至 P 轴之间',teal,['西北属乾。背靠西墙，北窗侧面采光，','符合“背后有靠、前方开阔”的偏好。','房门宜设在南侧偏东，避开西侧台阶。']),
 (435,'财务室放在老板室东侧','2 至 3 轴，N 至 P 轴之间，靠 2 轴',gold,['财务讲究“藏”。与卫生间拉开距离，','门口留转折，避免路过的人看到屏幕','和票据柜。员工在门外交单即可。']),
 (812,'常往返直播间，可选主区','同样靠西，移至 K 至 L 轴之间',slate,['两间一起往南移，老板室仍在西侧。','从电梯过来一路平走，方便来访、','推车送样和员工日常交单。'])]
for xx,t,sub,col,body in blocks:
 label(xx,778,t,23.5,'H',col)
 label(xx,807,sub,16,'M',col)
 for j,ln in enumerate(body):label(xx,844+26*j,ln,17.1,'R',text)
for xx in [412,789]:stroke([(xx,759),(xx,901)],rule,.9)
stroke([(51,923),(1149,923)],ink,1.25)
label(52,950,'图据  /  建施-04 三层平面布置图（局部），方向参照建施-02 指北针，高差核对建施-09 剖面图。',14,'R',dim)
label(52,974,'方位参考《周易·说卦传》。本图仅供选址讨论。原图标注为加工车间，改作直播办公前需另行核实用途和消防条件。',14,'R',dim)
c.linkURL('https://www.shidianguji.com/book/CADAL02040139/chapter/1l7nrwte3ml9q',(105,H-980,230,H-955),relative=0,thickness=0)
label(1148,966,'3F',26,'N',teal,'right')
c.showPage();c.save()
