import json,math,collections
D=json.load(open('parts.json'))
S=[];walls=[];rooms=[];tags=[];obj=[];desks=[];studios=[]
def idd(n):
 obj.append(n);return len(obj)-1
def add(g,l,k,x,y,z,w,d,h,r,c,i,el=0):
 S.append([g,l,k,*[round(a,4) for a in [x,y,z,w,d,h,r]],c,i,el])
def b(g,l,x,y,z,w,d,h,c,i):
 add(g,l,'b',x,y,z+h/2,w,d,h,0,c,i)
ids=collections.defaultdict(list)
for s in D['S']:ids[s[11]].append(s)
def copy(ls,g=None,src=(0,0),dst=(0,0),a=0,fil=None):
 c=math.cos(math.radians(a));s=math.sin(math.radians(a))
 for index in ls:
  n=idd(D['objects'][index])
  for old,l,k,x,y,z,w,d,h,r,col,i in ids[index]:
   if fil and not fil(l,k,x,y,z,w,d,h,r,col,i):continue
   u=x-src[0];v=y-src[1]
   add(g or old,l,k,dst[0]+u*c-v*s,dst[1]+u*s+v*c,z,w,d,h,r+a,col,n)
def room(g,x,y,X,Y,col,t,title=None,sub='',pos=None):
 b(g,'p',(x+X)/2,(y+Y)/2,-.027,X-x-.012,Y-y-.012,.027,col,idd('地材'))
 area=round((X-x)*(Y-y),2)
 rooms.append(dict(n=g,a=[x,y,X,Y],area=area,c=col,t=t,z=0))
 if title!=False:tags.append([*(pos or ((x+X)*.5,(y+Y)*.5)),title or g,sub,t,0])
def cut(g,x,y,X,Y,door=None,kind='studio'):
 hor=y==Y;start,end=(x,X) if hor else (y,Y);dd=1.45 if kind=='studio' else 1.4
 t=.185 if kind=='studio' else .124;H=3.52
 walls.append([x,y,X,Y,[[door,dd]] if door else [],kind,0,t,g])
 def block(a,e,z,h,co,l='w',th=None,off=0):
  p=(a+e)/2
  if hor:b(g,l,p,y+off,z,e-a,th or t,h,co,i)
  else:b(g,l,x+off,p,z,th or t,e-a,h,co,i)
 def segment(a,e):
  if kind=='glass':
   block(a,e,0,.12,'walnut');block(a,e,.12,H-.4,'glass','g',.04);block(a,e,H-.28,.28,'plaster')
   m=max(1,round((e-a)/1.43))
   for j in range(m+1):
    f=a+(e-a)*j/m;block(f-.032,f+.032,0,H,'steel',th=.075)
  else:
   block(a,e,0,H,'plaster');block(a,e,H-.059,.059,'steel',th=t+.017)
   if not hor:block(a,e,0,.18,'timber',th=t+.02)
 if not door:i=idd('共用隔墙');segment(start,end);return
 v,q=door-dd*.5,door+dd*.5
 i=idd('走道侧隔墙');segment(start,v);segment(q,end)
 i=idd('门框');block(v,q,2.39,H-2.39,'plaster')
 for a in (v,q):block(a-.045,a+.045,0,2.4,'walnut','d',t+.043)
 block(v,q,2.31,.08,'walnut','d',t+.035);block(v+.04,q-.04,.015,2.29,'oak' if kind=='studio' else 'glass','door',.064)
 block(q-.23,q-.19,.92,.43,'brass','door',.146)
 if kind=='studio':
  block(v+.28,q-.28,1.29,.39,'ink','door',.074)
  block(door-.244,door+.244,2.54,.095,'rust','w',.063,.11 if x<28 else -.11)
def keep(g):return g.startswith('原建') or g in ['老板办公室','财务室','总经理室','管理会议室','员工休息室']
mapid={}
for g,l,k,x,y,z,w,d,h,r,c,i in D['S']:
 if not keep(g):continue
 if i==4:continue
 if i==151 and x==23.3 and abs(y-3.71)<.04:continue
 if i not in mapid:mapid[i]=idd(D['objects'][i])
 el=1.2 if g in ['老板办公室','财务室','总经理室','管理会议室','原建 · 北侧楼梯与卫生间'] or i==3 or ('外围护' in g and y<10) else 0
 add(g,l,k,x,y,z,w,d,h,r,c,mapid[i],el)
for w in D['walls']:
 if keep(w[-1]):walls.append(w)
