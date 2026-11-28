// Use the same static entry point, UI controls and production module worker as a visitor.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const screens=process.env.REPLAY_SCREENS || path.join(__dirname,'../screens');
const address=process.argv[2], errors=[],external=[];
const executablePath=process.env.CHROME_BIN || ['/opt/google/chrome/chrome','/usr/bin/chromium','/usr/bin/google-chrome'].find(fs.existsSync);
(async()=>{
  const browser=await chromium.launch({executablePath,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const wire=page=>{
      page.on('pageerror',e=>errors.push(String(e)));
      page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
      page.on('request',r=>{if(r.url().startsWith('http')&&new URL(r.url()).origin!==new URL(address).origin)external.push(r.url());});
      page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
    };
    const page=await browser.newPage({viewport:{width:1440,height:1080},deviceScaleFactor:1});
    wire(page);
    const wait=fn=>page.waitForFunction(fn,null,{timeout:45000});
    const snap=()=>page.evaluate(()=>swarmDebug.snapshot());
    const shot=name=>page.screenshot({path:path.join(screens,name+'.png')});
    const click=selector=>page.locator(selector).click();
    const play=async(on)=>{
      const playing=await page.locator('#play').getAttribute('aria-label')==='Pause simulation';
      if(on!==playing)await click('#play');
    };
    await page.goto(address+"?quality=test");
    await wait(()=>window.swarmDebug?.snapshot()?.messages>=4);
    const start=await snap(),year=31557600,myr=year*1e6;
    assert.equal(start.view,'solar');
    assert.equal(await page.locator('[data-view="solar"]').getAttribute('aria-pressed'),'true');
    assert.equal(await page.locator('#design,#density').count(),0);
    assert(!/as drawn|areal density|failing|custom mass/i.test(await page.locator('aside').innerText()));
    assert.equal(start.solar.planets.length,8);
    assert.equal(start.ladder,'v2');
    assert.deepEqual(await page.locator('#ladder option').evaluateAll(nodes=>nodes.map(o=>o.value)),['v1','v2']);
    await play(false);
    await page.locator('#cursor').fill('2580');
    await wait(()=>swarmDebug.snapshot()?.solar.track.t>3e5*31557600);
    await play(true);
    await wait(()=>!swarmDebug.snapshot().solar.hybrid&&Number(document.querySelector('#flightCanvas').dataset.parcels)>50);
    await play(false);
    await click('#forces summary');
    await wait(()=>document.querySelectorAll('#forceRows dt').length===8);
    await shot('v2_solar_system');
    await click('#plumeView');
    assert.equal(await page.locator('#plumeView').getAttribute('aria-pressed'),'true');
    await shot('v2_sun_plume');
    await click('#plumeView');
    await click('#forces summary');
    await page.locator('#speed').selectOption(String(1000*year));
    await play(true);await wait(()=>swarmDebug.snapshot().solar.hybrid);await play(false);
    await page.locator('#cursor').fill('5042');
    await wait(()=>swarmDebug.snapshot().solar.track.sign===-1);
    await page.locator('#follow').uncheck();
    const fastState=(await snap()).solar;
    assert(fastState.hybrid && Math.abs(fastState.track.t/myr-.6)<.001);
    assert(Math.abs(parseFloat(await page.locator('#distance').innerText())-fastState.track.x)<.0001);
    await shot('v2_warp');
    await page.locator('#follow').check();
    await page.locator('#ladder').selectOption('v1');
    await wait(()=>swarmDebug.snapshot()?.ladder==='v1');
    await page.locator('#cursor').fill('5042');
    await wait(()=>swarmDebug.snapshot().solar.track.x>2.18);
    const slowState=(await snap()).solar;
    const distanceRateRatio=(fastState.track.x/fastState.track.t)/(slowState.track.x/slowState.track.t);
    assert(distanceRateRatio>38&&distanceRateRatio<41);
    await shot('ladder_v1');
    await click('#restart');await play(true);
    await page.locator('#speed').selectOption(String(year));
    await wait(()=>swarmDebug.snapshot().solar.track.t>0.19*31557600);
    await play(false);
    assert(!(await snap()).solar.hybrid);
    await shot('solar_system');

    await page.locator('#speed').selectOption(String(5*myr));
    await play(true);
    await wait(()=>swarmDebug.snapshot().solar.track.t>29e6*31557600);
    await play(false);
    await page.waitForTimeout(180);
    const warped=await snap(),track=warped.solar.track;
    assert(warped.solar.hybrid && track.x>2.185 && track.sign===-1);
    assert(Math.abs(track.remaining+track.x-4.37)<1e-9);
    const expected=4.37-0.5*Math.abs(track.comA)*(track.end-track.t)**2/(299792458*year);
    assert(Math.abs(expected-track.x)<1e-10);
    assert(Math.abs(parseFloat(await page.locator('#distance').innerText())-expected)<.0001);
    assert((await page.locator('#distanceUnits').innerText()).includes('AU'));
    for(const [i,r] of warped.solar.planets.entries()){
      const au=Math.hypot(...r),o=warped.solar.orbits[i];
      assert(au>.29 && au<31 && au>=o.a*(1-o.e)-1e-8 && au<=o.a*(1+o.e)+1e-8);
    }
    await page.locator('#follow').uncheck();
    assert.equal(await page.locator('#flightTitle').innerText(),'Launch frame');
    await shot('solar_system_warp');
    await page.locator('#cursor').fill('10000');
    await wait(()=>swarmDebug.snapshot().solar.track.sign===0);
    assert.equal((await snap()).solar.track.v,0);
    await page.locator('#mission').selectOption('push');
    await wait(()=>swarmDebug.snapshot()?.mission==='push');
    await page.locator('#cursor').fill('1000');
    await wait(()=>swarmDebug.snapshot().solar.track.x>1);
    assert(Math.abs((await snap()).solar.track.x-1.1854153)<.000001);
    await page.locator('#speed').selectOption('1');
    await play(true);
    await wait(()=>!swarmDebug.snapshot().solar.hybrid);
    await play(false);

    await click('[data-view="system"]');
    await wait(()=>swarmDebug.snapshot().view==='system');
    await shot('swarm_full');
    for(const label of ['#collectorLabel','#mirrorLabel'])assert(await page.locator(label).isVisible());
    assert(start.tiles===start.operating && start.collectors===3072);
    const mark=await page.locator('#selection').boundingBox();assert(mark);
    await click('#next');await wait(()=>swarmDebug.snapshot().selected.i===1);
    await page.mouse.click(mark.x+mark.width/2,mark.y+mark.height/2);
    await wait(()=>swarmDebug.snapshot().selected.i!==1);
    await page.locator('#partType').selectOption('collector');
    await wait(()=>!swarmDebug.snapshot().selected.tile);
    assert.equal(await page.locator('#cad').getAttribute('href'),'../collector/');
    assert((await page.locator('#station').textContent()).includes('46.49'));
    await click('[data-view="engine"]');
    await click('[data-age="aged"]');
    await wait(()=>swarmDebug.snapshot()?.age==='aged');
    await play(true);
    await wait(()=>swarmDebug.snapshot().localTime>86400);
    await play(false);
    await page.locator('#map').check();
    await shot('engine_hover');
    assert.equal((await snap()).selected.status,0);
    assert.equal(await page.locator('#cad').getAttribute('href'),'../engine/');
    await page.goto(new URL('../caplan/',address).href);
    for(const [i,key] of ['polar_relay','planet_trim','comet_shepherd'].entries()){
      await click('[data-scene="'+key+'"]');
      await wait(()=>document.querySelector('#loading').hidden);
      await page.waitForFunction(key=>document.querySelector('[data-scene="'+key+'"]').getAttribute('aria-pressed')==='true',key);
      assert.equal(await page.locator('#readiness').innerText(),'FUTURE-TECH');
      await click('#explode');assert.equal(await page.locator('#explode').getAttribute('aria-pressed'),'true');
      await page.locator('#parts').selectOption('2');
      assert((await page.locator('#mass').innerText()).includes('kg'));
      if(i===0){
        await click('#explode');
        const box=await page.locator('#model').boundingBox();
        let picked=false;
        for(const [u,v] of [[.60,.52],[.40,.45],[.50,.42],[.36,.53],[.55,.60]]){
          const x=box.x+box.width*u,y=box.y+box.height*v;
          await page.mouse.move(x,y);
          if(await page.locator('#hover').isVisible()){
            await page.mouse.click(x,y);picked=true;break;
          }
        }
        assert(picked && await page.locator('#parts').inputValue()!=='0');
        await page.locator('#parts').selectOption('8');
        await page.screenshot({path:path.join(screens,'caplan_viewer.png')});
      }
    }
    await click('details.context summary');
    await page.locator('#branch').selectOption('primary');
    await wait(()=>document.querySelector('#legend').textContent.startsWith('FUSION'));
    await click('#explode');assert.equal(await page.locator('#explode').getAttribute('aria-pressed'),'true');
    await page.close();
    const mobile=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
    wire(mobile);await mobile.goto(address+"?quality=test");
    await mobile.waitForFunction(()=>window.swarmDebug?.snapshot()?.messages>=4);
    await mobile.screenshot({path:path.join(screens,'mobile.png'),fullPage:true});
    assert(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await mobile.close();
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    console.log(JSON.stringify({chromium:browser.version(),v2Myr:fastState.track.t/myr,v2Ly:fastState.track.x,distanceRateRatio,warpMyr:track.t/myr,warpLy:track.x,errors,external}));
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
