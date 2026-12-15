"""装修深化层，沿用 plan.py 米制轴网，层高与管线均为设计示意。"""
import math,random
from math import sin,cos,radians,pi

# 纹理名称、每次平铺的实际宽度（米）、法线强度、粗糙度中值
surfaces={
 'cement':('microcement',2.6,.20,.50),'slab':('microcement',3.1,.19,.58),
 'hall':('honed_floor',2.3,.115,.39),'tile':('honed_floor',1.8,.11,.39),
 'store':('honed_floor',2.7,.12,.45),'brick':('matte_terracotta',1.24,.78,.53),
 'plaster':('microcement',2.3,.18,.50),'studio':('honed_floor',2.3,.11,.39),
 'planks':('oak_wood_planks',2.75,.34,.38),'walnut':('oak_veneer_01',1.5,.15,.34),
 'timber':('oak_veneer_01',1.95,.16,.39),'oak':('oak_veneer_01',1.95,.16,.37),
 'hide':('brown_leather',.68,.48,.39),'cocoa':('brown_leather',.55,.46,.43),
 'rug':('rough_linen',.53,.7,.86),'carpet':('rough_linen',.39,.55,.87),
 'linen':('rough_linen',.34,.42,.79),'felt':('rough_linen',.33,.6,.83),
 'steel':('powder_steel',1.5,.085,.325),'silver':('satin_metal',1.2,.085,.29)
}
palette=dict(mirror='EEEEEE',cement='AAA59C',slab='676661',hall='A8A59D',tile='D8D2C5',store='888B87',brick='995A40',
 plaster='DDD7CB',studio='C7BDB0',planks='99683F',walnut='764B31',timber='AE7244',oak='BF8D5C',
 hide='853F22',cocoa='925535',rug='A3947B',carpet='696D67',linen='D8CBB7',felt='4C5D56',
 steel='303436',silver='999D9B',black='171B1D',teal='244740',brass='B48A51',sage='81856B',
 mist='C6C4B8',ink='242929',sand='C3A782',fog='92958F',rust='B65129',led='FFF2CF',
 copper='A55A34',paper='EFE8DC',blueprint='325168',mint='6D9884',glow='FFCE87',clay='B56343')

