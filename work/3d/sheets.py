from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A2,landscape
from reportlab.lib.utils import ImageReader
import math,json,os,sys
from pathlib import Path
from PIL import Image
import io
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
 key='page%d'%n
 c.bookmarkPage(key);c.addOutlineEntry('%02d   %s'%(n,t),key,level=0)
 txt(45,102,t,40,'H');txt(W-47,101,'%02d   /   52'%n,19,'N',teal,'r');ln([(47,126),(W-47,126)],ink,1.25)
 if n!=43:
  rec(W-266,73,112,36,pale,rad=4);txt(W-210,97,'视角索引',16,'M',teal,'c')
  c.linkRect('视角索引','page43',(W-266,H-109,W-154,H-73),relative=0,thickness=0)
def foot(note):
 ln([(47,H-70),(W-47,H-70)],ink,1)
 txt(47,H-38,note,14,'R',mut);txt(W-47,H-38,'概念方案    /    非施工图',14,'M',teal,'r')
def embedded(im,bg='#F1F1EB'):
 if im.mode=='RGBA':
  flat=Image.new('RGB',im.size,bg);flat.paste(im,mask=im.getchannel('A'));im=flat
 stream=io.BytesIO();im.convert('RGB').save(stream,'JPEG',quality=94,subsampling=0);stream.seek(0)
 return ImageReader(stream)
