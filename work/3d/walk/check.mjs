// node walk/check.mjs。调用真实页面数据，覆盖全部预设参观点间双向路径。
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {navigation,destinations,distance,level} from './nav.mjs'
const html=readFileSync(process.argv[2]||new URL('../../../三楼建模/三楼第一人称漫游.html',import.meta.url),'utf8')
const D=JSON.parse(html.split('<script id="data" type="application/json">')[1].split('</script>')[0])
assert.equal(D.surfaces.cement[0],'microcement')
assert.equal(D.surfaces.brick[0],'matte_terracotta')
assert.equal(D.surfaces.steel[0],'powder_steel')
assert.equal(D.surfaces.silver[0],'satin_metal')
assert(!D.objects.some(n=>/旧砖|旧厂砖|清水混凝土/.test(n)))
const nav=navigation(D),spots=destinations(D,nav)
assert.equal(spots.filter(s=>s.index===7).length,15)
assert(!nav.valid([8,4]),'办公室隔墙必须阻挡行走')
assert(!nav.valid([20,10]),'错层栏杆必须阻挡行走')
assert(!nav.valid([10,3.2]),'财务室桌子必须阻挡行走')
assert(!nav.valid([40,11]),'不可从侧面走上台阶')
assert(!nav.valid([0,33]),'不可走出建筑外墙')
for(const x of [.85,41.15]){
  assert(nav.clear([x,12.2],[x,9.8]))
  assert.equal(level(x,9.8)-level(x,12.2),1.2)
}
assert.equal(D.tags.filter(t=>t[2]==='卫生间').length,1)
assert(!D.tags.some(t=>/更衣|妆位/.test(t[2])))
assert(nav.clear([18.9,81.2],[22.8,81.2]),'原折角横向畅通')
assert(nav.clear([21.6,79.1],[21.6,83.37]),'第二处入口直接进入休息区')
assert(nav.clear([24.65,81],[47.3,81]),'拍摄间矩形主场畅通')
for(let y=80;y<87;y+=.2)assert(!nav.valid([24,y]),'共用直墙应阻挡行走')
assert(!nav.clear([14.5,4.06],[17.88,4.06]),'财务室与经理室 A 之间设置实墙')
for(const xy of [[10.94,7.6],[22.46,7.6],[38.86,7.6],[21.86,79.5]])assert(nav.valid(xy))
for(const x of [12.5,16.5])assert(!nav.valid([x,7.6]),'走廊玻璃隔断保持齐平')
assert(nav.clear([41.1,84.6],[47.2,84.6]),'原东南卫生间隔墙已拆除')
for(const p of [[21.8,3.68],[21,5.9],[9.2,84],[17.34,79.5],[20.26,7.1]])assert(nav.valid(p),p.join(','))
for(const [name,index] of [['经理室 A',11],['经理室 B',12],['员工茶水台',15],['员工休息区',10],['员工用餐区',31]])assert.equal(spots[index].name,name)
assert(nav.clear([11.57,5.35],[14.5,5.35]))
assert(nav.clear([18.3,3.85],[21.3,3.85]))
assert(!nav.valid([19.55,80]))
assert(!D.tags.some(t=>/总经理室|茶水区/.test(t[2])))
let total=0,maxdz=0
for(let a of spots)for(let b of spots){
 if(a===b)continue
 const path=nav.route(a.at,b.at)
 assert.deepEqual(path.at(-1),b.at)
 let p=a.at
 for(let q of path){
   assert(nav.clear(p,q))
   let count=Math.ceil(distance(p,q)*25),h=level(...p)
   for(let j=1;j<=count;j++){
    let sample=p.map((v,i)=>v+(q[i]-v)*j/count)
    assert(nav.valid(sample),a.name+'->'+b.name+' '+sample)
    const z=level(...sample)
    maxdz=Math.max(maxdz,Math.abs(z-h));h=z
   }
   p=q
 }
 total++
}
assert(maxdz<.025,'不可出现高差突跳')
console.log(spots.length+' 个参观点，'+total+' 条路线通过碰撞及高差检查。')