for t in D['tags']:
 if t[4] in ['base','lift'] or t[2] in ['老板办公室','财务室','总经理室','管理会议室','员工休息室']:
  if t[2]=='管理会议室':t[2]='会议室'
  if t[2]=='员工休息室':t[2]='员工休息区'
  tags.append(t)
for u in D['rooms']:
 if keep(u['n']):rooms.append(u)
# Open support cabinets on the management deck; no enclosed archive or tea room
for g,l,k,x,y,z,w,d,h,r,c,i in D['S']:
 if (g=='档案室' and l=='f' and x<13) or (g=='茶水间' and l=='f' and x<17):
  if i not in mapid:mapid[i]=idd(D['objects'][i])
  add('管理区 · 开放柜台',l,k,x,y,z,w,d,h,r,c,mapid[i],1.2)
tags.append([15,3.92,'开放茶水区','','office',1.2])
for v in S:
 if v[11]==mapid.get(3) and v[6]>10:v[3]=16.82;v[6]=30.35
i=idd('错层栏杆末端')
for x in [27.16,28.7,30.24,31.9]:add('原建 · 楼板','rail','b',x,10,1.75,.062,.062,1.1,0,'steel',i,1.2)
# One reception room next to open garment gallery.
g='接待室';room(g,32,10,39.5,17.8,'oak','show',sub='58.5 ㎡')
cut(g,32,10,39.5,10,kind='solid');cut(g,32,10,32,17.8,kind='solid');cut(g,39.5,10,39.5,17.8,kind='glass')
cut(g,32,17.8,39.5,17.8,38.21,'glass')
copy(range(600,608),g,(48,26),(32,10.16))
g='品牌前厅';room(g,48,18.05,56,25.5,'tile','show',sub='常用入口',pos=(52,20))
copy(range(586,594),g,(0,1.18))
g='服装专厅';room(g,2.7,10.16,31.9,17.8,'sand','show',sub='开放陈列 · 选款',pos=(17.8,14.2))
for j in range(8):
 x=4.59+3.56*j;copy([1096+j%6],g,([12,20,29.2,36,42.55,52.04][j%6],46.57),(x,10.92))
for j,x in enumerate([4.32,8.35,12.39,16.5,20.44,24.5,28.56]):
 copy([570+j%4],g,([29.17,29.17,34.21,34.21][j%4],25.55 if j%2==0 else 29.28),(x,14.73))
 if j!=6:copy([578],g,(31.61,27.49),(x+1.95,14.72))
# Central continuous work floor with 5 consistently oriented benches
g='运营办公区';room(g,11.6,21.2,44.4,35.6,'carpet','work','运营办公区','50 工位 · 5 组',pos=(28,24.21))
for j,x in enumerate([16.8,22.42,28,33.58,39.2]):
 cx,cy=[(4,15.61),(12,15.61),(20,15.61),(4,23.52),(12,23.52)][j]
 copy(range(332+j*21,353+j*21),g,(cx,cy),(x,29.35),90)
 for m in [-2,-1,0,1,2]:
  for p in [-1,1]:desks.append([x+p*.37,29.35+1.32*m])
for j,x in enumerate([15.4,23.8,32.2,40.6]):
 copy([445],g,(5.5,10.59),(x,21.88))
 copy([437],g,(1.1,13.19),(x+2.96,22.06))
for x in [13.28,42.72]:
 for y in [26.7,31.37]:copy(range(448,453),g,(18.16,23.56),(x,y))
for x in [12.62,20.15,27.95,35.83,43.33]:copy([437],g,(1.1,13.19),(x,34.56))
# Two runs of studios. The exterior side stays free of racks and continuous backdrop walls.
runs=[[(17.8,25.5),(25.5,33.2),(33.2,40.9),(40.9,48.38),(56.4,64.1),(64.1,71.8),(71.8,79.5),(79.5,87.3)],
 [(25.5,33.2),(33.2,40.9),(40.9,48.38),(48.68,56.4),(56.4,64.1),(64.1,71.8),(71.8,79.5)]]