def render(idx,x,y,w,h):
 im=Image.open('v%d.png'%idx);scale=min(w/im.width,h/im.height);ww,hh=scale*im.width,scale*im.height
 c.drawImage(embedded(im,'#F0F1EB' if idx==1 else '#F1F1EB'),x+(w-ww)/2,H-y-hh-(h-hh)/2,ww,hh,mask='auto')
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
 fills={'office':'#E6DDCE','work':'#CEE0D7','live':'#F4E3D2','store':'#D6E1E5','show':'#F2E7C7','rest':'#E4E7D6','prep':'#F4E3D2','shoot':'#CDE4DA'}
 for r in D['rooms']:
  for x,y,u,v in [r['a']]+([r['annex']] if 'annex' in r else []):
   rec(X(x),Y(y),scale*(u-x),scale*(v-y),fills[r['t']])
 x,y,u,v=D['wet']['a']
 rec(X(x),Y(y),scale*(u-x),scale*(v-y),'#BDD6DF')
 dx,dy,length=D['wet']['drain']
 line([(dx,dy-length/2),(dx,dy+length/2)],blue,2.5)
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
  if title=='员工休息区':sub='';size=11.7
  if kind=='shoot':size=14;sub='187.2 ㎡';bg=teal;cc=white
  if kind=='wet':title='湿景';sub='';size=10.8;x=46.01;bg=blue;cc=white
  if title=='会议室':sub='12 席'
  if title=='财务室':size=11.2
  if title in ('经理室 A','经理室 B'):size=9.75
  if title=='样衣周转':y-=.02
  if title=='服装仓库':sub='1,246.4 ㎡'
  if title=='茶水台':size=10.6;y+=.52
  if title=='运营办公区':sub='5 组 × 10 席'
  if title=='员工用餐区':title='用餐 12 席';size=10.5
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
 items=[('运营工位','50 席'),('西侧直播间','8 间'),('东侧直播间','7 间'),('直播间合计','921.4 ㎡'),('开放仓储区','1,246.4 ㎡'),('运营办公区','472.3 ㎡'),('服装专厅','223.1 ㎡'),('接待室','58.5 ㎡'),('员工休息区','105.3 ㎡'),('拍摄间','187.2 ㎡'),('老板办公室','60.8 ㎡'),('财务室','60.8 ㎡'),('经理室 A','60.8 ㎡'),('经理室 B','43.7 ㎡'),('休息区茶水台','2.68 m'),('会议室','60.8 ㎡')]
 for j,(k,l) in enumerate(items):
  y=378+j*26.6;txt(x,y,k,15.5,'R');txt(1143,y,l,15.3,'M',teal,'r');ln([(x,y+11),(1143,y+11)],rule,.57)
 blurb(x,848,['按轴线或地面分区估算，','未扣墙柱。仓储含拣选、打包','和区内走道。'],14.6,22)
 txt(x,960,'通行与高差',21,'H')
 blurb(x,999,['东北电梯为日常入口。北端','管理区高出主区 1.20 m，','原有两处台阶连接。','南侧电梯靠近打包区，货运','条件需向物业确认。'],15,23)
 txt(x,1157,'图例',21,'H')
 for j,(k,name) in enumerate([('work','运营工位'),('store','仓储及打包'),('live','直播间'),('show','展示接待'),('office','管理办公'),('rest','员工休息'),('shoot','拍摄间')]):
  y=1191+j*25;rec(x,y-12,23,14,fills[k],ed=rule);txt(x+34,y,name,14.4,'R')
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
blurb(x,231,['前厅与服装专厅相连，访客可在接待室洽谈，','员工可直接进入运营区。北侧楼梯以西依次为老板','办公室、财务室和经理室 A，楼梯以东为经理室 B。'],18.5,32)
ln([(x,339),(W-48,339)])
txt(x,385,'工位集中成组',26,'H')
blurb(x,430,['50 个工位排成 5 组，每组 10 席。矮柜和地面材质','标识边界，工位与仓储之间留横向通道。','两侧的圆桌可供小组临时讨论。'],18.5,32)
ln([(x,535),(W-48,535)])
txt(x,585,'样衣从中间送往两侧',26,'H')
blurb(x,630,['同向布置 22 组挂装架和 18 组箱装货架，中间留出','拣选通道。可把当天上播服装集中在靠工位的一排，','两侧直播间都能就近领取。南端设 4 张验货打包台。'],18.5,32)
ln([(x,736),(W-48,736)])
txt(x,787,'南侧留出独立拍摄间',26,'H')
blurb(x,832,['休息区和拍摄间以整面直墙分隔。西侧休息区设','热餐台、12 个餐位和靠墙卡座。东侧拍摄间留空，','最东端预留湿景和排水。局部布置见第 4 页。'],18.5,32)
ln([(x,944),(W-48,944)])
txt(x,988,'模型查看',19,'M',teal)
blurb(x,1026,['打开互动模型，点左侧区域或房间标签查看局部。','关闭“降低墙体”可查看围合效果。'],17.4,29)
foot('Blender 三维模型   /   鸟瞰图隐藏顶板和灯具管线，第 43 页可按机位查阅室内效果。第 44 至 52 页为整层剖视和分区三视图。')
c.showPage()
page(3,'管理、选款、办公与直播','模型局部视图')
for j,(idx,cap,body) in enumerate([(2,'北侧  /  老板办公室、财务室与经理室 A','三间各约 60.8 ㎡，沿走廊对齐。经理室 B 位于楼梯另一侧，紧邻会议室。'),(4,'北侧  /  服装专厅与接待室','开放式挂架和陈列台可按上新节奏调整，接待室在专厅东侧。'),(5,'中部  /  50 个运营工位','5 组双面长桌为固定工位，旁边的临时讨论座位不计入 50 席。'),(3,'外围  /  直播间','每间约 59.8 至 62.4 ㎡，配布景、双灯、相机、中控台和挂衣架。')]):
 x=48+j%2*805;y=150+j//2*478
 rec(x,y,778,370,'#F1F1EB');render(idx,x,y,778,370)
 txt(x,y+406,cap,23,'H');txt(x,y+438,body,16.8,'R',mut)
foot('局部图降低了墙体以展示设备。直播间的遮光与隔音、空调新风及配电尚需深化，原有救援口及排烟窗须现场核对。')
c.showPage()
page(4,'南侧拍摄间与员工配套','B 至 A 轴   /   上北下南')
# 南侧正投影与第 7 号正交相机共用相同的构图。
left=48;span=W-2*left;sh=span*792/2568;top=152
rec(left,top,span,sh,'#F1F1EB');render(7,left,top,span,sh)
def sx(x):return W/2+(x-28)*span/42.8
def pin(x,y,label,end,co=teal):
 px=sx(x)
 ln([(px,y+8),(px,end)],white,3.5)
 ln([(px,y+8),(px,end)],co,1.25)
 disc(px,end,5.4,white);disc(px,end,3.6,co)
 width=pdfmetrics.stringWidth(label,'M',16)+24
 rec(px-width/2,y-16,width,32,co,rad=4)
 txt(px,y+5.5,label,16,'M',white,'c')
