import * as T from 'three'
import {level} from './nav.mjs'

function shapes(D){
  const g={b:new T.BoxGeometry(),o:new T.CylinderGeometry(.5,.5,1,16),e:new T.SphereGeometry(.5,10,7)}
  g.tx=g.o.clone().rotateZ(Math.PI/2)
  g.ty=g.o.clone().rotateX(Math.PI/2)
  for(const k of ['leaf','back','bell']){
    const [vs,fs]=D.forms[k],geometry=g[k]=new T.BufferGeometry()
    geometry.setAttribute('position',new T.Float32BufferAttribute(vs.flatMap(([x,y,z])=>[x,z,y]),3))
    geometry.setIndex(fs.flatMap(([a,...r])=>r.slice(1).flatMap((c,i)=>[a,c,r[i]])))
    geometry.computeVertexNormals()
  }
  const profile=new T.Shape()
  const points=[[-.37,-.5],[.37,-.5],[.32,.136],[.47,.054],[.5,.316],[.16,.50],[.09,.444],[-.09,.444],[-.16,.50],[-.5,.316],[-.47,.054],[-.32,.136]]
  points.forEach(([x,y],i)=>i?profile.lineTo(x,y):profile.moveTo(x,y))
  profile.closePath()
  g.shirt=new T.ExtrudeGeometry(profile,{depth:1,bevelEnabled:false}).translate(0,0,-.5).rotateY(Math.PI*.5)
  return g
}

// 颜色在 sRGB 下与烘焙照度相乘。盒面按局部坐标取光照图，细小物件直接按朝向着色。
const vertexShader=`
attribute float tile;
uniform sampler2D tiles;
uniform vec2 dims;
varying vec3 p,n,col;
varying vec2 lm;
void main(){
 vec4 world=instanceMatrix*vec4(position,1.);
 p=world.xyz;
 mat3 m=mat3(instanceMatrix);
 n=normalize(m*(normal/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]))));
 col=instanceColor;
 lm=vec2(-1.);
 if(tile>=0.){
  vec3 absN=abs(normal);
  int face=absN.x>.5?(normal.x>0.?0:1):absN.z>.5?(normal.z>0.?2:3):(normal.y>0.?4:5);
  int index=int(tile)*6+face;
  vec4 rect=texelFetch(tiles,ivec2(index%1024,index/1024),0);
  vec2 uv=face<2?position.zy:face<4?position.xy:position.xz;
  if(rect.z>0.)lm=(rect.xy+.5+(uv+.5)*(rect.zw-1.))/dims;
 }
 gl_Position=projectionMatrix*viewMatrix*world;
}`
const fragmentShader=`
uniform sampler2D lightMap,albedo,bump;
uniform float repeatSize,rough,strength,glow,alpha,metal;
uniform vec4 fixtures[5];
varying vec3 p,n,col;
varying vec2 lm;
void main(){
 vec3 N=normalize(n);
 if(!gl_FrontFacing)N=-N;
 vec3 base=col;
 vec3 light=vec3(.91,.885,.84)*(.94+.17*N.y+.07*N.x-.06*N.z);
 if(lm.x>0.)light=texture2D(lightMap,lm).rgb*2.024;
 vec3 V=normalize(cameraPosition-p);
 vec3 detail=vec3(0.);
 if(repeatSize>0.){
  vec3 a=abs(N);
  vec2 uv=(a.y>a.x&&a.y>a.z?vec2(p.x,-p.z):a.x>a.z?vec2(-p.z,p.y):p.xy)/repeatSize;
  base=texture2D(albedo,uv).rgb;
  vec2 b=(texture2D(bump,uv).rg-.5)*strength;
  detail=a.y>.7?vec3(b.x,0.,-b.y):a.x>.7?vec3(0.,b.y,-b.x):vec3(b.x,b.y,0.);
  N=normalize(N+detail);
  light*=1.+dot(detail,vec3(.5,.7,-.35));
 }
 float dist=length(cameraPosition-p);
 vec3 c=base*light;
 float f=pow(1.-clamp(dot(N,V),0.,1.),4.);
 float spec=0.;
 if(rough<.72&&dist<19.){
  for(int i=0;i<5;i++){
   vec3 ray=fixtures[i].xyz-p;
   float d=dot(ray,ray);
   vec3 L=normalize(ray);
   float shine=clamp(dot(N,normalize(V+L)),0.,1.);
   spec+=pow(shine,7.+55.*(1.-rough))*max(.0,dot(N,L))*fixtures[i].w/(d+2.);
  }
 }
 c+=vec3(1.,.87,.71)*spec*(.19+metal*.45)*(1.-rough)*light;
 c+=vec3(.135,.155,.17)*f*(1.-rough)*light;
 c+=metal*(.035+.058*sin(N.y*7.+N.x)+.075*f);
 if(glow>0.)c=base*glow;
 if(alpha<1.)c=mix(vec3(.51,.66,.7),vec3(.86,.92,.97),f);
 // 保持浅色材质高光细节
 c=min(c,vec3(.76))+max(c-.76,0.)/(1.+max(c-.76,0.)*3.1);
 c=mix(c,vec3(.81,.815,.79),smoothstep(8.,60.,dist)*.39);
 gl_FragColor=vec4(c,alpha);
}`

