// Run against a static server at the repository root. CHROME_BIN selects a local Chromium.
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base=path.resolve(__dirname,'..'), web=path.resolve(base,'../../../../web/collector');
const work=path.join(base,'.work/runB');
const url=process.argv[2] || 'http://127.0.0.1:8172/web/collector/';
const out=path.join(base,'out/viewer_smoke.json');
const glb=fs.readFileSync(path.join(web,'collector_v2_light.glb'));
const doc=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)));
const parts=new Map(doc.nodes.map(n=>[n.extras?.id,n.extras]));
const sha=buffer=>crypto.createHash('sha256').update(buffer).digest('hex');
const evidence={errors:[],devices:{},checks:{},viewer_sha256:{},model_sha256:sha(glb)};
const check=(name,predicate)=>{evidence.checks[name]=Boolean(predicate);if(!predicate)throw Error(name);};
function files(dir) {
  return fs.readdirSync(dir,{withFileTypes:true}).flatMap(o=>o.isDirectory()?files(path.join(dir,o.name)):path.join(dir,o.name));
}
for (const f of files(web)) evidence.viewer_sha256[path.relative(web,f)]=sha(fs.readFileSync(f));
for (const f of ['exploded_transforms.json','inspection_paths.json']) evidence.viewer_sha256[f]=sha(fs.readFileSync(path.join(base,'out',f)));
function checkErrors(page) {
  page.on('console',msg=>{if(msg.type()==='error')evidence.errors.push(msg.text());});
  page.on('pageerror',err=>evidence.errors.push(err.message));
  page.on('response',res=>{if(res.status()>=400)evidence.errors.push(res.status()+' '+res.url());});
}
async function ready(page) {
  await page.goto(url,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>document.querySelector('#stage').dataset.ready==='true',null,{timeout:60000});
}
const state=page=>page.locator('#stage').evaluate(el=>({...el.dataset}));
async function snap(page,file) {
  await page.mouse.move(1,1);
  return page.locator('canvas').screenshot(file ? {path:file} : {});
}
async function measure(page) {
  const result={};
  for(const index of [0,3,2]){
    await page.locator('#views [data-scene="'+index+'"]').click();
    const r=await page.locator('canvas').boundingBox();
    await page.mouse.move(r.x+r.width/2,r.y+r.height/2);
    await page.mouse.down();
    // The view is selected before the synthetic move sequence starts.
    result[index]=await panTiming(page);
    await page.mouse.up();
    const s=await state(page);
    Object.assign(result[index],{draw_calls:+s.drawCalls,triangles:+s.triangles,geometry_bytes:+s.geometryBytes});
  }
  return result;
}
async function panTiming(page){
  return page.evaluate(async ()=>{
    const c=document.querySelector('canvas'),r=c.getBoundingClientRect();
    let start,last;const dt=[];
    await new Promise(done=>{
      function step(t){
        if(start===undefined)start=t;else dt.push(t-last);
        last=t;
        const phase=Math.min(1,(t-start)/10000)*2*Math.PI;
        c.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerId:1,pointerType:'mouse',buttons:1,clientX:r.x+r.width*(.5+.17*Math.sin(phase)),clientY:r.y+r.height*(.5+.055*Math.sin(phase))}));
        if(phase<2*Math.PI)requestAnimationFrame(step);else done();
      }requestAnimationFrame(step);
    });
    dt.sort((a,b)=>a-b);
    return {frames:dt.length,elapsed_ms:last-start,p50_ms:dt[Math.floor(dt.length*.5)],p95_ms:dt[Math.ceil(dt.length*.95)-1]};
  });
}
async function run() {
  fs.mkdirSync(work,{recursive:true});
  const browser=await chromium.launch({executablePath:process.env.CHROME_BIN, args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-crash-reporter','--disable-breakpad']});
  try {
    evidence.browser=browser.version();
    for(const [label,viewport] of Object.entries({desktop:{width:1920,height:1080},mobile:{width:360,height:640}})){
      const context=await browser.newContext({viewport,deviceScaleFactor:label==='mobile'?2:1});
      const page=await context.newPage();checkErrors(page);
      const cdp=await context.newCDPSession(page);
      await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
      await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:100,downloadThroughput:1250000,uploadThroughput:1250000});
      await ready(page);
      const data=evidence.devices[label]=await page.evaluate(()=>{
        const gl=document.querySelector('canvas').getContext('webgl2'),debug=gl.getExtension('WEBGL_debug_renderer_info');
        const resources=[...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')].filter(r=>r.name.startsWith(location.origin));
        return {ready_ms:performance.getEntriesByName('collector-ready')[0].startTime,transfer_bytes:resources.reduce((n,r)=>n+r.transferSize,0),renderer:debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),viewport:[innerWidth,innerHeight],depth_bits:gl.getParameter(gl.DEPTH_BITS),samples:gl.getParameter(gl.SAMPLES),device_pixel_ratio:devicePixelRatio,backbuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight]};
      });
      await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1});
      const installed=await state(page);
      check(label+' installed scene',installed.selectedId==='article' && +installed.triangles===207204);
      check(label+' page width',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      await page.screenshot({path:path.join(base,'renders',label==='desktop'?'viewer.png':'viewer_mobile.png'),fullPage:label==='mobile'});
      // Centre-to-edge grid search uses actual browser ray picking and hover events.
      const r=await page.locator('canvas').boundingBox();let id=null;
      for(const dx of [0,-.05,.06,.12,-.17]){
        const x=r.x+r.width*(.5+dx),y=r.y+r.height*.50;
        await page.mouse.move(x,y);
        await page.waitForTimeout(70);
        if(await page.locator('#hover').isVisible()){await page.mouse.click(x,y);id=(await state(page)).selectedId;break;}
      }
      const picked=parts.get(id);
      check(label+' hover and click metadata',id && id!=='article' && await page.locator('#part').textContent()===picked.definition && await page.locator('#sub').textContent()===picked.subsystem && await page.locator('#mat').textContent()===picked.material);
      const massText=await page.locator('#mass').textContent();
      const [number,unit]=massText.replaceAll(',','').split(' ');
      const mass=Number(number)*({kg:1,g:.001,mg:.000001}[unit]);
      check(label+' picked glTF mass',Math.abs(mass-picked.mass_kg)<=Math.max(.00051, picked.mass_kg*.00051));
      data.picked={id,material:picked.material,mass:massText};
      await page.locator('summary').click();
      await page.getByRole('button',{name:'Photovoltaic blanket',exact:true}).click();
      const isolated=await state(page);
      check(label+' subsystem isolation',+isolated.triangles>0 && +isolated.triangles<207204);
      await page.getByRole('button',{name:'All subsystems',exact:true}).click();
      for(const [i,expected] of [[0,4],[3,17],[2,72],[1,0]]){
        await page.locator('#views [data-scene="'+i+'"]').click();
        const before=await snap(page);
        check(label+' pose IDs scene '+i,+(await state(page)).poseIds===expected);
        if(!expected){check(label+' cassette assembly only',await page.locator('#explode').isDisabled());continue;}
        await page.locator('#explode').click();
        const after=await snap(page);
        check(label+' visible separation scene '+i,sha(before)!==sha(after));
        await page.locator('#explode').click();
        const restored=await snap(page);
        check(label+' exact picture reassembly scene '+i,sha(before)===sha(restored));
      }
      data.tour=await measure(page);
      await context.close();
      const file=path.join(base,'renders',label==='desktop'?'viewer.png':'viewer_mobile.png');
      data.screenshot_sha256=sha(fs.readFileSync(file));
    }
    check('clean console and resource loads',evidence.errors.length===0);
    evidence.passed=true;
  } finally {await browser.close();}
}
run().catch(e=>{evidence.exception=e.stack;evidence.passed=false;console.error(e);process.exitCode=1;})
  .finally(()=>fs.writeFileSync(out,JSON.stringify(evidence,null,2)+'\n'));