pin(9.25,196,'通道',324,blue)
pin(13.72,196,'热餐台',287)
pin(19.57,196,'茶水台',287,teal)
pin(13.76,601,'沙发区',465)
pin(20.4,601,'12 个餐位',459)
pin(23.46,196,'软包卡座',328)
pin(28,196,'2.6 m 双扇门',260,warm)
pin(45,196,'东侧入口',264,blue)
pin(46.1,601,'湿景位',453,blue)
for a,b,desc in [(10.5,24,'13.5 m'),(24,48,'24.0 m')]:
 dim(sx(a),sx(b),565,desc)
txt(sx(36),396,'拍摄间',30,'H',teal,'c')
txt(sx(36),428,'24 × 7.8 m    /    约 187.2 ㎡',17.5,'M',teal,'c')
txt(sx(36),458,'中间留空，按拍摄主题搭景',16.5,'R',mut,'c')
txt(66,620,'南侧局部鸟瞰    /    降低墙体显示',14,'R',mut)
ln([(48,669),(W-48,669)],ink,1)
rec(48,695,520,396,'#F1F1EB');render(8,48,695,520,396)
for n,px,py in [(1,194,760),(2,428,812)]:
 ln([(px,py),(233,760) if n==1 else (416,851)],blue,1.3)
 disc(px,py,14,blue,white);txt(px,py+5,str(n),14,'N',white,'c')
x=607
txt(x,733,'洗头与浴室搭景',25,'H')
txt(x,775,'湿景位移至东端，约 3.4 × 4.2 m。',17,'R',mut)
for n,y,title,lines in [(1,836,'墙面接口',['上方预留冷、热水口，下方预留洗头盆排水口。','洗头盆按拍摄需要接入，平时收走。']),(2,978,'地面排水',['沿墙布置 2.8 m 线性地漏，格栅可拆洗。','湿景位不设固定隔断，可按布景调整。'])]:
 disc(x+12,y-7,12,blue);txt(x+12,y-2,str(n),13,'N',white,'c')
 txt(x+38,y,title,19,'M',blue);blurb(x,y+38,lines,16.6,29)
ln([(1071,702),(1071,1086)],rule)
x=1110
for y,title,lines in [(733,'道具进出',['北侧新设双扇门，方便大件布景从打包区一侧进出。','西侧采用整面直墙，南窗救援口前留空。']),
 (884,'员工休息区    /    105.3 ㎡',['北侧两处入口均通向休息区，东墙设软包卡座。','8 人长桌和 4 人餐桌靠南窗，西侧设沙发和储物柜。']),
 (1020,'热餐台与茶水台',['4.05 m 热餐台配冰箱、电热台和两台微波炉。','两门之间设 2.68 m 茶水台，配水槽、咖啡机和直饮机。'])]:
 txt(x,y,title,22,'M');blurb(x,y+37,lines,16.8,28)
foot('按两处原卫生间隔墙可拆绘制。墙体、剩余厕位、给排水、防水、通风和用电容量均需现场复核。')
c.showPage()
from finishes import shots,bake,additions
import tempfile
def photo(n,x,y,w):
 c.drawImage(str(OUT/'室内视角'/('%02d.jpg'%n)),x,H-y-w*.625,w,w*.625)
