import {within,distance} from './nav.mjs'

export function area(D,spots,at){
  const [x,y]=at
  const room=D.rooms.find(r=>within(at,r.a)||within(at,r.annex))
  let name=room?.n,index
  if(name==='拍摄间'&&x>D.wet.a[0]-1.4&&y>D.wet.a[1]-.75)name='湿景位'
  if(name==='员工休息区'&&x>18.1&&x<21.12&&y<=83.18)name='员工茶水台'
  if(name==='员工休息区'&&x>17&&y>82.5)name='员工用餐区'
  if(name==='服装仓库'&&y>=72&&Math.abs(x-28)>2.2){name='验货与打包';index=8}
  if(!name){
    if(y<10)name='管理区走廊'
    else if(y<12.08&&(x<1.6||x>40&&x<42))name='错层台阶'
    else if(y<18&&x>48)name='东北电梯厅'
    else if(y<18&&x>42)name='东北卫生间'
    else if(y>79.5&&x>=48)name='南侧电梯厅'
    else if(y>76.5&&x>=11.6&&x<44.4)name='南侧走廊'
    else if(y>48.38&&y<56.4&&x<8)name='样衣周转'
    else if(y>=18&&x<11.6||x>44.4&&y>25.5){name=(x<28?'西':'东')+'侧直播走道';index=14}
    else name=y<21.2?'前厅通道':'中央通道'
  }
  const exact=spots.find(s=>s.name===name)
  const near=exact||spots.reduce((a,b)=>distance(at,a.at)<distance(at,b.at)?a:b)
  return {name,index:index??near.index,spot:near,room}
}

export function floorMap(D){
  const base=document.createElement('canvas')
  const sx=16
  base.width=56*sx;base.height=87.3*sx
  const ctx=base.getContext('2d')
  ctx.scale(sx,sx)
  ctx.fillStyle='#f2f1e8';ctx.fillRect(0,0,56,87.3)
  for(const r of D.rooms){
    ctx.fillStyle=({office:'#cddcd3',live:'#ebdcca',work:'#d5e2d9',shoot:'#b9d7cc',store:'#dbe0df',prep:'#efd9c4'})[r.t]||'#e7dfcd'
    for(const a of [r.a,r.annex])if(a)ctx.fillRect(a[0],a[1],a[2]-a[0],a[3]-a[1])
  }
  const [wx,wy,wX,wY]=D.wet.a
  ctx.fillStyle='#c8dcde';ctx.fillRect(wx,wy,wX-wx,wY-wy)
  for(const [,l,,x,y,z,w,d,h,a] of D.S){
    if(!['w','d','c','g','f','s'].includes(l)||z-h/2>(y<10?3:1.85))continue
    ctx.fillStyle=l==='f'?'#6a766b24':l==='s'?'#b9bcb1':l==='g'?'#6b8f89':'#536961'
    ctx.save();ctx.translate(x,y);ctx.rotate(a*Math.PI/180)
    ctx.fillRect(-w/2,-d/2,Math.max(l==='f'?.06:.2,w),Math.max(.19,d))
    ctx.restore()
  }
  return function draw(canvas,state,route=[],mini=false){
    const c=canvas.getContext('2d'),wide=!mini&&canvas.width>canvas.height
    const w=wide?canvas.height:canvas.width
    const [x,y]=state.at
    const size=mini?24:56,scale=w/size
    const left=mini?Math.max(0,Math.min(56-size,x-size/2)):0
    const top=mini?Math.max(0,Math.min(87.3-size,y-size/2)):0
    c.save()
    if(wide){c.translate(0,canvas.height);c.rotate(-Math.PI/2)}
    c.scale(scale,scale);c.translate(-left,-top)
    c.drawImage(base,0,0,56,87.3)
    if(!mini){
      c.textBaseline='middle';c.textAlign='center';c.lineJoin='round'
      function tag(u,v,label,font=1.94){
        c.save();c.translate(u,v)
        if(wide)c.rotate(Math.PI/2)
        c.font='600 ' +font+'px "PingFang SC", sans-serif'
        c.lineWidth=.73;c.strokeStyle='#faf9f1ed';c.strokeText(label,0,0)
        c.fillStyle='#1c4138';c.fillText(label,0,0);c.restore()
      }
      for(const r of D.rooms)if(r.t==='live')tag((r.a[0]+r.a[2])/2,(r.a[1]+r.a[3])/2,r.n.slice(-2),2.2)
      ;[[4,3.7,'老板室'],[12,4,'财务室',1.72],[20,3.8,'经理A',1.65],[37,4,'经理B',1.55],[44,4,'会议室'],[51.5,15.9,'电梯'],
        [16.8,13.7,'服装专厅',2.2],[35.75,14,'接待室'],[52,21,'前厅'],[28,28,'运营办公区',2.3],
        [28,54,'服装仓库',2.4],[28,73,'验货与打包'],[13.7,83.4,'休息区',1.64],[19.55,80.95,'茶水台',1.36],[20.6,84.7,'用餐',1.56],
        [36,83.5,'拍摄间'],[45.7,84.7,'湿景',1.53],[45,14,'卫生间',1.4]].forEach(a=>tag(...a))
    }
    if(route.length){
      c.lineJoin='round';c.lineCap='round'
      c.beginPath();c.moveTo(x,y)
      for(const p of route)c.lineTo(...p)
      c.strokeStyle='#fffcf5';c.lineWidth=mini?.69:1.03;c.stroke()
      c.strokeStyle='#b4542c';c.lineWidth=mini?.33:.58;c.stroke()
      c.beginPath();c.arc(...route.at(-1),mini?.7:1,0,2*Math.PI);c.fillStyle='#b4542c';c.fill()
      c.strokeStyle='#fffcf5';c.lineWidth=.35;c.stroke()
    }
    c.translate(x,y);c.rotate(state.yaw)
    const u=mini?1.6:2
    c.beginPath();c.moveTo(0,0);c.arc(0,0,3*u,-2.18,-.96);c.closePath()
    c.fillStyle='#148a6352';c.fill()
    c.beginPath();c.moveTo(0,-1.3*u);c.lineTo(.82*u,u);c.lineTo(0,.62*u);c.lineTo(-.82*u,u);c.closePath()
    c.lineWidth=.61;c.strokeStyle='#fff';c.stroke();c.fillStyle='#085743';c.fill()
    c.restore()
  }
}