for side,run in enumerate(runs):
 prev=0
 x=48 if side else 0;inner=48 if side else 8
 for n,(y,Y) in enumerate(run):
  num=len(studios)+1;g='直播间 %02d'%num;studios.append(g);h=Y-y
  room(g,x,y,x+8,Y,'studio','live',g,'%g ㎡'%round(8*h,2))
  if y>prev+.01:cut(g,x,y,x+8,y)
  if Y!=87.3:cut(g,x,Y,x+8,Y)
  elif side:raise RuntimeError()
  prev=Y;door=y+h*.655
  cut(g,inner,y,inner,Y,door)
  origin=len(S)
  copy([728,729,730,731,732,733,734,735,737,738,739,740],g,(8,51.55),(x,y))
  for v in S[origin:]:
   v[4]=round(y+(v[4]-y)*h/7.65,4)
   if not side and v[3]<3 and obj[v[11]]=="室内绿植":v[3]+=0.65
   if v[10]=='mist':v[10]=['mist','linen','peach','ice'][num%4]
   if v[10]=='teal':v[10]=['teal','olive','clay','blue'][num%4]
  # Rack runs parallel to rear wall. Keep access along the exterior windows.
  px=x+(6.415 if side else 1.92)
  copy([736],g,(15.48,56.66),(px,Y-1.35),90)
  i=idd('内侧吸音板')
  for dy in [1.04,2.07,3.1,6.72]:b(g,'w',inner+(.16 if side else -.16),y+dy,.63,.079,.78,1.77,'sage',i)
  # compact light track, preserving the window edge
  i=idd('布景边框')
  for xx in [x+1.1,x+6.9]:b(g,'f',xx,y+.449,.15,.073,.103,2.54,'timber',i)
# Central open warehouse: 2 long picking aisles, one seam crossing, one dispatch edge
g='服装仓库';room(g,11.6,38.5,44.4,76.5,'store','store',sub='开放货架 · 含打包',pos=(28,58.06))
racks=[]
for j,x in enumerate([13.06,16.97,19.83,22.65,25.53,30.47,33.35,36.17,39.03,42.94]):
 for k,y in enumerate([43.55,53.04,60.34,68.02]):
  if j in [0,4,5,9] or k==0:
   copy([1075 if j%2==0 else 1081],g,(8.65 if j%2==0 else 17.81,76.76),(x,y))
   racks.append([x,y,'挂装'])
  else:
   old=[1071,1072,1073,1074,1077,1078,1079,1080][(j+k)%8]
   copy([old],g,({1071:2.22,1072:2.22,1073:4.99,1074:4.99,1077:11.47,1078:11.47,1079:14.26,1080:14.26}[old],76.76 if old%2 else 83.74),(x,y))
   racks.append([x,y,'箱装'])
for x in [15.2,22.15,33.85,40.8]:copy([1093],g,(35.09,75.57),(x,74.03))
tags.append([28,74.01,'验货与打包','与仓储连通','prep',0])
tags.append([28,40.12,'当班样衣','','prep',0])
for x in [11.82,44.18,26.65,29.35]:
 i=idd('地面引导线')
 for y,Y in [(39,46.56),(50.56,71.07)]:b(g,'r',x,(y+Y)/2,.003,.057,Y-y,.006,'white',i)
for x in [46.12,9.88]:
 i=idd('通道侧定位线')
 for y,Y in [(25.6,46.9),(53.6,75.38)]:b('连续通道','r',x,(y+Y)/2,-.043,.045,Y-y,.005,'timber',i)
# One open styling counter, curtain changing bays, no additional permanent partitions
g='化妆与更衣';room(g,8,79.5,32,87.3,'linen','prep','化妆与更衣','6 个妆位 · 4 组更衣帘',pos=(20,81.25))
copy(range(951,958),g,(.68,40.57),(14.2,85.43),-90)
for x in [19.14,21.53]:copy([570],g,(29.17,25.55),(x,84.44))
for m in range(4):
 x=23.09+m*2.12;i=idd('可拉合更衣帘')
 for j in range(14):
  b(g,'f',x+j*.146,83.79+(j%2)*.061,.054,.152,.068,2.23,'sage' if j%2 else 'mist',i)
 for j in range(15):b(g,'f',x+(j%2)*.046,83.86+j*.151,.054,.091,.153,2.22,'mist',i)
 b(g,'f',x+1.03,86.03,.045,2.07,.07,2.24,'sage',i)
 b(g,'f',x+1.03,85.59,0,1.04,.49,.436,'oak',i)
 if m==3:b(g,'f',x+2.07,84.935,.05,.075,2.25,2.22,'mist',i)
# West landing remains clear. Mobile sample handoff at the recess only.
for x in [2.92,5.85]:copy([563],'西侧周转',(28.62,22.32),(x,55.26))
tags.append([4,54.15,'样衣周转','','prep',0])
assert len(studios)==15 and len(desks)==50
data=dict(S=S,palette=D['palette'],rooms=rooms,objects=obj,tags=tags,walls=walls,desks=desks,studios=studios,racks=racks)
json.dump(data,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(S),len(rooms),len(walls),len(obj),len(desks),len(studios))