def locate(n):
 # 投影回同一米制轴网，用原始墙段、开口与桌位生成小平面。
 x0=1194; y0=272; sca=24.8
 def at(x,y):return x0+sca*x,y0+sca*y
 def area(x,y,w,h,col):rec(*at(x,y),w*sca,h*sca,col)
 def path(ps,col=ink,t=1.4):ln([at(*v) for v in ps],col,t)
 def arrow(ps,col=warm):
  path(ps,white,6);path(ps,col,2.8)
  a,b=ps[-1];u,v=ps[-2];ang=math.atan2(b-v,a-u)
  for s in (1,-1):path([(a-.33*math.cos(ang+.52*s),b-.33*math.sin(ang+.52*s)),(a,b)],col,2.8)
 area(0,-.6,8,8.2,'#E7DBCA' if n==9 else pale)
 area(8,0,8,7.6,'#E7DBCA' if n==10 else pale)
 for a,y,b,Y,doors,k,z,t,g in D['walls']:
  if g not in ('老板办公室','财务室'):continue
  h=y==Y
  def seg(i,j):path([(i,y),(j,Y)] if h else [(a,i),(b,j)],ink,t*sca)
  last=a if h else y
  for center,w in doors:seg(last,center-w/2);last=center+w/2
  seg(last,b if h else Y)
 path([(0,7.6),(0,-.6),(8,-.6),(8,0),(16,0)],teal,3)
 for x in [0,8,16]:txt(*at(x,-1.12),{0:'西',8:'2 轴',16:'3 轴'}[x],14,'M',teal,'c')
 txt(*at(4,-1.12),'北窗',15,'M',teal,'c')
 area(1.94,1.45,1.02,2.65,'#997852');area(4.68,1.34,2.53,.88,'#BCAD96');area(4.68,3.42,2.53,.88,'#BCAD96')
 area(2.15,5.44,2.65,1.01,'#BCAD96')
 area(8.6,2.53,2.74,1.52,'#997852');area(8.27,6.91,1.95,.58,blue);area(15.33,1.62,.48,3.46,blue)
 area(11.95,2.53,2.74,1.52,'#997852');area(13.76,6.91,1.94,.58,blue)
 for x,y in [(1.37,2.78),(9.29,2.1),(10.65,2.1),(9.29,4.47),(10.65,4.47),(12.64,2.1),(14,2.1),(12.64,4.47),(14,4.47)]:disc(*at(x,y),6,ink)
 if n==9:
  arrow([(1.37,2.78),(4.46,2.78)]);txt(*at(3.84,2.38),'朝东',14,'M',warm,'c')
  txt(*at(6.45,8.3),'南侧偏东入门',14,'M',teal,'c')
 else:
  arrow([(10.94,8.7),(10.94,6.65),(9.63,6.65),(9.63,5.23)])
  txt(*at(10.64,5.89),'屏风',14,'M',warm,'c')
  txt(*at(5.9,4.98),'老板办公室',15,'M',teal,'c')
 txt(*at(0,8.97),'西北高区    /    上方近北',14,'R',mut)
for n,title,axis,headline,body,take in [
 (9,'老板办公室','1 至 2 轴，N 至 P 轴之间   /   60.8 ㎡','西北角，背西朝东',
 [['传统方位中，西北属乾，以乾象征主事者。','主座背靠西侧实墙，正前方留出会客空间，','呼应“背后有靠、前有明堂”的偏好。'],
 ['北窗在主座左侧，百叶可调节侧光。','南墙偏东开门，坐下能看见来人，','座椅也避开了门口直线。']],
 '西北角远离日常入口，适合谈话和专注办公。财务室就在东侧，核账、审批可以就近完成。'),
 (10,'财务室','2 至 3 轴，N 至 P 轴之间   /   60.8 ㎡','紧邻老板室，入口转折',
 [['财务空间传统上重“藏”。选在老板室东侧，','与东北侧的客流拉开距离。南侧门内','设屏风，入口视线先落在木格栅上。'],
 ['进门后先往西转，再向北进入办公区。','两组四人桌南北对坐，便于当面核账。','票据柜收在内侧，过道不直望工位。']],
 '员工可在屏风外的搁板交单，减少无关人员进入。办公桌南北对坐，避免把屏幕直接朝向房门。')]:
 page(n-4,title+'的选址与朝向',axis)
 photo(n,47,158,1082)
 txt(48,897,headline,30,'H')
 blurb(48,947,[take,'北侧比电梯厅所在主区高 1.2 m，来访、推车送样和交单都要考虑台阶。'],19.5,38)
 txt(48,1077,'材质与灯光    /    '+('木格栅、焦糖色皮革与山形浮雕，桌面线灯与背景洗墙灯分开布置。' if n==9 else '浅橡木台面、低反光织物和微水泥饰面，桌上方使用中性白线灯。'),17.6,'M',teal)
 ln([(1155,158),(1155,1080)],rule)
 locate(n)
 for y,heading,lines in [(625,'传统选址偏好',body[0]),(850,'视线与动线',body[1])]:
  txt(1190,y,heading,23,'M',warm);blurb(1190,y+45,lines,18.7,34)
 foot('来源    /    项目《三楼风水选址分析》与当前模型。风水为传统文化偏好，方位按竣工图近似表示。窗景为示意。')
 c.showPage()
