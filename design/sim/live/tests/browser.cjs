// Exercise the public controls, inspector and engineering reader in a single cold session.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const address=process.argv[2],capture=process.argv.includes('--capture');
const screens=path.join(__dirname,'../screens');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',
  args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const errors=[],requests=[];
 function watch(page){
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  page.on('pageerror',e=>{errors.push(e.stack);console.error(e);});
  page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
  page.on('requestfailed',r=>errors.push(r.failure().errorText+' '+r.url()));
  page.on('request',r=>{requests.push(r.url());if(r.url().startsWith('http')&&new URL(r.url()).origin!==new URL(address).origin)errors.push('Off-site '+r.url());});
 }
 async function settled(page){await page.waitForFunction(()=>window.swarmDebug?.snapshot()?.messages>1&&swarmDebug.visual().settled&&!swarmDebug.visual().fallback);}
 async function poster(page,n){
  if(process.argv.includes('--posters'))await page.screenshot({path:path.join(__dirname,'../../../../web/sim/assets','story-'+n+'.jpg'),type:'jpeg',quality:84,style:'#space > :not(#flightCanvas){visibility:hidden!important}'});
 }
 async function shot(page,name){if(capture){await page.screenshot({path:path.join(screens,'dsplus_'+name+'.png'),timeout:60000});}}
 async function noMd(page){assert.deepEqual(await page.locator('a[href]').evaluateAll(links=>links.map(a=>a.getAttribute('href')).filter(h=>/\.md(?:$|[?#/])/i.test(decodeURIComponent(h)))),[]);}
 try{
 const page=await browser.newPage({viewport:capture?{width:1920,height:1080}:{width:1366,height:850},deviceScaleFactor:1});watch(page);
 await page.goto(address);await settled(page);await page.evaluate(()=>document.fonts.ready);
 assert.equal(await page.title(),'Dyson Swarm+');assert.equal(await page.locator('header,h1,input[type=range]').count(),0);
 assert(await page.locator('#guide').isHidden());assert(await page.locator('#engineering').isHidden());
 assert.deepEqual(await page.locator('#flightCanvas').evaluate(e=>[e.offsetWidth===innerWidth,e.offsetHeight===innerHeight]),[true,true]);
 assert(!requests.some(u=>/\.glb|studio\.rgba16f|engineering\.json/.test(u)),'Heavy assets requested during overview');
 assert.doesNotMatch(await page.locator('#space').innerText(),/%|newtons|thrust readout|kg\/s|control forces|Solar Observatory/i);
 await shot(page,'default');await poster(page,7);await noMd(page);
 await page.locator('#contextToggle').click();assert(await page.locator('#contextBody').isHidden());await page.locator('#contextToggle').click();
 await page.locator('#start').click();
 const expected=['Catch the sunlight','Send light to the pole','Let the gas escape','Push the Sun south','Bring the planets along','Keep comets on course'];
 const uniqueEyes=new Set();
 for(let i=0;i<6;i++){
  if(i)await page.locator('#next').click();await settled(page);
  assert.equal(await page.locator('#title').innerText(),expected[i]);assert(await page.locator('#guide').isVisible());
  assert((await page.locator('#space').getAttribute('data-highlight')).split(' ').length>=2);
  assert((await page.evaluate(()=>swarmDebug.visual().edges)).length>0||i===3,'No highlighted connection');
  uniqueEyes.add(JSON.stringify(await page.evaluate(()=>swarmDebug.visual().eye)));
  assert.doesNotMatch(await page.locator('#space').innerText(),/%|kg\/s|control forces/i);
  await shot(page,'guide_'+(i+1));await poster(page,i+1);
  // Hit the scene itself in each chapter. The part index is tested separately below.
  for(const id of [['collector'],['relay'],['pole'],['sun'],['Earth','receiver'],['shepherd']][i]){
   await settled(page);
   const pt=await page.evaluate(id=>swarmDebug.screenPoint(id),id);
   await page.mouse.click(pt.x,pt.y);
   await page.waitForFunction(id=>swarmDebug.visual().selected===id,id);
   await page.waitForFunction(()=>!!document.querySelector('#modelViewport').dataset.loaded);
   await page.keyboard.press('Escape');await page.waitForFunction(()=>!swarmDebug.visual().selected);
   assert.equal(await page.locator('#title').innerText(),expected[i]);
  }
  if(i===4){await page.locator('#partIndex summary').click();await shot(page,'right_panel');await page.locator('#partIndex summary').click();}
 }
 assert.equal(uniqueEyes.size,6);await page.locator('#next').click();assert.match(await page.locator('#counter').innerText(),/complete/i);
 for(let i=5;i>=0;i--){await page.keyboard.press('ArrowLeft');assert.equal(await page.locator('#title').innerText(),expected[i]);}
 assert(await page.locator('#back').isDisabled());await page.locator('#endGuide').click();await settled(page);
 // Pick the real collector geometry, not its text button.
 const point=await page.evaluate(()=>swarmDebug.screenPoint('collector'));
 await page.mouse.move(point.x,point.y);await page.waitForSelector('#pickHint:visible');assert.equal(await page.locator('#flightCanvas').evaluate(c=>c.style.cursor),'pointer');
 await page.mouse.click(point.x,point.y);await page.waitForSelector('#inspect[open]');
 const inspectCases=['collector','relay','pole','receiver','shepherd','Earth','sun','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune'];
 const photos={collector:'collector',relay:'relay',pole:'pole',receiver:'helper',shepherd:'shepherd',Earth:'planet',sun:'sun'};
 for(const [i,id] of inspectCases.entries()){
  if(i){if(!await page.locator('#partIndex').evaluate(d=>d.open))await page.locator('#partIndex summary').click();
   await page.locator('#partButtons [data-inspect="'+id+'"]').click();}
  const type=id==='pole'?'cutaway':['collector','relay','receiver','shepherd'].includes(id)?'cad':'globe';
  await page.waitForFunction(type=>document.querySelector('#modelViewport').dataset.loaded===type,type,{timeout:60000});await settled(page);
  assert.equal(await page.evaluate(()=>swarmDebug.visual().selected),id);
  const focus=await page.locator('#space').getAttribute('data-highlight');assert(focus.split(' ').includes(id));
  assert((await page.evaluate(()=>swarmDebug.visual().edges)).length>0);
  if(type==='cutaway')assert(await page.locator('#cutaway text').count()>=4);
  else{
   const pins=page.locator('.hotspot:visible');assert(await pins.count()>=3);assert(await pins.evaluateAll(items=>items.every(n=>n.dataset.node)));
   await page.waitForFunction(()=>document.querySelector('#modelViewport').dataset.hdr==='true');
   assert(+await page.locator('#modelViewport').getAttribute('data-triangles')>1000);
  }
  assert(await page.locator('#inspectStats dt').count()>=2);assert.equal(await page.locator('#reasoning h3').count(),3);
  if(photos[id])await shot(page,'inspect_'+photos[id]);
  if(id==='collector'){
   const box=await page.locator('#cadCanvas').boundingBox(),before=await page.locator('#leaders path').first().getAttribute('d');
   await page.mouse.move(box.x+box.width*.5,box.y+box.height*.5);await page.mouse.down();
   await page.mouse.move(box.x+box.width*.64,box.y+box.height*.56,{steps:5});await page.mouse.up();await page.mouse.wheel(0,-90);
   assert.notEqual(await page.locator('#leaders path').first().getAttribute('d'),before);
  }
  if(id==='collector'){
   await page.getByRole('button',{name:'Wing hinge',exact:true}).click();await page.waitForSelector('.hotspot[data-node="Hinge inspection/pin"]:visible');
   await shot(page,'inspect_collector_hinge');
   await page.locator('.hotspot[data-node="Hinge inspection/pin"]').click();assert.match(await page.locator('#modelHint').innerText(),/Close-up/);
   await page.locator('#inspectEngineering').click();await page.waitForSelector('#engContent[data-section=collector] math');
   await page.keyboard.press('Escape');assert(await page.locator('#inspect').isVisible());
  }
  if(i%2)await page.locator('#closeInspect').click();else await page.keyboard.press('Escape');
  await page.waitForSelector('#space[data-mode=default]');assert(await page.locator('#inspect').isHidden());
 }
 if(await page.locator('#partIndex').evaluate(d=>d.open))await page.locator('#partIndex summary').click();
 await page.locator('#roadBtn').click();assert(await page.locator('#roadmap').isVisible());
 const steps=page.locator('#roadSteps button');assert.equal(await steps.count(),8);
 for(let i=0;i<8;i++){await steps.nth(i).click();await settled(page);assert.equal(await steps.nth(i).getAttribute('aria-pressed'),'true');
  assert((await page.evaluate(()=>swarmDebug.visual().focus)).length);if(i===3)await shot(page,'roadmap');}
 await page.locator('#closeRoad').click();await page.locator('#engineeringBtn').click();
 const keys=['sun','collector','relay','pole','receiver','planets','shepherd'];
 for(const key of keys){await page.locator('#engNav [data-key="'+key+'"]').click();assert(await page.locator('#engContent math').isVisible());
  assert(await page.locator('#engContent details').count()>=1);
  assert(await page.locator('#engContent math').evaluate(eq=>getComputedStyle(eq).display.includes('math')&&eq.querySelector('mrow').getBoundingClientRect().width<eq.clientWidth));}
 await page.locator('#engNav [data-key=pole]').click();await shot(page,'engineering');
 await page.locator('#engContent a').first().click();await page.waitForSelector('#engContent[data-record]');assert(await page.locator('#engContent table').count());await noMd(page);
 await page.locator('#engNav [data-key=sources]').click();await page.getByText('Original papers and laboratory comparisons',{exact:true}).click();
 assert(await page.locator('#engContent a[href^="https://doi.org/"]').count()>10);await noMd(page);
 await page.locator('#engNav [data-key=live]').click();assert.equal(await page.locator('#liveForces div').count(),8);assert.match(await page.locator('#livePower').innerText(),/81.06%/);
 await page.keyboard.press('Escape');assert(await page.locator('#engineering').isHidden());
 await settled(page);const before=await page.evaluate(()=>swarmDebug.visual().eye);
 await page.mouse.move(325,420);await page.mouse.down();await page.mouse.move(385,445,{steps:4});await page.mouse.up();
 assert.notDeepEqual(await page.evaluate(()=>swarmDebug.visual().eye),before);
 const state=await page.evaluate(()=>swarmDebug.snapshot().solar);assert(state.track.active&&!state.hybrid&&state.planets.length===8&&state.orbits.every(o=>o.e<1));assert(state.track.flow>1e14&&state.forces.length===9);
 await page.close();
 const phone=await browser.newPage({viewport:{width:412,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});watch(phone);await phone.goto(address);await settled(phone);
 assert(await phone.locator('#contextBody').isHidden());const mobileFrames=[];
 async function phoneFrame(title){if(capture)mobileFrames.push([title,(await phone.screenshot()).toString('base64')]);}
 await phoneFrame('Explore');await phone.locator('#start').tap();await settled(phone);await shot(phone,'mobile_portrait');await phoneFrame('Follow the guide');
 await phone.locator('#labels [data-kind=collector]:visible').tap();await phone.waitForFunction(()=>document.querySelector('#modelViewport').dataset.loaded==='cad');
 assert(await phone.locator('#inspect').isVisible());await phoneFrame('Inspect a part');await phone.locator('#closeInspect').tap();assert.equal(await phone.locator('#title').innerText(),expected[0]);
 assert(await phone.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
 await noMd(phone);
 if(capture){
  const sheet=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
  await sheet.setContent('<body style="margin:0;background:#090b13;color:#c7d3d6;display:flex;align-items:center;justify-content:space-evenly;height:100vh;font:18px monospace">'+
   mobileFrames.map(([title,data])=>'<figure><figcaption style="padding-bottom:15px">'+title+'</figcaption><img width="412" height="844" style="border:1px solid #39424e" src="data:image/png;base64,'+data+'"></figure>').join('')+'</body>');
  await sheet.locator('img').evaluateAll(images=>Promise.all(images.map(i=>i.decode())));await shot(sheet,'mobile');await sheet.close();
 }
 assert.deepEqual(errors,[]);console.log('Guide, navigation, touch, all 14 inspections, connections, roadmap, Engineering and live dynamics passed. Zero console, page or request errors.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
