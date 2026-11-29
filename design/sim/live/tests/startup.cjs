const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const address=process.argv[2],cases=process.argv.slice(3);
const healthy=()=>window.swarmDebug?.snapshot()?.messages>1&&swarmDebug.visual().triangles>0&&!swarmDebug.visual().fallback;
async function run(browser,scenario){
 const ctx=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:2});
 try{
  const p=await ctx.newPage(),errors=[],requests=[],exceptions=[];p.setDefaultTimeout(30000);
  const cdp=await ctx.newCDPSession(p);await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text()+' '+m.location().url);});p.on('pageerror',e=>exceptions.push(e.stack));
  p.on('requestfailed',r=>requests.push(r.failure().errorText+' '+r.url()));p.on('response',r=>{if(r.status()>=400)requests.push(r.status()+' '+r.url());});
  const seen=[];p.on('request',r=>{seen.push(r.url());if(r.url().startsWith('http')&&new URL(r.url()).origin!==new URL(address).origin)requests.push(r.url());});
  const go=()=>p.goto(address,{waitUntil:'domcontentloaded'}),live=()=>p.waitForFunction(healthy);
  async function openPart(id){if(!await p.locator('#partIndex').evaluate(d=>d.open))await p.locator('#partIndex summary').click();await p.locator('#partButtons [data-inspect="'+id+'"]').click();}
  async function diagnostics(pattern){
   await p.waitForSelector('#visualNote:visible');assert(await p.locator('#engineering').isHidden());
   await p.locator('#engineeringBtn').click();assert.match(await p.locator('#visualErrors').innerText(),pattern);
   assert.match(await p.locator('#visualErrors').innerText(),/\n\s+at /);await p.locator('#closeEngineering').click();
  }
  let allowed=/$a/;
  if(scenario==='clean'||scenario==='stale'){
   if(scenario==='stale')await ctx.route(u=>u.pathname.endsWith('/worker.mjs')&&u.search!=='?story=2',r=>r.fulfill({contentType:'text/javascript',body:"onmessage=()=>{throw Error('stale worker')};"}));
   await go();await live();assert(seen.some(url=>url.endsWith('/worker.mjs?story=2')));
   if(scenario==='clean'){
    await p.reload({waitUntil:'domcontentloaded'});await live();assert(await p.locator('#guide').isHidden());assert(await p.locator('#engineering').isHidden());
    const widths=await p.evaluate(()=>Promise.all(Array.from({length:7},async(_,i)=>{const im=new Image();im.src='assets/story-'+(i+1)+'.jpg';await im.decode();return im.naturalWidth;})));assert(widths.every(w=>w>0));
    await p.locator('#start').click();for(let i=0;i<4;i++)await p.locator('#next').click();
    await p.waitForFunction(()=>swarmDebug.visual().settled&&swarmDebug.visual().step===4&&swarmDebug.snapshot().solar.orbits.length===8);
    await openPart('receiver');await p.waitForFunction(()=>document.querySelector('#modelViewport').dataset.loaded==='cad');await p.keyboard.press('Escape');
    await p.locator('#engineeringBtn').click();await p.waitForSelector('math');await p.keyboard.press('Escape');
   }
  }else if(scenario==='delay'){
   let release;const gate=new Promise(r=>release=r);
   await ctx.route(/\.glb$/,async r=>{await gate;await r.continue();});
   await go();await live();assert(!seen.some(u=>u.endsWith('.glb')));
   await openPart('relay');await p.waitForSelector('#modelStatus:visible');await p.locator('#closeInspect').click();
   await p.locator('#start').click();await p.locator('#next').click();await live();
   release();await openPart('shepherd');await p.waitForSelector('#modelViewport[data-loaded=cad]');
   assert.equal(await p.locator('#inspectTitle').innerText(),'Comet shepherd');assert(await p.locator('.hotspot[data-node^="comet_shepherd/"]').count()>2);
  }else if(scenario==='late'){
   await p.addInitScript(()=>{window.Worker=class extends Worker{constructor(...args){super(...args);
    this.addEventListener('message',e=>{e.stopImmediatePropagation();window.releaseSnapshot=()=>this.dispatchEvent(new MessageEvent('message',{data:e.data}));},{once:true});}};});
   await go();await p.waitForFunction(()=>window.releaseSnapshot&&window.swarmDebug);
   await p.locator('#start').click();await p.locator('#next').click();assert(await p.locator('#still').isVisible());assert.equal(await p.evaluate(()=>swarmDebug.snapshot()),undefined);
   await p.evaluate(()=>releaseSnapshot());await live();assert.equal(await p.evaluate(()=>swarmDebug.visual().step),1);
  }else if(scenario==='model'){
   allowed=/collector_v2_light\.glb/;await ctx.route('**/collector_v2_light.glb',r=>r.fulfill({status:404,body:'Missing'}));await go();await live();
   await openPart('collector');await p.waitForSelector('#visualNote:visible',{state:'attached'});assert.match(await p.locator('#modelStatus').innerText(),/unavailable/);
   await p.locator('#closeInspect').click();await diagnostics(/collector_v2_light\.glb.*404/);await openPart('relay');await p.waitForSelector('#modelViewport[data-loaded=cad]');
  }else if(scenario==='worker'){
   allowed=/Injected worker failure/;await ctx.route('**/worker.mjs?*',async r=>{const res=await r.fetch();await r.fulfill({response:res,body:(await res.text())+"\nself.onmessage=function initFailure(){throw new Error('Injected worker failure')};"});});
   await go();await diagnostics(/Injected worker failure[\s\S]*at initFailure/);
   await p.locator('#start').click();await p.locator('#next').click();assert(await p.locator('#still').isVisible());assert.match(await p.locator('#still').getAttribute('src'),/story-2.jpg/);
  }else if(scenario==='draw'){
   allowed=/Injected draw failure/;await go();await live();await p.evaluate(async()=>{
    const {FlightView}=await import('./flight-view.mjs');const saved=FlightView.prototype.draw;FlightView.prototype.draw=function(){FlightView.prototype.draw=saved;throw Error('Injected draw failure');};});
   await p.waitForSelector('#still:visible');await diagnostics(allowed);await p.locator('#start').click();await live();
  }else if(scenario==='webgl1'){
   allowed=/WebGL context/;await go();await p.waitForFunction(()=>window.swarmDebug?.snapshot()?.messages>1);await diagnostics(/Error creating WebGL context/);
   await p.locator('#start').click();await p.locator('#next').click();assert(await p.locator('#still').isVisible());assert.match(await p.locator('#still').getAttribute('src'),/story-2.jpg/);
   await openPart('pole');await p.waitForSelector('#modelViewport[data-loaded=cutaway]');
  }else throw Error('Unknown case '+scenario);
  assert.deepEqual(exceptions,[]);assert.deepEqual(errors.filter(e=>!allowed.test(e)),[]);assert.deepEqual(requests.filter(e=>!allowed.test(e)),[]);
  console.log(scenario+' passed');
 }finally{await ctx.close();}
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',
 args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader',...(cases.includes('webgl1')?['--disable-webgl2']:[])]});
 try{for(const c of cases)await run(b,c);}finally{await b.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