page(7,'工业风材质与照明','无缝微水泥与哑光陶砖   /   材质样板')
with tempfile.TemporaryDirectory() as tmp:
 for j,(key,name,note) in enumerate([
  ('cement','无缝微水泥','暖灰墙面、梁柱及门廊'),('brick','砖红哑光陶砖','选款区、接待与休息区的背景墙'),
  ('steel','深灰哑光钢材','窗框、轨道与风管抱箍'),('walnut','深色木饰面','桌面、柜体与格栅'),
  ('planks','橡木地板','管理办公室与服装专厅'),('hide','焦糖色皮革','主座与会客沙发'),
  ('linen','亚麻织物','软包、沙发和靠垫'),('carpet','深灰织毯','财务室、会议室及运营区')]):
  f=Path(tmp)/(key+'.jpg');bake(key,D['surfaces'][key],D['palette'][key],f)
  x=48+j%4*401;y=156+j//4*370
  # 保持长条陶砖的真实长宽比。
  swatch=str(f)
  if key=='brick':
   with Image.open(f) as tex:
    inset=round((tex.height-tex.width*268/364)/2)
    swatch=embedded(tex.crop((0,inset,tex.width,tex.height-inset)))
  c.drawImage(swatch,x,H-y-268,364,268)
  txt(x,y+303,name,23,'H');txt(x,y+334,note,17,'R',mut)
for j,(title,body) in enumerate([('工作照明','线灯沿桌面与货架排列，集中照亮工作面。'),('展示照明','棚灯、轨道射灯与层板灯分别照亮人和衣物。'),('休息照明','暖光吊灯落在桌面，墙面保留较柔和的明暗过渡。')]):
 x=48+535*j;ln([(x,932),(x+484,932)],rule)
 txt(x,991,title,22,'M',teal);txt(x,1041,body,17,'R',mut)
foot('微水泥、陶砖与钢材采用自制纹理，木材、皮革与织物来自 Poly Haven（CC0）。照度、色温和灯位需在施工前深化。')
c.showPage()
details=[
 ('运营办公区','五组双面工位下方保留收纳，线灯与桌面平行。靠过道的柱身用陶土色标识。'),
 ('品牌前厅','以深色木格栅衬托浅色接待台，三盏金属吊灯标出访客停留的位置。'),
 ('服装专厅','砖红色哑光陶砖与橡木地板围合陈列区，挂架上方的灯带补亮衣物，圆台用于叠装。'),
 ('接待室','以亚麻沙发搭配木饰面和哑光陶砖墙，玻璃隔墙保留与专厅的视线联系。'),
 ('管理会议室','长线灯沿十二席会议桌布置，屏幕后方为竖向木格栅，北窗上沿加百叶。'),
 ('直播间 01','代表两侧共十五间直播间。柔光箱、相机和中控台沿拍摄方向展开，窗侧留出遮光帘位置。'),
 ('服装仓库','线灯顺着拣货走道排列，挂装架与箱装架之间留出拣选通路。'),
 ('拍摄间','从西端看向长 24 米的矩形空场。灯具沿顶布置，场内留空，东端可搭洗头或浴室场景。'),
 ('员工休息区','两组沙发面对面布置。北墙连排柜台配有水槽、电热台和两台微波炉，冰箱设在左端。'),
 ('经理室 A','位于财务室与楼梯之间。北窗前设办公桌，西侧设沙发和两张单椅，东墙设收纳柜。'),
 ('经理室 B','会议室西侧，桌面线灯和会客吊灯分别布置，西侧深色木格栅与北窗百叶相接。'),
 ('湿景位','预留冷热水、洗头盆排水与线性地漏。排水接驳及防水做法需现场核实。'),
 ('直播走道','拉丝风管沿通道布置，房号牌安装在无缝微水泥墙面上。橙色柱带区分办公段，方便辨认位置。'),
 ('员工茶水台','位于员工休息区的两个入口之间，台面从左至右设水槽、咖啡机和直饮机，取水与热餐分开。'),
 ('东北电梯厅','从电梯厅向南进入品牌前厅。电梯口用深色钢框、金属面板和吊灯标识。')]
details.extend((item[0],item[-1]) for item in additions)
assert len(details)+2==len(shots)==37
for n,(name,note) in enumerate(details,11):
 assert name==shots[n-9][0]
 page(n-3,name,'工业风室内效果图    /    机位 %02d'%n)
 photo(n,(W-1504)/2,144,1504)
 foot(note+'    ·    窗景示意')
 c.showPage()
