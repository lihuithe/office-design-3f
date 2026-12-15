from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A2,landscape
from reportlab.lib.utils import ImageReader
import math,json,os,sys
from pathlib import Path
from PIL import Image
D=json.load(open('data.json'));OUT=Path(os.environ['OUT'])
for key,name,face in [('R','STHeiti Light',1),('M','STHeiti Medium',1),('H','Supplemental/Songti',0),('N','HelveticaNeue',1),('L','HelveticaNeue',10)]:
 pdfmetrics.registerFont(TTFont(key,'/System/Library/Fonts/'+name+'.ttc',subfontIndex=face))
c=Canvas(str(OUT/'三楼平面与建模图册.pdf'),pagesize=A2,pageCompression=1);c.setTitle('1号厂房 · 三楼平面与建模图册');c.setAuthor('服装直播基地 | 方案设计')
W,H=A2
ink='#183731';mut='#527168';teal='#155E51';blue='#384F5B';warm='#9E5C39';sage='#CAD9D1';pale='#EDF2ED';stone='#F6F6F0';white='#FFFFFF';gray='#65746F';rule='#B5C7BE'
def rec(x,y,w,h,fill,a=1,ed=None,lw=.5,rad=0):
 c.saveState();c.setFillColor(HexColor(fill));c.setFillAlpha(a);c.setLineWidth(lw)
 if ed:c.setStrokeColor(HexColor(ed))
 c.roundRect(x,H-y-h,w,h,rad,fill=1,stroke=int(bool(ed)));c.restoreState()
def txt(x,y,t,s=16,font='R',col=ink,align='l',ang=0):
 c.saveState();c.setFont(font,s);c.setFillColor(HexColor(col));c.translate(x,H-y);c.rotate(ang)
 w=pdfmetrics.stringWidth(t,font,s)
 c.drawString(-w*(.5 if align=='c' else 1 if align=='r' else 0),0,t);c.restoreState()
def ln(pts,col=rule,t=.78,dot=None):
 c.saveState();c.setStrokeColor(HexColor(col));c.setLineWidth(t)
 if dot:c.setDash(dot)
 p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
 for x,y in pts[1:]:p.lineTo(x,H-y)
 c.drawPath(p,fill=0,stroke=1);c.restoreState()
def disc(x,y,r,co,ed=None):
 c.saveState();c.setFillColor(HexColor(co))
 if ed:c.setStrokeColor(HexColor(ed))
 c.circle(x,H-y,r,fill=1,stroke=bool(ed));c.restoreState()
def blurb(x,y,lines,s=16,step=25,col=mut):
 for j,t in enumerate(lines):txt(x,y+j*step,t,s,'R',col)
def page(n,t,code):
 global W,H
 W,H=A2 if n==1 else landscape(A2);c.setPageSize((W,H));rec(0,0,W,H,'#FCFCF9')
 txt(47,43,'1 号厂房     /     三层     /     服装直播基地',16,'M',teal);txt(W-47,43,'方案设计     /     '+code,15,'R',mut,'r')
 txt(45,102,t,40,'H');txt(W-47,101,'%02d   /   03'%n,19,'N',teal,'r');ln([(47,126),(W-47,126)],ink,1.25)
def foot(note):
 ln([(47,H-70),(W-47,H-70)],ink,1)
 txt(47,H-38,note,14,'R',mut);txt(W-47,H-38,'概念方案    /    非施工图',14,'M',teal,'r')
def render(idx,x,y,w,h):
 im=Image.open('v%d.png'%idx);scale=min(w/im.width,h/im.height);ww,hh=scale*im.width,scale*im.height
 c.drawImage('v%d.png'%idx,x+(w-ww)/2,H-y-hh-(h-hh)/2,ww,hh,mask='auto')
def dim(a,b,y,lbl):
 ln([(a,y),(b,y)],mut,.73)
 for x in [a,b]:ln([(x-3.1,y+3.1),(x+3.1,y-3.1)],mut,1.15)
 txt((a+b)/2,y-5,lbl,11.8,'L',mut,'c')
def ax(x,y,s):
 disc(x,y,9.12,'#FCFCF9',mut);txt(x,y+3.93,s,11.1,'N',mut,'c')
