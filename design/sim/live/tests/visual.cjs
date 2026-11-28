// Static-page visual acceptance. Pass --capture to record the six exhibit plates.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const v2=process.argv.includes('--capture-v2');
const address=process.argv[2],capture=v2||process.argv.includes('--capture'),screens=path.join(__dirname,'../screens');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||['/opt/google/chrome/chrome','/usr/bin/chromium'].find(fs.existsSync),
    args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errors=[],external=[],report={},mobileFrames=[],files=new Map();
  try{
    const page=await browser.newPage({viewport:capture?{width:1920,height:1080}:{width:1000,height:760},deviceScaleFactor:1});
    page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error'){errors.push(m.text());console.error(m.text());}});
    page.on('response',r=>{files.set(new URL(r.url()).pathname,Number(r.headers()['content-length']||0));if(r.status()>=400)errors.push(r.status()+' '+r.url());});
    page.on('request',r=>{if(r.url().startsWith('http')&&new URL(r.url()).origin!==new URL(address).origin)external.push(r.url());});
    await page.emulateMedia({reducedMotion:'reduce'});
    await page.goto(address+(capture?'?quality=high':'?quality=test'));
    const wait=(fn,arg)=>page.waitForFunction(fn,arg,{timeout:60000});
    await wait(()=>window.swarmDebug?.snapshot()&&swarmDebug.visual().textures===8&&swarmDebug.visual().stars===8920);
    // Keep the integrated epoch still for photography. Exercise the camera motion independently.
    if(!capture)await page.emulateMedia({reducedMotion:'no-preference'});
    async function record(shot,file){
      await page.locator('[data-shot="'+shot+'"]').click();
      await wait(shot=>swarmDebug.visual().shot===shot&&swarmDebug.visual().settled,shot);
      if(shot==='swarm'||shot==='mirror'){
        await wait(name=>swarmDebug.visual().hardware[name].near>0,shot==='swarm'?'collector':'tile');
      }else if(shot==='polar')await wait(()=>swarmDebug.visual().hardware.relay.loaded&&Number(document.querySelector('#flightCanvas').dataset.parcels)>50);
      await page.evaluate(()=>window.scrollTo(0,0));await page.waitForTimeout(250);
      if(capture&&file.startsWith('phone'))mobileFrames.push(await page.screenshot({timeout:60000}));
      else if(capture)await page.screenshot({path:path.join(screens,(v2?'after2_':'after_')+file+'.png'),timeout:60000});
      const stage=await page.locator(shot==='swarm'||shot==='mirror'?'#scene':'#flightCanvas').screenshot();
      const {execFileSync}=require('node:child_process');
      execFileSync('python3',['-c','from PIL import Image,ImageStat;import io,sys;im=Image.open(io.BytesIO(sys.stdin.buffer.read())).convert("L");assert ImageStat.Stat(im).stddev[0]>6, "blank stage"'],{input:stage});
      const v=await page.evaluate(()=>swarmDebug.visual());report[file]=v;console.log(file,JSON.stringify(v));
    }
    if(v2){
      await page.locator('#cursor').fill('2580');
      await wait(()=>swarmDebug.snapshot().solar.track.flow>1e14);
      await record('polar','sun_plume');
      await record('mirror','mirror_cap');
      assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
      return;
    }
    await record('overview','solar_system');console.log('Opening bytes',Array.from(files.values()).reduce((a,b)=>a+b,0));
    await page.locator('#cursor').fill('2580');
    await wait(()=>swarmDebug.snapshot().solar.track.flow>1e14);
    await record('polar','sun_plume');
    await record('swarm','swarm_closeup');
    assert(report.swarm_closeup.hardware.collector.far>0);
    if(!capture){
      const zoom=n=>page.evaluate(n=>{for(let i=0;i<n;i++)document.querySelector('#zoomOut').click();},n);
      await zoom(14);await wait(()=>swarmDebug.visual().hardware.collector.focus?.mid>.5);
      await zoom(17);await wait(()=>swarmDebug.visual().hardware.collector.focus?.far>.95);
    }
    await record('mirror','mirror_cap');
    await record('travel','planets_traveling');
    for(const [details,button,article] of [['#forces','#seeReceiver','receiver'],['#cloud','#seeShepherd','shepherd']]){
      await page.locator(details+' summary').click();await page.locator(button).click();
      await wait(article=>swarmDebug.visual().hardware[article].near>0,article);
      await page.locator(details+' summary').click();
    }
    await page.setViewportSize({width:412,height:844});await record('overview','phone_overview');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    if(capture){
      await record('polar','phone_polar');await record('swarm','phone_swarm');
      const plate=await browser.newPage({viewport:{width:1920,height:1080}});
      await plate.setContent('<body style="margin:0;height:100vh;display:flex;align-items:center;justify-content:space-evenly;background:#d9d9ce">'+mobileFrames.map(buf=>'<img style="height:100%;width:auto" src="data:image/png;base64,'+buf.toString('base64')+'">').join('')+'</body>');
      await plate.screenshot({path:path.join(screens,'after_mobile.png')});await plate.close();
    }
    // Run the production quality controller at known frame intervals. Rendering time on
    // software GL varies with other jobs, so do not use a hardware-specific assertion.
    const fallback=await page.evaluate(async()=>{
      const [{Exposure},{Scene,PerspectiveCamera}]=await Promise.all([import('./optics.mjs'),import('three')]);
      const before=location.href;history.replaceState(null,'',location.pathname);
      const q=new Exposure(document.createElement('canvas'),new Scene(),new PerspectiveCamera());q.resize(80,60);
      const levels=[q.report()];
      for(let i=0;i<40;i++){q.observe(40);if(i===19||i===39)levels.push(q.report());}
      q.r.dispose();history.replaceState(null,'',before);return levels;
    });
    assert.deepEqual(fallback.map(q=>q.level),['high','medium','low']);assert(!fallback[2].bloom);
    const tourBytes=Array.from(files.values()).reduce((a,b)=>a+b,0);
    console.log('Tour bytes',tourBytes);assert(tourBytes<25e6);
    if(!capture){
      await page.setViewportSize({width:1440,height:900});await page.goto(address);
      await wait(()=>window.swarmDebug?.snapshot()?.messages>=4&&swarmDebug.visual().textures===8);
      for(const shot of process.argv.includes('--benchmark')?['overview','polar','swarm','mirror','travel']:['overview']){
        if(shot==='polar'){
          await page.locator('#cursor').fill('2580');
          await wait(()=>swarmDebug.snapshot()?.solar.track.flow>1e14);
        }
        await page.locator('[data-shot="'+shot+'"]').click();
        await wait(shot=>swarmDebug.visual().shot===shot&&swarmDebug.visual().settled,shot);
        const frames=await page.evaluate(async()=>{
          const intervals=[];let last;
          for(let i=0;i<96;i++){const now=await new Promise(requestAnimationFrame);if(i>=48)intervals.push(now-last);last=now;}
          intervals.sort((a,b)=>a-b);
          const {level,dpr,bloom,calls,triangles}=swarmDebug.visual().quality;
          return {median:intervals[24],p95:intervals[45],level,dpr,bloom,calls,triangles};
        });
        console.log('Running view',shot,JSON.stringify(frames));
      }
    }
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    console.log('fallback',fallback.map(q=>q.level).join(' → '),'Chromium',browser.version());
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