function lettering(scene,D){
  const cache=new Map()
  for(const [,label,x,y,z,h,a,co] of D.signs){
    const key=label+co
    if(!cache.has(key)){
      const c=document.createElement('canvas'),ctx=c.getContext('2d')
      const font='600 94px Arial, sans-serif'
      ctx.font=font
      c.width=Math.ceil(ctx.measureText(label).width)+16;c.height=128
      ctx.font=font;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#'+D.palette[co]
      ctx.fillText(label,c.width/2,67)
      const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
      cache.set(key,new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false}))
    }
    const m=cache.get(key),mesh=new T.Mesh(new T.PlaneGeometry(h*m.map.image.width/128*1.4,h*1.4),m)
    mesh.rotation.y=a*Math.PI/180
    mesh.position.set(x,z,y)
    scene.add(mesh)
  }
  // 与 Blender 一致的五层山形浮雕。
  ;['brass','timber','walnut','felt','ink'].forEach((color,j)=>{
    const vertices=[],tri=[]
    for(let i=0;i<=120;i++){
      const u=i/120,y=2.75+2.21*(u-.5),x=.323+j*.009
      const h=3.3-.183*j+.17*Math.cos(6*u+2*j)+.094*Math.sin(10*u+3*j)+.034*Math.sin(38*u+j)+.019*Math.cos(81*u-3*j)
      vertices.push(x,2.41,y,x,h,y)
      const k=2*i
      if(i)tri.push(k-2,k-1,k,k,k-1,k+1)
    }
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));g.setIndex(tri)
    scene.add(new T.Mesh(g,new T.MeshBasicMaterial({color:'#'+D.palette[color],side:T.DoubleSide})))
  })
}

