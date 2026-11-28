// Serve the repository root with python -m http.server before running.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const base=path.resolve(__dirname,'..'), root=path.resolve(base,'../../..');
const url=process.argv[2]||'http://127.0.0.1:8163/web/engine/';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const report={devices:{},checks:{},errors:[],inputs:{}};
function fingerprint(dir){
 for(const f of fs.readdirSync(dir,{withFileTypes:true})){
   const full=path.join(dir,f.name);
   if(f.isDirectory())fingerprint(full);else report.inputs[path.relative(root,full)]=sha(fs.readFileSync(full));
 }
}
fingerprint(path.join(root,'web/engine'));fingerprint(path.join(root,'web/collector/vendor'));
for(const f of ['web/collector/museum.css','web/index.html',...['lod','optical_cases','mission_trace','exploded_bay','exploded_edge_joint','photon_flow'].map(k=>'design/engine/exhibit/exports/'+k+'.json')])report.inputs[f]=sha(fs.readFileSync(path.join(root,f)));
const ready=(page,v)=>page.waitForFunction(v=>{const s=document.querySelector('#stage').dataset;return s.view===v&&s.ready==='true';},v,{timeout:45000});
const state=p=>p.locator('#stage').evaluate(o=>({...o.dataset}));
async function choose(page,v){
 if(['cap','ring','bay','cell'].includes(v))await page.locator('[data-view="'+v+'"]').click();
 else await page.selectOption('#detail',v);
 await ready(page,v);await page.waitForTimeout(500);
}
async function aim(page){
 const box=await page.locator('#model').boundingBox();
 for(const [x,y] of [[.48,.43],[.44,.49],[.4,.47],[.35,.46],[.42,.58],[.47,.55],[.38,.6],[.52,.52],[.55,.45],[.45,.36]]){
   const p=[box.x+x*box.width,box.y+y*box.height];
   await page.mouse.move(...p);
   if(await page.locator('#hover').waitFor({state:'visible',timeout:600}).then(()=>true,()=>false))return p;
 }
 throw Error('No selectable component under sampled pixels');
}
async function tour(page){
 const box=await page.locator('#model').boundingBox();
 await page.mouse.move(box.x+box.width*.5,box.y+box.height*.5);await page.mouse.down();
 const timing=await page.evaluate(async()=>{
   const c=document.querySelector('canvas'),r=c.getBoundingClientRect(),dt=[];
   let start,last;
   await new Promise(resolve=>{function step(t){
     if(start===undefined)start=t;else dt.push(t-last);last=t;
     const phase=Math.min(1,(t-start)/10000)*2*Math.PI;
     c.dispatchEvent(new PointerEvent('pointermove',{pointerId:1,pointerType:'mouse',bubbles:true,buttons:1,clientX:r.x+r.width*(.5+.14*Math.sin(phase)),clientY:r.y+r.height*(.5+.045*Math.sin(phase))}));
     if(t-start<10000)requestAnimationFrame(step);else resolve();
   }requestAnimationFrame(step);});
   dt.sort((a,b)=>a-b);return {frames:dt.length,p95_ms:dt[Math.ceil(.95*dt.length)-1],duration_ms:last-start};
 });await page.mouse.up();return timing;
}
async function run(){
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-breakpad']});
 try{
 report.browser=browser.version();
 for(const [device,viewport] of Object.entries({desktop:{width:1920,height:1080},mobile:{width:390,height:780}})){
  const ctx=await browser.newContext({viewport,deviceScaleFactor:device==='mobile'?2:1,reducedMotion:device==='mobile'?'reduce':'no-preference'});
  const page=await ctx.newPage(),d=report.devices[device]={tour:{},views:{}};
  const check=(k,b)=>{report.checks[device+' '+k]=!!b;if(!b)throw Error(k);};
  page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});
  page.on('response',r=>{if(r.status()>=400)report.errors.push(r.status()+' '+r.url());});
  const cdp=await ctx.newCDPSession(page);await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
  await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:100,downloadThroughput:1250000,uploadThroughput:1250000});
  await page.goto(url);await ready(page,'cap');
  Object.assign(d,await page.evaluate(()=>{
    const c=document.querySelector('canvas'),gl=c.getContext('webgl2'),ext=gl.getExtension('WEBGL_debug_renderer_info');
    const resources=performance.getEntriesByType('resource');return {transfer_bytes:performance.getEntriesByType('navigation')[0].transferSize+resources.reduce((s,r)=>s+r.transferSize,0),initial_assets:resources.filter(r=>/\.glb$/.test(r.name)).map(r=>r.name.split('/').pop()),ready_ms:+document.querySelector('#stage').dataset.readyMs,backbuffer:[c.width,c.height],samples:gl.getParameter(gl.SAMPLES),renderer:gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)};
  }));
  check('cap-only first load',d.initial_assets.join()==='engine_cap.glb');
  const file=path.join(base,'renders',device==='desktop'?'viewer.png':'viewer_mobile.png');
  await page.screenshot({path:file,fullPage:device==='mobile'});d.screenshot_sha256=sha(fs.readFileSync(file));
  check('responsive width',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  for(const [from,to] of [['cap','ring'],['ring','bay'],['bay','cell']]){
    await page.waitForTimeout(500);const p=await aim(page);check(from+' hover',!!await page.locator('#hover').textContent());await page.mouse.click(...p);await ready(page,to);check(from+' click to '+to,true);
  }
  await page.selectOption('#parts','0');check('cell extras',Number.isFinite(parseFloat((await page.textContent('#mass')).replaceAll(',','')))&&!!await page.textContent('#mat'));
  for(const v of ['bay','edge','four','pair','station','drive','hub','cell','cap','ring']){
    await choose(page,v);d.views[v]=await state(page);
    if(v==='bay'||v==='edge'){
      const image=()=>page.locator('canvas').screenshot().then(sha);
      await page.mouse.move(0,0);const installed=await image();await page.click('#explode');const apart=await image();
      check(v+' exploded transform',installed!==apart&&(await state(page)).exploded==='true');
      await page.click('#explode');check(v+' reassembled',installed===await image());
    }
    if(v==='cap'||v==='edge'||v==='cell')d.tour[v]=await tour(page);
  }
  await page.click('#push');check('photon overlay',await page.locator('#flow').isVisible());await page.click('#close');
  await page.selectOption('#age','aged');check('aged travel endpoint',(await page.textContent('#position')).includes('47.21 Myr'));
  await page.locator('#clock').fill('500');check('quadratic reversal position',(await page.textContent('#position')).includes('2.185 ly'));
  await page.click('#earth summary');const before=await page.textContent('#flux');await page.check('#shade');
  check('shade changes disk only',before!==await page.textContent('#flux')&&before.split('infrared')[1]===(await page.textContent('#flux')).split('infrared')[1]);
  await page.click('#orbits summary');check('continuous push comparison',(await page.textContent('#continuous')).includes('1.157 ly'));
  await ctx.close();
 }
 }finally{await browser.close();fs.writeFileSync(path.join(base,'exports/viewer_smoke.json'),JSON.stringify(report,null,2)+'\n');}
 if(report.errors.length)throw Error(report.errors.join('\n'));
}
run().catch(e=>{console.error(e);process.exitCode=1;});
