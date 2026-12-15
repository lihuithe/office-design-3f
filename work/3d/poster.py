exec(open('sheets.py').read().split('\ndef plan():')[0].replace("str(OUT/'三楼平面与建模图册.pdf')","'poster.pdf'"))
W,H=1180,1150
c.setPageSize((W,H));rec(0,0,W,H,'#F4F4EF')
txt(43,51,'三楼服装直播基地',35,'H');txt(1138,49,'1 号厂房     /     全层鸟瞰',16,'M',teal,'r')
ln([(42,74),(1138,74)],ink,1.05)
wh=1038;ww=1970*wh/2310
c.drawImage('v1.png',(W-ww)/2,H-76-wh,ww,wh,mask='auto')
def project(x,y,z):
 a=math.atan2(19,65);b=math.atan2(math.hypot(19,65),112)
 u=math.cos(a)*(x-28)+math.sin(a)*(43.4-y)
 v=-math.sin(a)*math.cos(b)*(x-28)+math.cos(a)*math.cos(b)*(43.4-y)+math.sin(b)*(z-1.7)
 return W*.5+u*wh/104,76+.5*wh-v*wh/104
def call(side,y,t,detail,point,co=teal):
 x=43 if side=='l' else 1137
 x2,y2=project(*point);a=1 if side=='l' else -1
 e=x+168*a
 pts=[(x,y+10),(e,y+10),(e+(x2-e)*.45,y2),(x2,y2)]
 ln(pts,white,3.4);ln(pts,co,1.05)
 disc(x2,y2,5.25,white);disc(x2,y2,3.8,co)
 txt(x,y,t,21.5,'M',co,side);txt(x,y+33,detail,15.5,'R',mut,side)
call('l',111,'老板室与财务室','各 60.8 ㎡',(7.98,3.55,3.5))
call('l',184,'经理室 A','60.8 ㎡  /  北窗采光',(20,3.63,2.5))
call('l',267,'服装专厅','开放陈列与选款',(12.8,14.1,1),warm)
call('l',385,'运营办公区','5 组，共 50 个工位',(17.05,29.14,1.2))
call('l',511,'西侧直播间','01 至 08，共 8 间',(2.55,43.67,1.72),warm)
call('l',791,'茶水台与热餐台','咖啡、直饮与双微波炉',(19.57,79.98,1.21))
call('l',927,'员工休息区','约 105.3 ㎡，含 12 个餐位',(18.98,84.5,1))
call('r',179,'经理室 B 与会议室','43.7 ㎡  /  12 席会议',(40.03,3.56,3.63))
call('r',278,'接待室','服装专厅东侧',(35.6,14.6,1.2),warm)
call('r',389,'常用入口','东北电梯与前厅',(53.14,20.57,1.4))
call('r',515,'东侧直播间','09 至 15，共 7 间',(52.49,45.23,1.35),warm)
call('r',680,'中央服装仓库','挂装、箱装与拣选',(38.15,59.93,2.65),blue)
call('r',834,'验货与打包','4 张打包台',(39.88,74.02,1.08),blue)
call('r',1026,'湿景位','东端预留给排水',(46.5,84.5,.3),blue)
call('r',946,'拍摄间','约 187.2 ㎡，留空搭景',(35.8,84.1,.3))
ln([(42,1080),(1138,1080)],ink,1)
txt(43,1117,'两侧直播间共用隔墙，中央工位和仓储连成一个开间。',17.8,'M',teal)
txt(1138,1116,'概念模型    /    面积按轴线估算',14.5,'R',mut,'r')
c.save()
