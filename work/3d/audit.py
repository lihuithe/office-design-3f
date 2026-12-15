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