export async function createScene(canvas,D,A){
  const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'})
  const camera=new T.PerspectiveCamera(68,1,.042,105)
  const scene=new T.Scene(),loader=new T.TextureLoader()
  const load=(img,type='jpeg')=>loader.loadAsync('data:image/'+type+';base64,'+img)
  const textures=async group=>Object.fromEntries(await Promise.all(Object.entries(group).map(async ([id,img])=>{
    const tex=await load(img)
    tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=4
    return [id,tex]
  })))
  const [maps,normals,lightMap,sky]=await Promise.all([textures(A.maps),textures(A.normals),load(A.light,'webp'),load(A.sky)])
  lightMap.flipY=false;lightMap.generateMipmaps=false;lightMap.minFilter=T.LinearFilter
  sky.colorSpace=T.SRGBColorSpace
  scene.add(new T.Mesh(new T.SphereGeometry(96,48,24),new T.MeshBasicMaterial({map:sky,side:T.BackSide,depthWrite:false})))
  const skyDome=scene.children[0]
  const uv=new Uint16Array(Uint8Array.from(atob(A.uv),c=>c.charCodeAt(0)).buffer)
  const height=Math.ceil(uv.length/4096),data=new Float32Array(4096*height);data.set(uv)
  const tiles=new T.DataTexture(data,1024,height,T.RGBAFormat,T.FloatType);tiles.needsUpdate=true
  const shapesById=shapes(D),groups=new Map(),meshes=[]
  const fixtures=Array.from({length:5},()=>new T.Vector4())
  const shared={lightMap,tiles,dims:new T.Vector2(lightMap.image.width,lightMap.image.height),fixtures}
  const colors=Object.fromEntries(Object.entries(D.palette).map(([id,c])=>[id,new T.Color('#'+c).convertLinearToSRGB()]))
  const dummy=new T.Object3D()
  D.S.forEach((row,i)=>{
    const [,l,k,x,y,z,w,d,h,a,c]=row
    if(l==='door')return
    const type=maps[c]||['glass','led','glow','light','screen','mirror','brass','copper','black'].includes(c)?c:'plain'
    // 大量重复的小构件按空间分批，交给 Three.js 视锥裁剪。
    const zone=['shirt','o','leaf','ty','tx','e','back'].includes(k)||type==='plain'?Math.floor(y/16):0
    const key=k+'/'+type+'/'+zone
    if(!groups.has(key))groups.set(key,[])
    groups.get(key).push(i)
  })
  for(const [key,rows] of groups){
    const [k,c]=key.split('/'),glass=c==='glass'
    const [tex,size,strength,rough]=D.surfaces[c]||[null,0,0,c==='mirror'?.1:.55]
    const uniforms={...shared,albedo:maps[c]||null,bump:normals[tex]||null,repeatSize:size,rough,strength,
      glow:({led:1.75,light:1.35,screen:1.38,glow:1.42})[c]||0,
      alpha:glass?.125:1,metal:['brass','silver','copper','steel','mirror'].includes(c)?1:0}
    const material=new T.ShaderMaterial({
      uniforms:Object.fromEntries(Object.entries(uniforms).map(([k,value])=>[k,{value}])),
      vertexShader,fragmentShader,transparent:glass,depthWrite:!glass,
      side:['leaf','back','bell'].includes(k)?T.DoubleSide:T.FrontSide
    })
    const geom=shapesById[k].clone()
    geom.setAttribute('tile',new T.InstancedBufferAttribute(Float32Array.from(rows,i=>k==='b'?i:-1),1))
    const mesh=new T.InstancedMesh(geom,material,rows.length)
    rows.forEach((i,j)=>{
      const [,,k,x,y,z,w,d,h,a,co]=D.S[i]
      dummy.position.set(x,z,y);dummy.scale.set(w,h,d);dummy.rotation.y=-a*Math.PI/180
      dummy.updateMatrix();mesh.setMatrixAt(j,dummy.matrix);mesh.setColorAt(j,colors[co])
    })
    mesh.userData=rows;mesh.name=key
    mesh.computeBoundingSphere()
    scene.add(mesh);meshes.push(mesh)
  }
  lettering(scene,D)
  const goal=new T.Group()
  function ring(r,R,color,h){
    const mesh=new T.Mesh(new T.RingGeometry(r,R,56),new T.MeshBasicMaterial({color,side:T.DoubleSide,transparent:true,opacity:.94}))
    mesh.rotation.x=-Math.PI/2;mesh.position.y=h;goal.add(mesh)
  }
  ring(.138,.241,0x155949,0);ring(.155,.22,0xfffdf3,.004);ring(0,.065,0xfffdf3,.004)
  scene.add(goal)
  const ray=new T.Raycaster()
  function pick(x,y){
    ray.setFromCamera(new T.Vector2(x,y),camera)
    const hit=ray.intersectObjects(meshes,false)[0]
    if(!hit)return null
    const row=D.S[hit.object.userData[hit.instanceId]], p=hit.point
    const floor=['p','r'].includes(row[1])||row[1]==='s'&&row[0]==='原建 · 楼板'||p.y-level(p.x,p.z)<.13
    return {at:[p.x,p.z],floor,row,height:p.y}
  }
  // 行走期间如果连续丢帧，暂时减少光栅化像素；停稳时恢复全分辨率。
  let nativeRatio=1,runRatio=1,started=0,slow=0
  function resize(){
    const w=canvas.clientWidth,h=canvas.clientHeight
    nativeRatio=Math.min(window.devicePixelRatio,2,Math.sqrt(2390000/(w*h)))
    runRatio=nativeRatio;started=0;slow=0
    renderer.setPixelRatio(nativeRatio)
    renderer.setSize(w,h,false)
    camera.aspect=w/h
    camera.fov=T.MathUtils.clamp(2*Math.atan(1.02/camera.aspect)*180/Math.PI,54,89)
    camera.updateProjectionMatrix()
  }
  const lights=D.lights.map(([,x,y,z,w,d,power])=>({x,y,z,power:Math.min(3,power/60),dist:0}))
  let lastX=-1,lastY=-1
  function render({at:[x,y],yaw,tilt,bob},target,moving){
    const now=performance.now()
    if(moving&&started){
      slow=now-started>42?slow+1:0
      if(slow>=4){
        const pixels=canvas.clientWidth*canvas.clientHeight
        runRatio=Math.min(runRatio,Math.max(.8,Math.sqrt(690000/pixels)))
        slow=0
      }
    }
    started=moving?now:0
    const ratio=moving?runRatio:nativeRatio
    if(Math.abs(ratio-renderer.getPixelRatio())>.08)renderer.setPixelRatio(ratio)
    camera.position.set(x,level(x,y)+1.59+bob,y)
    camera.rotation.set(tilt,-yaw,0,'YXZ')
    skyDome.position.copy(camera.position)
    if(Math.abs(x-lastX)+Math.abs(y-lastY)>.45){
      lastX=x;lastY=y
      for(let l of lights)l.dist=(l.x-x)**2+(l.y-y)**2
      lights.sort((a,b)=>a.dist-b.dist)
      for(let i=0;i<fixtures.length;i++){
        const l=lights[i];fixtures[i].set(l.x,l.z,l.y,l.power)
      }
    }
    goal.visible=!!target
    if(target){
      const [a,b]=target
      goal.position.set(a,level(a,b)+.055,b)
      if(b>=10&&b<12.08&&(a<1.6||a>40&&a<42))goal.position.y+=.145
      goal.scale.setScalar(Math.min(3,Math.max(.65,Math.hypot(a-x,b-y)/5)))
    }
    renderer.render(scene,camera)
  }
  return {resize,render,pick}
}
