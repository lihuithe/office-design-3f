// 坐标沿用平面图的米制 XY，北侧为小 Y。人物中心每 10 cm 一个采样点。
const R=10, W=56*R, H=873, N=W*H
const cell=(x,y)=>Math.floor(x*R)+W*Math.floor(y*R)
const point=k=>[(k%W+.5)/R,(Math.floor(k/W)+.5)/R]
export const distance=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1])
export function level(x,y){
  if(y<=10)return 1.2
  if(y>=12.08 || !(x<1.6 || x>40 && x<42))return 0
  return (12.08-y)*1.2/2.08
}
export function navigation(D){
  const blocked=new Uint8Array(N), visited=new Int32Array(N), queue=new Int32Array(N)
  // 旋转矩形与人物圆形截面碰撞。对门洞按实际门框建障碍，过梁和门扇不参与。
  function barrier(x,y,w,d,a=0,r=.255){
    const c=Math.cos(a*Math.PI/180),s=Math.sin(a*Math.PI/180)
    const dx=(Math.abs(c*w)+Math.abs(s*d))/2+r,dy=(Math.abs(s*w)+Math.abs(c*d))/2+r
    for(let j=Math.max(0,Math.floor((y-dy)*R));j<Math.min(H,(y+dy)*R);j++)
      for(let i=Math.max(0,Math.floor((x-dx)*R));i<Math.min(W,(x+dx)*R);i++){
        let ox=(i+.5)/R-x,oy=(j+.5)/R-y
        let u=Math.max(0,Math.abs(c*ox+s*oy)-w/2),v=Math.max(0,Math.abs(c*oy-s*ox)-d/2)
        if(u*u+v*v<=r*r)blocked[j*W+i]=1
      }
  }
  for(const [g,l,k,x,y,z,w,d,h,a,co,idx,el] of D.S){
    if(['p','r','door','light','top','roof'].includes(l) || k==='leaf')continue
    if(l==='s'&&g==='原建 · 楼板')continue
    const base=y<10?1.2:0
    if(z+h/2<base+.13||z-h/2>base+1.86)continue
    if(l==='decor'&&(Math.max(w,d)<.12||['fern','leaf','green'].includes(co)))continue
    // 财务室的悬挑交单搁板与柜门之间净宽约 46 厘米。
    barrier(x,y,w,d,a,D.objects[idx]==='交单搁板'?.18:['f','decor'].includes(l)?.235:.255)
  }
  barrier(20.8,10,38.4,.02)
  barrier(49,10,14,.02)
  for(const x of [1.6,40,42])barrier(x,11,.03,2)
  for(const y of [0,87.3])barrier(28,y,56,.02)
  for(const x of [0,56])barrier(x,43.65,.02,87.3)
  // 有限网格的四邻接波前。先由公共通道标出唯一可行走连通区，滤掉封闭机井等孤岛。
  function flood(start,end){
    visited.fill(-1)
    queue[0]=start;visited[start]=start
    let head=0,tail=1
    while(head<tail){
      const k=queue[head++]
      if(k===end)break
      for(let j=0;j<4;j++){
        const n=k+(j===0?1:j===1?-1:j===2?W:-W)
        if(!blocked[n]&&visited[n]===-1){visited[n]=k;queue[tail++]=n}
      }
    }
  }
  flood(cell(9.5,28),-1)
  for(let k=0;k<N;k++)if(visited[k]<0)blocked[k]=1
  const valid=([x,y])=>x>0&&x<56&&y>0&&y<87.3&&!blocked[cell(x,y)]
  function nearest([x,y],radius=2,inside=()=>true){
    let best=radius*radius,p=null
    for(let j=Math.max(0,Math.floor((y-radius)*R));j<Math.min(H,(y+radius)*R);j++)
      for(let i=Math.max(0,Math.floor((x-radius)*R));i<Math.min(W,(x+radius)*R);i++){
        const k=j*W+i
        if(blocked[k])continue
        const a=point(k),r=(a[0]-x)**2+(a[1]-y)**2
        if(r<best&&inside(a)){best=r;p=a}
      }
    return p
  }
  // 逐格跨越线段，碰到格角时两边都要可通行，避免对角穿墙。
  function clear([x,y],[X,Y]){
    let k=cell(x,y),end=cell(X,Y)
    const dx=X-x,dy=Y-y,sx=Math.sign(dx),sy=Math.sign(dy)
    const tx=dx?1/Math.abs(dx):Infinity,ty=dy?1/Math.abs(dy):Infinity
    let u=dx?((dx>0?Math.floor(x*R)+1:Math.floor(x*R))-x*R)/dx:Infinity
    let v=dy?((dy>0?Math.floor(y*R)+1:Math.floor(y*R))-y*R)/dy:Infinity
    for(let i=0;i<W+H;i++){
      if(blocked[k])return false
      if(k===end)return true
      if(Math.abs(u-v)<1e-7&&(blocked[k+sx]||blocked[k+sy*W]))return false
      if(u<v){u+=tx;k+=sx}else{v+=ty;k+=sy*W}
    }
    return false
  }
  function route(a,b){
    if(!a||!b||!valid(a)||!valid(b))return []
    if(clear(a,b))return [b]
    const start=cell(...a),end=cell(...b)
    flood(end,start)
    if(visited[start]<0)return []
    const path=[]
    for(let k=start;k!==end;k=visited[k])path.push(point(k))
    path.push(b)
    // 去除可直达的中间格点，保留门洞、障碍拐角和楼梯处必要的转折。
    let from=a
    const out=[]
    for(let i=0;i<path.length;){
      let j=path.length-1
      while(j>i&&!clear(from,path[j]))j--
      from=path[j];out.push(from);i=j+1
    }
    return out
  }
  return {valid,nearest,clear,route}
}
export const within=([x,y],a)=>a&&x>=a[0]&&x<=a[2]&&y>=a[1]&&y<=a[3]
export function destinations(D,nav){
  const list=D.shots.map(([name,eye,aim],index)=>({name,eye:eye.slice(0,2),aim:aim.slice(0,2),index,tilt:index===13?-.29:-.105}))
  for(const r of D.rooms.filter(r=>r.t==='live'&&r.n!=='直播间 01')){
    let [x,y,X,Y]=r.a
    list.push({name:r.n,eye:[x?49.05:6.95,Y-.8],aim:[x+4,y+2.46],index:7,tilt:-.125})
  }
  // 从入口留出可点的地面，展示走廊纵深；取景与图册略有差异。
  Object.assign(list[3],{eye:[48.75,18.35],aim:[51.6,21.1],tilt:-.15})
  Object.assign(list[14],{eye:[9.95,29.15],aim:[12.5,18.7],tilt:-.122})
  Object.assign(list[4],{eye:[10.65,17.55],aim:[15.22,12.83]})
  Object.assign(list[8],{eye:[27.65,75.45],aim:[28.1,59.45]})
  const meal=D.angles.findIndex(([name])=>name.includes('餐桌与卡座'))
  const [,eye,aim]=D.angles[meal]
  list.push({name:'员工用餐区',eye:eye.slice(0,2),aim:aim.slice(0,2),tilt:-.1,index:D.shots.length+meal})
  const second=D.angles.findIndex(([name])=>name==='经理室 B')
  const [name,entry,look]=D.angles[second]
  list.push({name,eye:entry.slice(0,2),aim:look.slice(0,2),tilt:-.09,index:D.shots.length+second})
  for(const spot of list){
    const [x,y]=spot.eye
    spot.at=nav.nearest([x,y])
    if(!spot.at)throw Error(spot.name+' 没有可用落脚点')
    spot.yaw=Math.atan2(spot.aim[0]-spot.at[0],spot.at[1]-spot.aim[1])
  }
  return list
}