def plate(tag,x,y,w,h,back='#F1F1EB'):
 im=Image.open(OUT/'三维视图'/(tag+'.png'))
 sf=min(w/im.width,h/im.height)
 iw,ih=sf*im.width,sf*im.height
 px=x+(w-iw)/2;py=y+(h-ih)/2
 c.drawImage(embedded(im,back),px,H-py-ih,iw,ih)
 return px,py,iw,ih
def link(to,x,y,w,h):
 c.linkRect('查看第 %d 页'%to,'page%d'%to,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def page_for(n):return n-4 if n<11 else n-3
page(43,'整层俯视与室内机位索引','正交俯视    /    上北下南    /    点击图名跳转')
rec(47,149,626,938,'#F1F1EB')
px,py,iw,ih=plate('floor',55,157,610,922)
# 原始相机坐标与俯视图一致。相近机位的编号避让后用细引线指回实际镜头位置。
def world(x,y):return px+iw*(x+.2)/56.4,py+ih*(y+.775)/88.25
avoid={9:(12,12),10:(12,21),13:(-16,11),14:(-6,15),15:(-14,11),20:(-8,18),21:(3,22),22:(-13,-25),24:(18,7),25:(8,-23),26:(-13,-8),27:(6,-22),28:(5,-24),29:(-18,-22),30:(22,-5),31:(3,18),32:(16,4),33:(-16,-20),34:(21,-16),35:(2,14),36:(14,2),39:(-1,12),40:(3,-9),41:(23,-16),42:(-16,-9),43:(17,11),44:(-2,-13)}
marks=[]
for n,(title,eye,aim,lens) in enumerate(shots,9):
 x,y=world(*eye[:2]);a,b=avoid.get(n,(0,0));u=x+a;v=y+b
 for r in range(0,88,4):
  found=False
  for i in range(16):
   X=u+r*math.cos(i*math.pi/8);Y=v+r*math.sin(i*math.pi/8)
   if 63<X<657 and 165<Y<1070 and all(math.hypot(X-P,Y-Q)>30 for P,Q in marks):
    found=True;break
  if found:break
 assert found
 marks.append((X,Y))
 if math.hypot(X-x,Y-y)>13:
  ln([(x,y),(X,Y)],white,3.6);ln([(x,y),(X,Y)],teal,1.35);disc(x,y,3,teal,white)
for n,(x,y) in enumerate(marks,9):
 disc(x,y,13,teal if n<=25 else warm,white)
 txt(x,y+4.4,'%02d'%n,12,'N',white,'c')
 link(page_for(n),x-14,y-14,28,28)
for j in range(2):
 x=718+j*472;co=(teal,warm)[j]
 txt(x,183,['空间全景与选址','反向视线与局部细节'][j],24,'H',co)
 txt(x+434,183,'页码',15,'M',mut,'r')
 ln([(x,202),(x+437,202)],co,1.4)
 for k in range((17,20)[j]):
  n=(9,26)[j]+k;y=234+k*42
  txt(x,y,'%02d'%n,16,'N',co)
  txt(x+48,y,shots[n-9][0],17.8,'M',ink)
  txt(x+434,y,'%02d'%page_for(n),16,'N',co,'r')
  ln([(x,y+13),(x+437,y+13)],rule,.46)
  link(page_for(n),x,y-22,437,36)
rec(718,987,437,87,pale,rad=5)
txt(734,1019,'剖视与三视图    /    第 44 至 52 页',18,'M',teal)
txt(734,1053,'整层剖视、办公室、茶水、直播与南侧配套',16,'R',mut)
link(44,718,987,437,87)
foot('编号沿用 Blender 相机序号。点图上的编号或右侧图名可打开对应效果图，其他页面右上角可返回本页。')
c.showPage()
page(44,'三道横剖与一道纵剖','三维剖视    /    同层高度与空间关系')
for j,(tag,name,label,desc) in enumerate([
 ('north','北侧高区','由南向北','楼梯以西由西向东依次为老板办公室、财务室和经理室 A。楼梯以东为经理室 B 与会议室。'),
 ('live','运营与直播','由南向北','两端为直播间 02 和 09，中间是双面工位与通道。注意工位上方的连续线灯。'),
 ('south','南侧配套','由南向北','由西向东可见 08 号直播间、员工休息与用餐区、拍摄间和东南梯厅。'),
 ('length','纵向通道','由西向东','左侧为北端高台，向右依次经过选款区、运营工位、仓储和南侧休息区。')]):
 y=162+j*235
 txt(48,y+14,'%02d'%(j+1),17,'N',warm);txt(98,y+14,name,23,'M',teal)
 txt(311,y+14,label,17,'R',mut);txt(510,y+14,desc,16.8,'R',ink)
 rec(48,y+33,W-96,164,'#F1F1EB')
 plate(tag,55,y+37,W-110,155)
foot('三维正交相机在室内剖切取景，横剖与纵剖分别适配版面。图中显示模型内的高差、家具与吊顶关系，不作施工放样依据。')
c.showPage()
rooms=[
 ('boss','老板办公室','8.0 × 7.6 m    /    60.8 ㎡','由南向北，面向北窗','由东向西，主座与山形背景','北侧凸窗计入画面，标注面积按轴线计算。主座朝东，靠窗布置会客区，南侧放置茶桌。'),
 ('finance','财务室','8.0 × 7.6 m    /    60.8 ㎡','由南向北，入口屏风','由西向东，票据柜与工位','入口屏风将交单位置与工位隔开。俯视图可对照南侧门洞、转折处与两排座椅之间的关系。'),
 ('live01','直播间 01','8.0 × 7.7 m    /    61.6 ㎡','由南向北，朝向布景','由东向西，镜头与地台','以西排 01 号为例。主镜头位于地台与中控台之间，柔光箱分居两侧，样衣架靠南。'),
 ('manager','经理室 A','8.0 × 7.6 m    /    60.8 ㎡','由南向北，办公桌与北窗','由东向西，收纳柜和会客区','A 室位于财务室与楼梯之间，西侧会客、北侧办公。南侧玻璃隔断与财务室、老板办公室在同一条直线上。'),
 ('managerb','经理室 B','5.75 × 7.6 m    /    43.7 ㎡','由南向北，办公桌与北窗','由东向西，收纳柜和会客区','B 室位于楼梯东侧、会议室西侧。南侧独立开门，办公、会客各自布光，走廊不穿过办公区。'),
 ('studio','拍摄间','24.0 × 7.8 m    /    187.2 ㎡','由南向北，双扇门与出入口','由西向东，东端湿景墙','拍摄间与休息区共用一面直墙，矩形场地内不放固定家具。东端湿景位的设备接口与地漏为预留示意。'),
 ('pantry','员工茶水台','员工休息区    /    台面长 2.68 m','由南向北，清洗与取水台面','由西向东，吊柜和设备进深','两处入口之间设茶水台，配独立水槽、咖啡机和直饮机。冷热台分开，门前通道留空。给排水及电源位置需现场复核。'),
 ('lounge','员工休息区','13.5 × 7.8 m    /    105.3 ㎡','由南向北，沙发、热餐台与餐桌','由西向东，临窗用餐区','北墙布置热餐台和茶水台，两处入口通向同一休息区。东侧设软包卡座，南窗前两桌共 12 席。')]
for n,(tag,name,size,front,side,remark) in enumerate(rooms,45):
 page(n,name+'的三视图与轴测图',size)
 for j,(kind,caption,orient) in enumerate([('top','俯视图','上北下南，移去顶板和吊灯'),('axon','轴测图','隐藏部分围护，显示空间关系'),('front','正视图',front),('side','侧视图',side)]):
  x=47+(j%2)*809;y=148+(j//2)*477;w=780
  rec(x,y,w,409,'#F1F1EB')
  a,b,wi,hi=plate(tag+'-'+kind,x+9,y+9,w-18,391)
  if kind=='top' and tag=='studio':
   left=a+wi*20.5/24;top=b+hi*3.1/7.8
   rec(left,top,wi*3.4/24,hi*4.2/7.8,teal,.12,teal,1.8)
   txt(left-12,top+hi*.26,'湿景位',16,'M',teal,'r')
  txt(x,y+444,caption,22,'M',teal)
  txt(x+w,y+444,orient,16.5,'R',mut,'r')
 foot(remark+'    各视图独立缩放。')
 c.showPage()
c.save()