def decorate(data):
 rng=random.Random(301)
 data['palette'].update(palette)
 data['surfaces']=surfaces
 S=data['S']; names=data['objects'];lights=data['lights']=[];texts=data['signs']=[]
 ids={}
 def put(g,n,l,x,y,z,w,d,h,c,k='b',a=0):
  if (g,n) not in ids:ids[g,n]=len(names);names.append(n)
  S.append([g,l,k,*[round(v,5) for v in (x,y,z,w,d,h,a)],c,ids[g,n],1.2 if y<10 else 0])
 def light(g,x,y,z,w,d,power,warm=True,target=None):
  lights.append([g,x,y,z,w,d,power,warm,target])
 def sign(g,word,x,y,z,size,ang=0,c='paper'):
  texts.append([g,word,x,y,z,size,ang,c])
 def line(g,x,y,z,L,vertical=False,power=90,warm=True):
  n='悬吊线灯';w,d=(.095,L) if vertical else (L,.095)
  for t in (-.36,.36):
   px=x+(0 if vertical else L*t);py=y+(L*t if vertical else 0)
   put(g,n,'light',px,py,(4.42+z)/2,.011,.011,4.42-z,'steel','o')
  put(g,n,'light',x,y,z,w,d,.11,'black')
  put(g,n,'light',x,y,z-.058,w-.019,d-.019,.012,'led')
  light(g,x,y,z-.075,w-.02,d-.02,power,warm)
 def shade(g,x,y,z,size,power=55):
  n='旋压钢罩吊灯'
  put(g,n,'light',x,y,(4.42+z)/2,.016,.016,4.42-z,'steel','o')
  put(g,n,'light',x,y,z+size*.46,.096,.096,.18,'brass','o')
  put(g,n,'light',x,y,z,size,size,size*.58,'black','bell')
  put(g,n,'light',x,y,z-size*.294,size*.98,size*.98,.015,'brass','o')
  put(g,n,'light',x,y,z-size*.31,size*.91,size*.91,.009,'glow','o')
  light(g,x,y,z-size*.33,size*.8,size*.8,power)
 def duct(g,x,y,z,L,v=False,r=.35):
  n='明装圆风管与抱箍'
  def tube(t,a,b,c):
   put(g,n,'top',x+(0 if v else t),y+(t if v else 0),z,b if v else a,a if v else b,b,c,'ty' if v else 'tx')
  tube(0,L,r,'silver')
  N=math.ceil(L/1.6)
  for j in range(N):
   t=L*((j+.5)/N-.5)
   tube(t,.039,r+.021,'steel')
   if j%2==0:
    for s in (-1,1):
     off=s*(r*.5+.021)
     put(g,n,'top',x+(off if v else t),y+(t if v else off),(4.44+z)/2,.012,.012,4.44-z,'steel','o')
    put(g,n,'top',x+(0 if v else t),y+(t if v else 0),z-r/2-.013,r+.105 if v else .047,.047 if v else r+.105,.03,'steel')
   else:
    for k in range(6):tube(t+.065+k*.028,.012,r+.004,'graphite')
 def rib(g,x,y,z,L,H,v=False,c='timber',pitch=.086):
  for j in range(int(L/pitch)):
   t=-L/2+(j+.5)*pitch
   put(g,'格栅护墙','wall',x+(0 if v else t),y+(t if v else 0),z,.042 if v else pitch*.56,pitch*.56 if v else .042,H,c)
 def book(g,x,y,z,a=0):
  for j in range(3):
   put(g,'书刊','decor',x,y,z+.017+j*.034,.32,.225,.033,['ink','paper','rust'][j],'b',a-j*5)
   put(g,'书刊','decor',x,y,z+.017+j*.034,.322,.223,.022,'paper','b',a-j*5)
 def cup(g,x,y,z):
  put(g,'陶杯','decor',x,y,z+.05,.085,.085,.1,'paper','o')
  put(g,'陶杯','decor',x,y,z+.1005,.075,.075,.002,'espresso','o')
  put(g,'陶杯','decor',x+.045,y,z+.052,.042,.021,.051,'paper','e')
 def vessel(g,x,y,z,s=1):
  put(g,'陶器与枝叶','decor',x,y,z+.108*s,.18*s,.18*s,.22*s,'plaster','e')
  put(g,'陶器与枝叶','decor',x,y,z+.22*s,.075*s,.075*s,.105*s,'plaster','o')
  for j in range(8):
   a=j*137.5;h=s*(.22+rng.random()*.26)
   put(g,'陶器与枝叶','decor',x,y,z+.227*s+h/2,.005,.005,h,'olive','o')
   put(g,'陶器与枝叶','decor',x,y,z+.227*s+h,.165*s,.09*s,.09*s,['sage','green','olive'][j%3],'leaf',a)
 def art(g,x,y,z,w,h):
  # 面向南侧的版画，黑色窄框、象牙白卡纸、组合色块。
  for a,b,c,d,e,col,k in [(0,0,0,1,1,'black','b'),(0,.025,0,.96,.97,'paper','b'),
   (0,.04,0,.8,.81,'sand','b'),(-.12,.052,.134,.43,.43*w/h,'rust','ty'),
   (.17,.064,-.11,.245,.59,'ink','b'),(-.15,.074,-.19,.49,.16,'felt','b')]:
   if abs(x-36.36)<.15 or abs(x-17.78)<.1:
    a=-a
    if col=='rust':col='felt'
    elif col=='felt':col='rust'
   put(g,'装饰画','wall',x+a*w,y+b,z+c*h,d*w,.045 if b==0 else .013,e*h,col,k)
 # 原家具按部位换材，保留所有房间边线、门洞、设备坐标。
 for r in S[:]:
  g,l,k,x,y,z,w,d,h,a,c,i,base=r;n=names[i]
  if n=='座椅' and k=='b' and .49<w<.62 and h>.29 and d<.12:
   r[2]='back'
   if c in ('olive','teal','graphite'):r[10]='felt'
  if g=='品牌前厅' and k=='o' and n=='地毯':r[5]-=.002
  if g in ('员工休息区','茶水区') and n=='座椅' and w>.42:r[10]='felt'
  if l=='c':r[10]='cement'
  if l=='p' and c in ('sand','oak','linen'):r[10]='planks'
  if l=='p' and g=='财务室':r[10]='carpet'
  if l=='w' and c=='linen':r[10]='plaster'
  if l=='w' and c=='plaster' and (g.startswith('直播间') and d>1 or g=='原建 · 外围护'):r[10]='cement'
  if l=='d' and c=='walnut':r[10]='steel'
  if n=='沙发' and c in ('linen','cocoa') and g!='接待室':r[10]='hide'
  if n=='座椅' and c=='espresso':r[10]='hide'
  if n in ('桌几','会议桌') and c=='linen' and l=='f':r[10]='oak'
  if n=='内侧吸音板':r[10]='felt'
  if n=='地毯' and l=='r':
   r[10]='rug'
   for offset,col in [(.07,'espresso'),(.09,'linen'),(.12,'espresso')]:
    for s in (-1,1):
     put(g,'地毯织边','decor',x+(w/2-offset)*s,y,z+h/2+.001,.012,d-offset*2,.002,col)
     put(g,'地毯织边','decor',x,y+(d/2-offset)*s,z+h/2+.001,w-offset*2,.012,.002,col)
  if g=='接待室' and n=='室内绿植':r[3]-=.38
  if n=='室内绿植' and k=='e' and c in ('leaf','green','fern'):
   r[2]='leaf';r[3]-=.21*w*cos(radians(a));r[4]-=.21*w*sin(radians(a));r[6]*=.82
   for j in (-1,1):
    put(g,'散尾叶','decor',r[3],r[4],z-.028,w*.72,d*.6,h*.8,c,'leaf',a+58*j)
  if n=='座椅' and k=='o' and w>.3:
   for j in range(6):
    t=radians(a+j*60)
    put(g,'脚轮','decor',x+w*.73*cos(t),y+w*.73*sin(t),base+.044,.081,.081,.084,'black','e')
  if n=='电脑与键盘' and c=='screen':
   ca,sa=cos(radians(a)),sin(radians(a))
   def local(u,v,f,W,D,H,col):
    put(g,'工作站细节','decor',x+u*ca-v*sa,y+v*ca+u*sa,z+f,W,D,H,col,'b',a)
   local(-.214,.007,0,.12,.002,.317,'blueprint')
   for j in range(5):local(-.211,.01,.092-j*.034,.08,.003,.005,'mint')
   for j in range(9):local(-.106+j*.041,.009,-.043,.026,.002,.03+.098*rng.random(),'mint' if j%3 else 'copper')
   local(.065,.009,.112,.36,.002,.009,'silver')
   local(-.031,.231,-.316,.408,.12,.01,'black')
   for j in range(5):local(-.031,.184+.022*j,-.309,.388,.014,.006,'steel')
   local(.28,.23,-.318,.072,.093,.023,'steel')
  if n=='沙发' and h==.24:
   for j in [-1,1]:
    for m in [-1,1]:
     u=(w/2-.13)*j;v=(d/2-.13)*m
     put(g,'沙发脚','decor',x+u*cos(radians(a))-v*sin(radians(a)),y+u*sin(radians(a))+v*cos(radians(a)),base+.058,.062,.062,.115,'steel','o')
  if n=='样衣挂架' and k=='shirt' and g!='服装仓库':
   put(g,'衣架肩托','decor',x,y,1.506,.032,.397,.034,'oak','b',a)
  if n=='服装货架' and c=='package' and d>.21 and w>.2:
   for s in [-1,1]:put(g,'箱唛','decor',x+s*(w/2+.002),y,z,.004,.16,.085,'paper')
 # 顶面 / 梁架 / 机电，屋面可单独关闭。
 g='全层 · 裸顶与明装管线'
 put(g,'顶板','roof',28,43.35,4.54,56,87.9,.16,'slab')
 for y in [0,7.6,10,17.8,25.5,33.2,40.9,48.53,56.4,64.1,71.8,79.5,87.3]:
  put(g,'横梁','top',28,y,4.29,56,.36,.34,'cement')
 for x in range(0,57,8):
  put(g,'纵梁','top',x,48.65,4.32,.29,77.3,.28,'cement')
 for x in [9.45,19.7,30.8,46.4]:
  duct(g,x,44.75,3.86,69.2,True,.426)
  for j,col in enumerate(['copper','steel']):
   put(g,'平行管线','top',x+.44+.14*j,44.75,3.91,.075,69.2,.075,col,'ty')
 for y in [18.8,36.9,49.5,77.3]:
  for j in range(3):put(g,'横向明管','top',28,y+.15*j,3.53,39.8,.074,.074,'steel' if j else 'copper','tx')
 for x in [10.4,45.46]:
  for j in range(13):line(g,x,19.4+4.8*j,3.21,2.5,True,92)
 for x,y in [(27.7,4.3),(50.3,4),(54.2,4),(45,14),(52,13),(4,51.7),(51,81.2),(52,85.1)]:
  line(g,x,y,3.91 if y<10 else 3.26,1.82,True,77,False)
 for x in [3,9,15,21,28,35,42,49]:line(g,x,8.64,3.89,3.8,False,96)
 # 管理区双层百叶和独立照明
 for x,X,g in [(0,8,'老板办公室'),(8,12,'财务室'),(12,16,'经理室 A'),(16,19.5,'经理室 B'),(19.5,24,'茶水区'),(34.25,40,'总经理室'),(40,48,'管理会议室')]:
  y=-.4 if not x else .17
  for j in range(13):
   put(g,'北窗百叶','wall',(x+X)/2,y,4.16-j*.061,X-x-.42,.082,.016,'timber' if x==0 else 'steel')
  for j in range(1,5):put(g,'北窗百叶','wall',x+(X-x)*j/5,y+.039,3.795,.013,.012,.77,'steel')
  duct(g,(x+X)/2,1.01,4.09,X-x-.25,False,.25)
  light(g,(x+X)/2,y+.3,3.06,(X-x)*.77,1.6,98,False,((x+X)/2,3,2.7))
  rear=6.85
  for dy in (1.44,rear):
   put(g,'天花轨道','top',(x+X)/2,dy,4.27,X-x-.76,.052,.073,'black')
   for j in range(int(X-x)-1):
    put(g,'筒灯','light',x+1+j,dy,4.12,.124,.124,.24,'steel','o')
    put(g,'筒灯','light',x+1+j,dy,3.994,.1,.1,.015,'led','o')
  for dx in [x+.85,X-.85]:light(g,dx,rear-.2,3.96,.25,.25,34,True,(dx,rear+.65,2.7))
 g='老板办公室'
 put(g,'金属日轮','wall',.319,2.31,3.565,.012,.4,.4,'brass','tx')
 for x,y in [(1.36,2.78),(35.36,2.46)]:
  gg=g if x<8 else '总经理室'
  for dy in (-.29,.29):
   put(gg,'座椅扶手','decor',x,y+dy,1.965,.4,.077,.057,'hide')
  put(gg,'头枕','decor',x-.27,y,2.36,.14,.48,.22,'hide')
 line(g,2.48,2.78,3.57,2.43,True,92)
 line(g,3.48,5.94,3.48,2.1,False,72)
 for j in range(3):shade(g,5.33+j*.55,2.84,3.63-.16*(j%2),.38,29)
 put(g,'洗墙灯槽','light',.33,3.66,4.23,.043,6.75,.047,'glow')
 light(g,.59,3.25,4.04,.1,4.3,100,True,(.18,3.25,2.6))
 for j in range(37):put(g,'大班桌竖纹','decor',2.899,1.61+.065*j,1.63,.029,.031,.584,'timber')
 put(g,'皮质桌垫','decor',2.363,2.79,1.986,.72,1.46,.01,'espresso')
 book(g,2.43,3.77,1.982,85);cup(g,2.58,3.3,1.996)
 book(g,5.56,2.82,1.603);vessel(g,6.36,3,1.525,1.15)
 for x in [2.6,3.43,4.25]:
  for y in (5.59,6.27):cup(g,x,y,1.93)
 vessel(g,.69,5.42,2.19,1.35)
 for j in range(16):put(g,'茶盘','decor',3.48,5.94+(j-7.5)*.021,1.969,1.096,.018,.015,'timber')
 put(g,'茶盘','decor',3.48,5.94,1.948,1.11,.356,.032,'espresso')
 put(g,'茶壶','decor',3.32,5.94,2.047,.199,.18,.162,'ink','e')
 put(g,'茶壶','decor',3.32,5.94,2.119,.119,.114,.023,'brass','o')
 put(g,'茶壶','decor',3.32,5.94,2.146,.043,.043,.04,'ink','o')
 for i in range(3):put(g,'茶盏','decor',3.54+i*.138,5.94,2.013,.099,.099,.063,'plaster','o')
 # 局部哑光陶砖、裱框版画与皮质坐具。
 put(g,'哑光陶砖饰面','wall',2.96,7.50,2.8,5.7,.05,3.15,'brick')
 for j in range(3):
  put(g,'茶座画框','wall',2.23+1.16*j,7.429,2.94,1.016,.071,1.52,'black')
  put(g,'茶座画框','wall',2.23+1.16*j,7.385,2.94,.958,.02,1.46,'paper')
  put(g,'茶座画框','wall',2.23+1.16*j,7.365,2.94,.77,.02,.77,['rust','felt','walnut'][j],'ty')
 g='财务室'
 line(g,9.95,3.3,3.7,2.79,False,86,False);line(g,9.78,5.54,3.89,2,False,43)
 for j in range(3):
  put(g,'票据索引框','wall',8.157,1.97+j*1.18,2.92,.049,.85,1.1,'steel')
  put(g,'票据索引框','wall',8.187,1.97+j*1.18,2.92,.014,.79,1.04,'paper')
  for k in range(4):put(g,'票据索引框','wall',8.201,1.77+j*1.18+.13*k,2.88,.018,.098,.21+.44*abs(sin(k+j)),['felt','cocoa','ink'][j])
 put(g,'无缝微水泥饰面','wall',8.103,3.23,2.8,.052,5.87,3.18,'cement')
 rib(g,10.99,6.025,2.39,1.72,2.35)
 put(g,'交单搁板','decor',10.95,6.34,2.21,1.54,.245,.06,'oak')
 for j in range(19):
  y=1.98+j*.141
  put(g,'票据夹','decor',11.55,y,2.736,.32,.132,.38,'felt' if j%4 else 'cocoa')
  put(g,'票据夹','decor',11.386,y,2.79,.01,.076,.121,'paper')
 for x in (8.85,10.27):
  for y in (2.78,3.83):cup(g,x,y,1.95)
 g='管理会议室'
 line(g,44,3.7,3.61,4.67,False,164,False)
 for j in range(5):
  for y in (3.18,4.22):cup(g,42.18+j*.93,y,1.96)
 rib(g,47.89,3.75,2.8,6.14,3.13,True,'walnut')
 put(g,'屏幕背板','wall',47.85,3.75,2.94,.049,3.16,1.73,'black')
 g='总经理室'
 line(g,36.4,2.38,3.6,2.12,True,77);shade(g,36.48,5.71,3.53,.57)
 rib(g,34.36,2.57,2.8,4.38,3.13,True,'walnut')
 book(g,36.39,5.76,1.62)
 # 接待与选款
 g='接待室'
 put(g,'哑光陶砖背景墙','wall',35.73,10.104,1.76,7.33,.07,3.49,'brick')
 for j in range(3):art(g,34.96+1.4*j,10.18,1.75,1.12,1.63)
 for x in (34.9,36.32,37.74):shade(g,x,14,2.66,.49,50)
 line(g,33.4,14.1,3.16,3.6,True,70)
 book(g,36,14,.405);vessel(g,36.7,14,.405)
 g='品牌前厅'
 for j in range(67):put(g,'接待台立面','decor',49.35+j*.066,20.581,.556,.037,.034,1.027,'walnut')
 put(g,'台面灯带','decor',51.55,20.55,1.06,4.41,.022,.017,'glow')
 for x in (50.07,51.52,52.97):shade(g,x,21.14,2.56,.54,40)
 vessel(g,49.36,21.07,1.16,1.37);book(g,53.54,21.07,1.16)
 line(g,51.83,23.8,3.33,4.75,False,122)
 sign(g,'GARMENT    /    03',51.83,24.214,2.54,.158,180,'glow')
 g='服装专厅'
 for i in range(8):
  x=4.59+3.56*i
  put(g,'陈列陶砖墙','wall',x,10.246,1.47,3.35,.12,2.96,'brick')
  put(g,'陈列楣板','wall',x,10.42,2.46,3.34,.32,.071,'walnut')
  put(g,'陈列暗槽','wall',x,10.55,2.416,3.18,.035,.02,'led')
  light(g,x,10.55,2.392,2.78,.055,36)
  sign(g,'0%d   /   COLLECTION'%(i+1),x,10.31,2.72,.145)
 for y in (12.35,16.42):
  put(g,'射灯轨道','top',17.15,y,3.36,28.69,.058,.066,'steel')
  for j in range(20):
   x=3.58+j*1.42
   put(g,'轨道灯','light',x,y,3.19,.153,.153,.297,'black','o')
   put(g,'轨道灯','light',x,y,3.034,.132,.132,.015,'led','o')
   if j%2==0:light(g,x,y,3,.28,.28,85,True,(x,y-1.26,.94))
   if j%3==0:put(g,'射灯吊杆','top',x,y,3.89,.018,.018,1.05,'black','o')
 # 运营区与仓储
 g='运营办公区'
 for j,x in enumerate([16.8,22.42,28,33.58,39.2]):
  for xx in (x-.54,x+.54):line(g,xx,29.35,2.84,6.2,True,165,False)
  for y in (26.18,27.36,28.69,30.01,31.33,32.52):
   for xx in (x-.59,x+.59):
    if rng.random()<.6:cup(g,xx,y,.75)
  for y in [26.21,28.69,30.01,32.49]:
   put(g,'线槽端盖','decor',x,y,.867,.19,.125,.26,'steel')
  for y in (22.38,34.02):shade(g,x,y,3.55,.56,119)
 for x in (13.28,42.72):
  for y in (26.7,31.37):shade(g,x,y,2.73,.53,64)
 for x in [16,24,32,40]:
  for y in [25.5,33.2,40.9,48.38,56.4,64.1,71.8]:
   g='运营办公区' if y<38 else '服装仓库'
   for side in (-1,1):
    put(g,'柱脚护角','wall',x+side*.209,y,.26,.043,.467,.516,'steel')
    put(g,'柱脚护角','wall',x,y+side*.225,.26,.451,.018,.516,'steel')
   put(g,'柱面分区色带','wall',x,y,1.61,.458,.458,.542,'rust' if y<38 else 'felt')
   sign(g,'%s  /  %02d'%('A' if y<38 else 'B',x//8),x,y-.234,1.61,.108,180)
 g='服装仓库'
 for x in [14.9,18.4,21.24,24.09,28,31.91,34.76,37.6,41.1]:
  for y in [40.7,45.86,51.15,56.1,60.9,65.7,70.6,74.51]:
   line(g,x,y,3.37,3.38,True,90,False)
 for j,x in enumerate((15.2,22.15,33.85,40.8)):
  put(g,'打包区吊牌','top',x,75.1,2.68,2,.046,.46,'felt')
  for off in [-.69,.69]:put(g,'打包区吊牌','top',x+off,75.1,3.56,.013,.013,1.74,'steel','o')
  sign(g,'PACK    /    0%d'%(j+1),x,75.13,2.67,.197)
 for r in data['rooms']:
  if r['t']!='live':continue
  g=r['n'];x,y,X,Y=r['a'];num=int(g[-2:])
  for dy in (1.48,4.11,6.36):
   line(g,x+4,y+dy,3.19,5.97,False,76,False)
  for dx in (1.74,6.27):light(g,x+dx,y+3.47,2.01,.76,.91,54,False,(x+4,y+1.58,1.23))
  for dx in (1.05,6.95):
   put(g,'背景灯槽','wall',x+dx,y+.492,1.46,.029,.035,2.5,'led')
  put(g,'顶封','top',x+4,(y+Y)/2,3.554,8,Y-y,.06,'slab')
  # 房号朝纵向通道，避开原有吸音板和门。
  side=-1 if x else 1;xx=x-.127 if x else X+.127
  put(g,'直播间标识','wall',xx,y+1.7,1.64,.057,1.16,1.44,'felt')
  sign(g,'%02d'%num,xx+.032*side,y+1.7,1.7,.71,90*side)
  sign(g,'LIVE   STUDIO',xx+.032*side,y+1.7,1.16,.115,90*side,'glow')
  for yy in (y+.42,Y-.42):
   for j in range(9):put(g,'可收遮光帘','wall',x+.26 if not x else X-.26,yy+(j-4)*.066,1.78,.141,.105,3.42,'felt','o')
  for j in range(6):
   put(g,'背景装饰线','wall',x+2.15+.082*j,y+.202,1.42,.032,.036,2.63,'walnut')
  for dx in (1.8,6.2,4):
   for height in (.44,.97,1.27):
    put(g,'支架锁扣','decor',x+dx,y+((3.68 if dx!=4 else 4.87)*(Y-y)/7.65),height,.094,.094,.074,'steel','o')
 # 两组同系列工作台。u 沿台面，v 从墙面指向使用者，北侧沿东墙安装。
 def counter(g,x,y,z,L,tea=False):
  def xy(u,v):return (x-v,y+u) if tea else (x+u,y+v)
  def part(n,u,v,t,w,d,h,c,k='b',layer='decor'):
   if tea:w,d=d,w;k={'tx':'ty','ty':'tx'}.get(k,k)
   put(g,n,layer,*xy(u,v),z+t,w,d,h,c,k)
  mid=L/2
  part('台下柜',mid,.31,.48,L-.015,.59,.8,'night',layer='f')
  part('内收踢脚',mid,.29,.05,L-.08,.52,.1,'steel')
  part('浅色石英台面',mid,.34,.905,L+.04,.68,.05,'paper',layer='f')
  part('哑光陶砖背板',mid,.014,1.63,L,.035,1.40,'brick',layer='wall')
  count=8 if tea else 6;step=L/count
  for j in range(count):
   u=(j+.5)*step
   part('柜门',u,.62,.478,step-.009,.03,.784,'teal')
   part('黄铜拉手',u,.648,.794,.155,.031,.019,'brass')
   if j<2 or j>=count-2:
    part('吊柜',u,.175,1.96,step-.009,.345,.71,'oak',layer='f')
    part('吊柜暗拉手',u,.352,1.64,step-.025,.012,.02,'espresso')
  part('木层板',mid,.157,1.63,L-4*step,.312,.05,'walnut')
  part('台面灯带',mid,.279,1.596,L-.044,.02,.015,'led',layer='light')
  light(g,*xy(mid,.32),z+1.565,.05 if tea else L-.08,L-.08 if tea else .05,28)
  for j in range(5):
   u=mid+(j-2)*.196
   part('陶罐',u,.178,1.753,.128,.128,.196,'paper' if j%2 else 'ink','o')
   part('陶罐盖',u,.178,1.864,.135,.135,.027,'oak','o')
  su=.84
  part('不锈钢水槽',su,.386,.933,.67,.444,.009,'silver')
  part('水槽内胆',su,.386,.939,.601,.382,.006,'graphite')
  part('下水口',su,.386,.943,.084,.084,.004,'silver','o')
  part('龙头',su,.126,1.103,.04,.04,.346,'silver','o')
  part('龙头',su,.229,1.266,.04,.24,.04,'silver','ty')
  part('龙头',su,.338,1.232,.041,.041,.075,'silver','o')
  vessel(g,*xy(.228,.25),z+.93,.82)
  if tea:
   for u in (2.2,4.29):
    n='咖啡机' if u<3 else '直饮机'
    part(n,u,.262,1.22,.56,.44,.58,'steel' if u<3 else 'mist',layer='f')
    part(n,u,.49,1.21,.48,.03,.502,'black')
    part(n,u,.564,1.399,.488,.156,.129,'silver')
    part(n,u,.646,1.4,.279,.014,.062,'ink')
    part(n,u,.56,.967,.48,.21,.031,'silver')
    for a in (-.109,.109):
     part(n,u+a,.566,1.294,.056,.056,.102,'silver','o')
     cup(g,*xy(u+a,.583),z+.983)
   for j in range(4):cup(g,*xy(3.14+.144*j,.31),z+.93)
   vessel(g,*xy(L-.26,.33),z+.93,1.18)
  else:
   part('双区电热台',1.94,.38,.946,.692,.464,.028,'black',layer='f')
   for u in (1.775,2.105):
    for t,w,c in [(.962,.246,'fog'),(.965,.231,'ink')]:part('电热台面',u,.372,t,w,w,.003,c,'o')
   for u in (L-1.18,L-.436):
    n='微波炉'
    part(n,u,.321,1.123,.642,.486,.386,'silver',layer='f')
    part(n,u,.572,1.123,.598,.023,.346,'black')
    part(n,u-.061,.586,1.123,.388,.012,.242,'graphite')
    part(n,u+.155,.606,1.123,.03,.042,.266,'silver')
    part(n,u+.235,.59,1.224,.082,.009,.032,'mint')
    for t in (1.061,1.142):part(n,u+.234,.602,t,.052,.032,.052,'silver','ty')
   part('双门冰箱',-.504,.343,.979,.83,.647,1.958,'graphite',layer='f')
   for u in (-.71,-.298):
    part('双门冰箱',u,.698,.985,.404,.064,1.925,'silver',layer='f')
   for u in (-.55,-.46):part('冰箱把手',u,.756,1.178,.025,.054,.639,'steel')
 for g,x,cx in [('经理室 A',12,14.12),('经理室 B',16,17.87)]:
  rib(g,x+.098,5.68,2.805,3.42,3.13,True,'walnut' if x==12 else 'oak')
  put(g,'洗墙灯槽','light',x+.16,5.68,4.256,.05,3.34,.045,'glow')
  light(g,x+.43,5.65,4.06,.096,3.21,62,True,(x+.15,5.65,2.57))
  line(g,cx,2.24,3.64,2.18,False,83)
  shade(g,x+1.79,5.77,3.55,.47,41)
  book(g,cx-.78,2.21,1.95,2);cup(g,cx+.73,2.14,1.95)
  vessel(g,x+.42,2.97,2.665,.98);book(g,x+.42,1.13,2.665,88)
  cup(g,x+1.79,5.52,1.62);book(g,x+1.79,6.04,1.62,88)
 g='茶水区'
 counter(g,23.86,1.36,1.2,5.36,True)
 line(g,22.67,4.15,3.82,4.57,True,108)
 shade(g,21.28,1.82,3.44,.55,54)
 rib(g,19.632,4.2,2.8,2.18,3.11,True,'timber')
 cup(g,21.28,1.64,1.96);vessel(g,21.28,1.98,1.96,.64)
 g='员工休息区'
 counter(g,11.65,79.62,0,4.05)
 # 原折角拆除后，墙面装饰移到两个门洞之间。卡座贴东侧直墙，门前保持通透。
 put(g,'哑光陶砖背景墙','wall',19.57,79.599,1.76,2.85,.055,3.5,'brick')
 for x in (18.99,20.15):art(g,x,79.663,1.72,.89,1.31)
 put(g,'软包卡座底架','f',23.55,81.26,.18,.634,2.34,.34,'walnut')
 put(g,'卡座木台面','f',23.535,81.26,.365,.68,2.38,.052,'oak')
 for y in (80.50,81.14,81.78):
  put(g,'卡座坐垫','f',23.492,y,.46,.608,.63,.137,'felt')
  put(g,'卡座靠垫','f',23.81,y,.735,.121,.63,.58,'felt')
 put(g,'卡座木饰面','wall',23.902,81.26,1.11,.05,2.39,2.21,'walnut')
 rib(g,23.858,81.26,1.626,2.36,1.146,True,'oak')
 put(g,'卡座灯槽','light',23.812,81.26,2.2,.052,2.34,.024,'glow')
 light(g,23.69,81.26,2.156,.084,2.28,26,True,(23.82,81.26,1.36))
 vessel(g,23.47,82.27,.392,.75)
 line(g,21.76,81.22,2.93,2.74,False,73)
 put(g,'隔墙顶面收口','top',24,83.4,3.99,.124,7.8,.94,'slab')
 for x,y in [(13.75,84.19),(18.27,84.61),(19.87,84.61),(22.62,84.61)]:shade(g,x,y,2.4,.52,55)
 line(g,13.56,80.83,3.06,4.18,False,115)
 line(g,16.48,83.73,3.18,5.38,True,86)
 book(g,13.74,84.19,.402)
 for x in (18.97,22.62):
  vessel(g,x,84.61,.765,.61)
  cup(g,x-.38,84.36,.765);cup(g,x+.38,84.88,.765)
 g='拍摄间'
 for x in [25.32,28.71,32.1,35.49,38.88,42.27,45.66]:
  for y in (81.57,85.04):line(g,x,y,3.36,2.96,True,132,False)
 for y in (80.5,82.42,84.34,86.26):
  put(g,'可调布光导轨','top',35.94,y,3.063,23.21,.075,.082,'black')
  for j in range(12):
   x=25+2*j
   put(g,'轨道吊杆','top',x,y,3.76,.016,.016,1.35,'black','o')
   put(g,'移位射灯','light',x,y,2.9,.157,.157,.237,'steel','o')
   put(g,'移位射灯','light',x,y,2.777,.133,.133,.014,'led','o')
 duct(g,35.98,80.58,3.899,23.68)
 for x in [24.6,31.39,39.43,47.34]:
  for j in range(11):put(g,'可收遮光帘','wall',x+(j-5)*.075,86.994,1.8,.104,.15,3.56,'felt','o')
 # 入口、仓储与南侧的顶面收边
 for y in [79.5,17.8]:
  put('全层 · 裸顶与明装管线','封板','top',26.25 if y==79.5 else 35.75,y,3.99,31.5 if y==79.5 else 7.5,.12,.94,'slab')

 for g,x,y,z in [('员工休息区',10.98,82.6,.966),('员工休息区',10.98,85.3,.966),('老板办公室',7.57,3.95,1.9),('接待室',32.52,14.37,.851)]:
  vessel(g,x,y,z,1.15)
 for g,x,y,z in [('员工休息区',10.98,83.65,.969),('老板办公室',7.56,1.58,1.9)]:
  book(g,x,y,z)
 put('老板办公室','窗下收边','p',4,-.3,1.178,7.97,.65,.044,'planks')
 # 后勤与交通空间。只补原设备的面层和五金，不移动核心筒。
 for r in S[:]:
  g,l,k,x,y,z,w,d,h,a,c,i,base=r;n=names[i]
  if g.startswith('原建') and n=='原楼梯体量' and l=='s' and h<=.06:
   put(g,'踏步防滑边','decor',x,y+d*.43,z+h/2+.002,w*.976,.02,.004,'steel')
  if g.startswith('原建') and l=='f' and k=='o' and w>.6:
   dx=1 if x<45 else -1
   put(g,'洁具五金','decor',x+.242*dx,y,base+.63,.146,.389,.42,'white')
   put(g,'洁具五金','decor',x+.242*dx,y,base+.847,.061,.117,.018,'silver','o')
   put(g,'洁具五金','decor',x-.056*dx,y,base+.444,.498,.398,.034,'plaster','o')
  if n=='洗手台' and l=='f':
   side=-1 if y<30 else 1
   put(g,'台盆与龙头','decor',x,y,.951,.444,.275,.006,'fog','o')
   put(g,'台盆与龙头','decor',x,y,.956,.054,.054,.006,'steel','o')
   put(g,'台盆与龙头','decor',x,y+side*.251,1.015,.039,.039,.31,'silver','o')
   put(g,'台盆与龙头','decor',x,y+side*.176,1.15,.039,.189,.039,'silver','ty')
   put(g,'洗手镜','wall',x,y+side*.292,1.68,.856,.03,.94,'mirror')
   put(g,'镜前线灯','light',x,y+side*.248,2.216,.89,.066,.055,'led')
   light(g,x,y+side*.18,2.15,.88,.067,14,False)
   for j in (-1,1):
    put(g,'盆下柜','decor',x+j*.25,y-side*.346,.476,.489,.027,.71,'walnut')
    put(g,'盆下柜','decor',x+j*.072,y-side*.369,.7,.029,.026,.148,'steel')
  if n=='电梯' and l=='w':
   for signum in (-1,1):
    put(g,'电梯黑钢门套','wall',52.826,y+signum*.926,1.265,.129,.116,2.53,'steel')
    put(g,'呼梯按钮','wall',52.78,y+1.19,1.186+.079*signum,.026,.067,.067,'brass','tx')
   put(g,'电梯黑钢门套','wall',52.826,y,2.515,.13,1.96,.075,'steel')
   put(g,'呼梯按钮','wall',52.838,y+1.19,1.186,.08,.159,.428,'black')
   sign(g,'03',52.817,y,2.657,.143,-90,'led')
   line(g,51.877,y,3.175,2.61,True,60)
