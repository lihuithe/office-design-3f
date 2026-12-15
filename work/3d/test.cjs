const assert=require('node:assert/strict')
const { chromium }=require(process.env.RT+'/node/node_modules/playwright')
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
 const p=await b.newPage({viewport:{width:1360,height:960}})
 p.on('pageerror',e=>console.log('ERROR',e.message));p.on('console',e=>{if(e.type()==='error')console.log(e.text().slice(0,240))})
 await p.goto(pathToFileURL(path.resolve(process.env.OUT,'三楼互动模型-37视角.html')).href)
 await p.waitForSelector('canvas',{timeout:12000})
 for(const i of [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]){
  await p.locator('#choices button').nth(i-1).click()
  if([1,3,6,8].includes(i))await p.screenshot({path:'web'+i+'.png'})
  if(i===3){
   assert.equal(await p.textContent('#guide text'),'主座朝东')
   await p.locator('.marker.reason').filter({hasText:'财务室'}).click()
   assert.equal(await p.textContent('#guide text'),'入门转折')
   await p.click('.photoLink')
   assert.equal(await p.locator('#photos button').count(),37)
   await p.keyboard.press('ArrowRight')
   assert.match(await p.innerText('#photoName'),/运营办公区/)
   await p.keyboard.press('Escape')
   for(const img of await p.locator('#photos img').all())assert.equal(await img.evaluate(el=>el.naturalWidth),240)
   await p.click('#overhead');await p.click('#overhead')
  }
  if(i>=9){
   assert.equal(await p.locator('#spot').innerText(),['南侧布局','拍摄间','湿景位与排水','经理室 A','经理室 B','员工茶水台','员工休息区','员工用餐区'][i-9])
   await p.screenshot({path:['south','shoot','wet','manager','managerb','pantry','lounge','dining'][i-9]+'.png'})
  }
  console.log(i,await p.locator('#spot').innerText(),await p.locator('.marker:visible').count())
 }
 await p.locator('#choices button').nth(8).click()
 for(let name of ['员工用餐区','员工休息区','拍摄间','湿景位']){
  await p.locator('.marker').filter({hasText:name}).first().click({timeout:4000})
  assert.ok((await p.locator('#spot').innerText()).includes(name))
  await p.locator('#choices button').nth(8).click()
 }
 for(let btn of ['home','labels','equip','cut','plus','minus','north','home','equip','labels'])await p.locator('#'+btn).click()
 await p.screenshot({path:'web10.png'})
 await p.setViewportSize({width:400,height:812});await p.screenshot({path:'web11.png'})
 }finally{await b.close()}
})()
