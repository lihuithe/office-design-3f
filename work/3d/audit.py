import json,math
D=json.load(open('data.json'))
# Main model check for obstruction of columns and door lines
def bbox(r):
 g,l,k,x,y,z,w,d,h,a,co,idx,el=r
 c,s=abs(math.cos(math.radians(a))),abs(math.sin(math.radians(a)))
 dx,dy=(c*w+s*d)/2,(s*w+c*d)/2
 return x-dx,y-dy,x+dx,y+dy
def hit(a,b):
 return min(a[2],b[2])-max(a[0],b[0])>.026 and min(a[3],b[3])-max(a[1],b[1])>.026
for v in D['S']:
 if v[1]!='c':continue
 issues=set()
 for r in D['S']:
  if r[1]=='f' and hit(bbox(v),bbox(r)):issues.add((r[0],D['objects'][r[11]]))
 if issues:print('柱',v[3:5],issues)
for x,y,X,Y,doors,k,z,t,g in D['walls']:
 for a,w in doors:
  rect=(a-w/2+.06,y-.53,a+w/2-.06,y+.53) if y==Y else (x-.53,a-w/2+.06,x+.53,a+w/2-.06)
  issues=set()
  for r in D['S']:
   if r[1] in ('f','c') and hit(bbox(r),rect):issues.add((r[0],D['objects'][r[11]]))
  if issues:print('门口',g,rect,issues)
print('总工位',len(D['desks']),'直播间',len(D['studios']),'直播总面积',round(sum(r['area'] for r in D['rooms'] if r['t']=='live'),2))
issues=set()
for x,y,X,Y,doors,k,z,t,g in D['walls']:
 rect=min(x,X)-t/2,min(y,Y)-t/2,max(x,X)+t/2,max(y,Y)+t/2
 for r in D['S']:
  if r[1]=='f' and hit(bbox(r),rect) and not (D['objects'][r[11]]=='室内绿植' and r[2]=='e'):issues.add((g,r[0],D['objects'][r[11]],round(r[3],2),round(r[4],2)))
print('撞墙',len(issues),sorted(issues)[:25])

# 两处卫生间改用，楼梯和电梯边界保留。
rooms={r['n']:r for r in D['rooms']}
areas={'拍摄间':187.2,'员工休息区':105.3,'财务室':60.8,'经理室 A':60.8,'经理室 B':43.7}
for g,area in areas.items():
 r=rooms[g]
 assert r['area']==area==round(sum((X-x)*(Y-y) for x,y,X,Y in [r['a']]+([r['annex']] if 'annex' in r else [])),2)
assert rooms['员工休息区']['a']==[10.5,79.5,24,87.3] and rooms['拍摄间']['a']==[24,79.5,48,87.3]
assert all('annex' not in rooms[g] for g in ['员工休息区','拍摄间'])
assert [w[:5] for w in D['walls'] if w[0]==w[2]==24 and w[1]>=79.5]==[[24,79.5,24,87.3,[]]]
assert not any(r[0]=='拍摄间' and r[3]<24 for r in D['S'])
for g in ('老板办公室','财务室','经理室 A','经理室 B'):
 assert rooms[g]['a'][3]==7.6
 assert any(w[1]==w[3]==7.6 and w[4] and w[-1]==g for w in D['walls'])
assert any(w[:4]==[16,0,16,7.6] and not w[4] for w in D['walls'])
assert not any(w[0]==w[2] in (12,19.5) and w[1]<7.6 for w in D['walls'])
assert not any(n in rooms for n in ('总经理室','茶水区'))
assert [rooms[g]['a'] for g in ('财务室','经理室 A','经理室 B')]==[[8,0,16,7.6],[16,0,24,7.6],[34.25,0,40,7.6]]
for name in ('咖啡机','直饮机'):
 assert any(r[0]=='员工休息区' and D['objects'][r[11]]==name for r in D['S'])
assert [t[:2] for t in D['tags'] if t[2]=='卫生间']==[[45,13.91]]
assert not any('更衣' in g for g in rooms)
assert any(w[:4]==[48,79.5,48,87.3] and '梯厅' in w[-1] for w in D['walls'])
assert not any(r[0]=='拍摄间' and r[1]=='f' for r in D['S'])
assert len({r[11] for r in D['S'] if r[0]=='员工休息区' and D['objects'][r[11]]=='座椅'})==12
for a in [(8.2,79.8,10.35,87.0),(19.8,80.45,23.1,83.35),(24.2,79.8,47.6,86.8),(19.65,.25,23,7.32)]:
 assert not any(r[1] in (('w','door') if a[-1]<10 else ('f','w','door')) and hit(bbox(r),a) for r in D['S']),a
for x in (16.99,36.74):
 assert not any(r[1]=='f' and hit(bbox(r),(x-.6,85.8,x+.6,87.19)) for r in D['S'])
# 原建合并对象中同时含楼梯和原洁具，逐项核对保留的实体和坐标。
original=json.load(open('parts.json'))
def core_shapes(data):
 return sorted(tuple(r[1:10]) for r in data['S']
               if (data['objects'][r[11]]=='原楼梯体量' and r[1]=='s') or
               data['objects'][r[11]]=='电梯' or r[1]=='c')
assert core_shapes(original)==core_shapes(D)
assert not any(r[0].startswith('原建') and r[1]=='f' and
               (19.5<r[3]<24 and r[4]<7.6 or 42<r[3]<48 and r[4]>79.5) for r in D['S'])
assert sum(D['objects'][r[11]]=='微波炉' and r[1]=='f' for r in D['S'])==2
print('改造分区',areas)