def plan():
 page(1,'三层平面布置图','西侧 8 间   /   东侧 7 间   /   中部开放')
 scale=72/25.4*5
 X=lambda u:95+u*scale
 Y=lambda u:234+u*scale
 def line(p,col=mut,w=.7,ds=None):ln([(X(x),Y(y)) for x,y in p],col,w,ds)
 rec(X(0),Y(0),scale*56,87.3*scale,'#F3F2ED')
 rec(X(0),Y(-.6),scale*8,scale*.6,'#F3F2ED');rec(X(48),Y(-.6),scale*8,scale*.6,'#F3F2ED')
 fills={'office':'#E6DDCE','work':'#CEE0D7','live':'#F4E3D2','store':'#D6E1E5','show':'#F2E7C7','rest':'#E4E7D6','prep':'#E4E7D6'}
 for r in D['rooms']:
  x,y,u,v=r['a'];rec(X(x),Y(y),scale*(u-x),scale*(v-y),fills[r['t']])
 for i in range(8):
  x=i*8;line([(x,-2),(x,88.04)],'#A9B5B0',.38,[3,4]);ax(X(x),Y(-3.07),str(i+1))
  if i:dim(X(x-8),X(x),176,'8000')
 dim(X(0),X(56),151,'56000')
 ys=[0,7.6,10,17.8,25.5,33.2,40.9,48.38,48.68,56.4,64.1,71.8,79.5,87.3]
 labels=['P','N','M','L','K','J','H','G','F','E','D','C','B','A']
 for j,y in enumerate(ys):
  line([(-1.13,y),(56.6,y)],'#A2AFA8',.36,[3,4])
  yy=Y(y)+(-8.5 if j==7 else 8.5 if j==8 else 0)
  ax(66,yy,labels[j])
  if j and j!=8:txt(47,(Y(y)+Y(ys[j-1]))/2,str(round(1000*(y-ys[j-1]))),10,'L',mut,'c',90)
 ln([(30,Y(0)),(30,Y(87.3))],gray,.65)
 for y in [0,87.3]:ln([(25,Y(y)),(35,Y(y))],gray)
 rec(21,Y(43.65)-31,18,62,'#FCFCF9')
 txt(34,Y(43.65),'87300',11.3,'N',ink,'c',90)
 # vector top views of same mesh components
 for g,l,k,x,y,z,w,d,h,r,col,ix,el in sorted(D['S'],key=lambda v:v[5]+v[8]/2):
  if l not in ['f','r','s','rail'] or D['objects'][ix] in ['通道侧定位线','地面引导线']:continue
  if k=='shirt':
   if round(x*10+y*10)%3!=0:continue
  elif min(w,d)<.095 and max(w,d)<.33:continue
  if col=='glass':continue
  if g.startswith('原建'):co='#D0D5D0'
  elif l=='r':co='#DED7C5'
  elif col in ['ink','graphite','black','screen','night','dark','steel','deep','teal']:co='#59706B'
  elif col in ['leaf','fern','green','sage','olive']:co='#92AF91'
  elif col in ['package','walnut','timber','wood','brass','cocoa','oak','rust','clay','rose']:co='#C6A98C'
  elif col in ['white','tile','plaster','linen','light']:co='#FCF9F1'
  else:co='#B7C7BD'
  c.saveState();c.translate(X(x),H-Y(y));c.rotate(-r);c.setLineWidth(.32);c.setFillColor(HexColor(co));c.setStrokeColor(HexColor('#667E76'))
  if k in ('e','o'):c.ellipse(-w*scale/2,-d*scale/2,w*scale/2,d*scale/2,stroke=1,fill=1)
  else:c.rect(-w*scale/2,-d*scale/2,w*scale,d*scale,stroke=1,fill=1)
  c.restoreState()
 for x,y,u,v,doors,k,z,th,g in D['walls']:
  hori=y==v
  start,end=sorted((x,u) if hori else (y,v))
  def section(a,b):
   if b-a<.005:return
   L=[(a,y),(b,y)] if hori else [(x,a),(x,b)]
   line(L,ink,scale*th if k!='ext' else 2.23)
   if k in ('ext','glass'):line(L,'#F6FFFF',1.05 if k=='ext' else .68)
  s=start
  for m,w in doors:
   section(s,m-w/2);s=m+w/2
   if hori:pts=[(m-w/2,y),(m+w/2,y)]
   else:pts=[(x,m-w/2),(x,m+w/2)]
   line(pts,gray,.55,[2,2])
   for u1,v1 in pts:disc(X(u1),Y(v1),1.27,ink)
  section(s,end)
 for g,l,k,x,y,z,w,d,h,r,col,ix,el in D['S']:
  if l=='c':rec(X(x-w/2),Y(y-d/2),w*scale,d*scale,ink)
  if l=='w' and w==3.1 and d==3.1:
   rec(X(x-1.55),Y(y-1.55),3.1*scale,3.1*scale,'#D3DFD8',ed=ink,lw=1.1)
   for sign in [-1,1]:line([(x-1.5,y-sign*1.5),(x+1.5,y+sign*1.5)],gray,.68)
 for a,e in [(1.62,32),(42,56)]:line([(a,10),(e,10)],teal,1.75)
 for y in [48.38,48.68]:line([(8,y),(48,y)],mut,.6,[7,3])
 # original rescue openings
 for a,b in [(0,14),(0,30.4),(0,40.33),(0,60.83),(0,80.38),(56,8.99),(56,26.63),(56,42.01),(56,57.3),(56,70.98),(18.7,0),(32.88,0),(16.99,87.3),(36.74,87.3)]:
  disc(X(a),Y(b),3.38,'#A24C33',white)
 for x,y,title,sub,kind,z in D['tags']:
  size=13.2;cc=ink;bg=white
  if kind=='live':title=title.replace('直播间 ','直播 ');bg='#955739';cc=white;y-=.09
  if kind=='base':size=10.7;cc=gray;sub=''
  if kind=='lift':size=11.3;bg=warm;cc=white;sub='';x=50.45
  if kind=='office':size=12 if title=='老板办公室' else 11.65;bg=teal;cc=white
  if kind=='prep':size=12;sub=''
  if kind in ('store','work'):size=17;bg=teal if kind=='work' else blue;cc=white
  if kind in ('show','rest'):size=12.6
  if title=='品牌前厅':title='前厅';sub=''
  if title=='服装专厅':size=16;sub='开放选款'
  if title=='员工休息区':sub='78 ㎡'
  if title=='会议室':sub='12 席'
  if title=='财务室':size=11.2
  if title=='样衣周转':y-=.02
  if title=='服装仓库':sub='1,246.4 ㎡'
  if title=='开放茶水区':title='茶水区'
  if title=='运营办公区':sub='5 组 × 10 席'
  if title=='化妆与更衣':title='妆造与更衣'
  if title=='验货与打包':title='打包';size=11.6
  if title=='当班样衣':size=12
  ss=10.9 if size<15 else 12.6
  width=max(pdfmetrics.stringWidth(title,'M',size),pdfmetrics.stringWidth(sub,'R',ss))+10
  height=size+(ss+6 if sub else 0)+7
  rec(X(x)-width/2,Y(y)-height/2,width,height,bg,.956,rad=3)
  txt(X(x),Y(y)+.345*size-(ss+4)/2*bool(sub),title,size,'M',cc,'c')
  if sub:txt(X(x),Y(y)+.5*size+ss*.38+3,sub,ss,'R',cc,'c')
 for x in [10.53,45.38]:
  for y in [31.6,63.2]:txt(X(x)+4,Y(y),'通道约 3.6 m',11.8,'M',mut,'c',90)
 for x1,x2,t in [(0,8,'8000'),(8,11.6,'3600'),(11.6,44.4,'32800'),(44.4,48,'3600'),(48,56,'8000')]:
  dim(X(x1),X(x2),1503,t)
 txt(X(28),1528,'横向分配参考办公及仓储段，通道尺寸按轴线至分区边缘计。',13.1,'R',mut,'c')
 for j in range(4):rec(96+2.5*scale*j,1555,2.5*scale,6,ink if j%2==0 else white,ed=ink)
 for j in [0,2,4]:txt(96+j*scale*2.5,1578,str(int(j*2.5)),11.5,'L',mut,'c')
 txt(252,1563,'m',12,'L',mut)
 txt(887,1568,'A2 竖版原寸打印    1 ∶ 200      /      尺寸单位 mm',14,'M',ink,'r')
 x=918
 ln([(903,160),(903,1578)],rule,.7)
 txt(x,176,'整层布局',22,'H')
 txt(1124,166,'北',14,'M',ink,'c');ln([(1114,202),(1125,173),(1132,203),(1123,196),(1114,202)],ink,1.56);ln([(1125,174),(1123,195)],ink,2.5)
 blurb(x,218,['两侧各留一列直播间，房门','朝内开向纵向走道。','运营与仓储共用中间大开间，','用家具和地材区分用途。'],15.3,23)
 txt(x,342,'主要空间',21,'H')
 items=[('运营工位','50 席'),('西侧直播间','8 间'),('东侧直播间','7 间'),('直播间合计','921.4 ㎡'),('开放仓储区','1,246.4 ㎡'),('运营办公区','472.3 ㎡'),('服装专厅','223.1 ㎡'),('接待室','58.5 ㎡'),('员工休息区','78.0 ㎡'),('老板办公室','60.8 ㎡'),('财务室','30.4 ㎡'),('总经理室','43.7 ㎡'),('会议室','60.8 ㎡')]
 for j,(k,l) in enumerate(items):
  y=383+j*35;txt(x,y,k,15.5,'R');txt(1143,y,l,15.3,'M',teal,'r');ln([(x,y+11),(1143,y+11)],rule,.57)
 blurb(x,848,['按轴线或地面分区估算，','未扣墙柱。仓储含拣选、打包','和区内走道。'],14.6,22)
 txt(x,960,'通行与高差',21,'H')
 blurb(x,999,['东北电梯为日常入口。北端','管理区高出主区 1.20 m，','原有两处台阶连接。','南侧电梯靠近打包区，货运','条件需向物业确认。'],15,23)
 txt(x,1157,'图例',21,'H')
 for j,(k,name) in enumerate([('work','运营工位'),('store','仓储及打包'),('live','直播间'),('show','展示接待'),('office','管理办公'),('prep','妆造与休息')]):
  y=1193+j*30;rec(x,y-12,23,14,fills[k],ed=rule);txt(x+34,y,name,14.4,'R')
 disc(x+10,1370,4,'#A24C33');txt(x+34,1374,'原消防救援口示意',14.5,'R')
 rec(x+6,1397,8,8,ink);txt(x+34,1405,'原结构柱',14.5,'R')
 txt(x,1455,'深化前核实',21,'H')
 blurb(x,1491,['厂房用途、楼板荷载、疏散及','排烟需另行复核。门窗及楼梯','仅表达位置，现场以实测为准。'],14.65,23)
 foot('图据   /   1 号厂房建筑竣工图   ·   建施-04 三层平面布置图、建施-09 剖面图，方向参照建施-02。')
 c.showPage()
