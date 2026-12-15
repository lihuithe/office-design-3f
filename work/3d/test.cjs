const { chromium }=require(process.env.RT+'/node/node_modules/playwright')
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
 const p=await b.newPage({viewport:{width:1360,height:960}})
 p.on('pageerror',e=>console.log('ERROR',e.message));p.on('console',e=>{if(e.type()==='error')console.log(e.text().slice(0,240))})
 await p.goto(pathToFileURL(path.resolve(process.env.OUT,'三楼互动模型.html')).href)
 await p.waitForSelector('canvas',{timeout:12000})
 for(const i of [1,2,3,4,5,6,7,8,9]){
  await p.locator('#choices button').nth(i-1).click()
  if([1,3,6,8].includes(i))await p.screenshot({path:'web'+i+'.png'})
  console.log(i,await p.locator('#spot').innerText(),await p.locator('.marker:visible').count())
 }
 for(let btn of ['home','labels','equip','cut','plus','minus','north','home','equip','labels'])await p.locator('#'+btn).click()
 await p.screenshot({path:'web10.png'})
 await p.setViewportSize({width:400,height:812});await p.screenshot({path:'web11.png'})
 }finally{await b.close()}
})()