plan()
page(2,'两侧直播，中间留给运营和仓储','整层鸟瞰与空间组织')
rec(46,148,899,931,'#F0F1EB');render(1,54,152,883,925)
x=990
txt(x,187,'从东北侧电梯进入',26,'H')
blurb(x,231,['前厅与服装专厅相连，访客可在接待室洽谈，','员工可直接进入运营区。北侧保留管理区，老板室','在西北角，财务室紧邻其东侧。'],18.5,32)
ln([(x,339),(W-48,339)])
txt(x,385,'工位集中成组',26,'H')
blurb(x,430,['50 个工位排成 5 组，每组 10 席。矮柜和地面材质','标识边界，工位与仓储之间留横向通道。','两侧的圆桌可供小组临时讨论。'],18.5,32)
ln([(x,535),(W-48,535)])
txt(x,585,'样衣从中间送往两侧',26,'H')
blurb(x,630,['同向布置 22 组挂装架和 18 组箱装货架，中间留出','拣选通道。可把当天上播服装集中在靠工位的一排，','两侧直播间都能就近领取。南端设 4 张验货打包台。'],18.5,32)
ln([(x,736),(W-48,736)])
txt(x,787,'必要的房间保留隔墙',26,'H')
blurb(x,832,['直播间共用相邻隔墙。管理、财务、会议和接待保留','独立空间，妆造区用更衣帘。中央办公与仓储暂按','开放方式建模，实际分隔以专业复核结果为准。'],18.5,32)
ln([(x,944),(W-48,944)])
txt(x,988,'模型查看',19,'M',teal)
blurb(x,1026,['打开互动模型，点左侧区域或房间标签查看局部。','关闭“降低墙体”可查看围合效果。'],17.4,29)
foot('Blender 三维模型   /   屋顶与吊顶省略，外窗及设备按概念体量表达。朝向和位置以第 1 页为准。')
c.showPage()
page(3,'管理、选款、办公与直播','模型局部视图')
for j,(idx,cap,body) in enumerate([(2,'西北角  /  老板办公室与财务室','老板桌背靠西墙。财务室按 4 人配置，入口内侧设置遮挡。'),(4,'北侧  /  服装专厅与接待室','开放式挂架和陈列台可按上新节奏调整，接待室在专厅东侧。'),(5,'中部  /  50 个运营工位','5 组双面长桌为固定工位，旁边的临时讨论座位不计入 50 席。'),(3,'外围  /  直播间','每间约 59.8 至 62.4 ㎡，配布景、双灯、相机、中控台和挂衣架。')]):
 x=48+j%2*805;y=150+j//2*478
 rec(x,y,778,370,'#F1F1EB');render(idx,x,y,778,370)
 txt(x,y+406,cap,23,'H');txt(x,y+438,body,16.8,'R',mut)
foot('局部图降低了墙体以展示设备。直播间的遮光与隔音、空调新风及配电尚需深化，原有救援口及排烟窗须现场核对。')
c.showPage();c.save()
