// Cold-start and recovery checks. A page gets a fresh profile, cache and worker.
const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const address=process.argv[2],cases=process.argv.slice(3);
const chapter=i=>document.querySelectorAll('#chapters button')[i].click();
const healthy=()=>window.swarmDebug?.snapshot()?.messages>1&&
  swarmDebug.visual().triangles>0&&!swarmDebug.visual().fallback;
const allAssets=()=>swarmDebug.visual().loaded.length===4&&swarmDebug.visual().stars===8920;

async function run(browser,scenario){
  const context=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:2});
  try{
    const page=await context.newPage();
    page.setDefaultTimeout(45000);
    const cdp=await context.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
    await cdp.send('Runtime.enable');
    const exceptions=[],errors=[],requests=[];
    cdp.on('Runtime.consoleAPICalled',event=>{
      if(event.type==='error')console.error('Console call stack',event.stackTrace?.callFrames);
    });
    page.on('pageerror',error=>{exceptions.push(error.stack);console.error(error.stack);});
    page.on('console',message=>{
      if(message.type()==='error'){
        const detail=message.text()+' @ '+message.location().url;
        errors.push(detail);console.error(detail);
      }
    });
    page.on('request',r=>{
      if(r.url().startsWith('http')&&new URL(r.url()).origin!==new URL(address).origin)requests.push(r.url());
    });
    page.on('response',r=>{if(r.status()>=400)requests.push(r.status()+' '+r.url());});
    page.on('requestfailed',r=>requests.push(r.failure().errorText+' '+r.url()));
    let allowConsole=()=>false,allowRequest=()=>false;
    const go=()=>page.goto(address,{waitUntil:'domcontentloaded'});
    const wait=fn=>page.waitForFunction(fn,null,{polling:100});
    async function live(){
      await wait(healthy);
      const epoch=await page.evaluate(()=>swarmDebug.snapshot().solar.track.t);
      await page.waitForFunction(t=>swarmDebug.snapshot().solar.track.t>t,epoch);
    }
    async function drawer(reason){
      const note=page.locator('#visualNote'),drawer=page.locator('#engineers');
      assert.equal(await drawer.evaluate(el=>el.open),false);
      assert.equal(await note.innerText(),'Some visuals are unavailable on this device');
      assert(await note.isVisible());
      assert.doesNotMatch(await page.locator('body').innerText(),reason);
      await drawer.locator(':scope > summary').click();
      const trace=await drawer.locator('#visualErrors').innerText();
      assert.match(trace,reason);assert.match(trace,/\n\s+at /);
      assert(errors.some(allowConsole),'Expected the diagnostic in the console');
    }

    if(scenario==='clean'||scenario==='stale'){
      if(scenario==='stale'){
        // The pre-story worker initialized run only for the legacy reset message.
        await context.route(url=>url.pathname.endsWith('/worker.mjs')&&!url.search,
          r=>r.fulfill({contentType:'text/javascript',body:
            "let run;onmessage=({data})=>{if(data.type==='reset')run={count:1};postMessage(run.count);};"}));
      }
      await go();await live();await wait(allAssets);
      if(scenario==='clean'){
        await page.waitForLoadState('networkidle');
        await page.reload({waitUntil:'domcontentloaded'}); // CDP cache bypass is still active.
        await live();await wait(allAssets);
        if(await page.locator('#still').count()){
          const widths=await page.evaluate(()=>Promise.all(Array.from({length:7},async (_,i)=>{
            const image=new Image();image.src='assets/story-'+(i+1)+'.jpg';
            await image.decode();return image.naturalWidth;
          })));
          assert(widths.every(width=>width>0));
        }
      }
      assert.deepEqual(await page.evaluate(()=>[innerWidth,innerHeight,devicePixelRatio]),[1440,900,2]);
      await page.evaluate(chapter,4);
      await wait(()=>swarmDebug.visual().scene===4&&swarmDebug.visual().settled&&
        swarmDebug.visual().gravity===8&&swarmDebug.visual().triangles>0&&
        [...document.querySelectorAll('.tag:not([hidden])')].some(el=>el.textContent.includes('Earth')));
    }else if(scenario==='delay'){
      let release;
      const gate=new Promise(resolve=>{release=resolve;});
      await context.route(/\.(glb|jpg)$|hyg-bright\.json$/,async route=>{
        if(!route.request().url().includes('/story-'))await gate;
        await route.continue();
      });
      await go();await live();
      assert.deepEqual(await page.evaluate(()=>swarmDebug.visual().loaded),[]);
      await page.evaluate(chapter,4);
      await wait(()=>swarmDebug.visual().settled&&swarmDebug.visual().gravity===8);
      release();await wait(allAssets);await live();
    }else if(scenario==='late'){
      // Hold the real response to init. The worker and all model requests still run.
      await page.addInitScript(()=>{
        window.Worker=class extends Worker{
          constructor(...args){
            super(...args);
            this.addEventListener('message',event=>{
              event.stopImmediatePropagation();
              window.releaseSnapshot=()=>this.dispatchEvent(new MessageEvent('message',{data:event.data}));
            },{once:true});
          }
        };
      });
      await go();await wait(()=>window.releaseSnapshot&&window.swarmDebug?.visual().loaded.length===4);
      assert.equal(await page.evaluate(()=>swarmDebug.snapshot()),undefined);
      await page.evaluate(chapter,4);
      await wait(()=>!document.querySelector('#still').hidden&&document.querySelector('#still').naturalWidth>0);
      assert.equal(await page.evaluate(()=>swarmDebug.visual().triangles),0);
      await page.evaluate(()=>releaseSnapshot());
      await live();await wait(()=>swarmDebug.visual().gravity===8);
    }else if(scenario==='model'){
      allowRequest=s=>s.includes('404 ')&&s.endsWith('/collector.glb');
      allowConsole=s=>s.includes('/collector.glb')&&s.includes('404');
      await context.route('**/collector.glb',r=>r.fulfill({status:404,body:'missing'}));
      await go();await live();
      await wait(()=>swarmDebug.visual().loaded.length===3&&!document.querySelector('#visualNote').hidden);
      assert(!await page.evaluate(()=>swarmDebug.visual().loaded.includes('collector')));
      await page.evaluate(chapter,1);
      await wait(()=>swarmDebug.visual().settled&&swarmDebug.visual().triangles>0&&!swarmDebug.visual().fallback);
      await drawer(/collector\.glb.*404/);
    }else if(scenario==='draw'){
      allowConsole=s=>s.includes('Injected draw failure');
      await go();await live();
      await page.evaluate(async()=>{
        const {FlightView}=await import('./flight-view.mjs');
        const draw=FlightView.prototype.draw;
        FlightView.prototype.draw=function(){
          FlightView.prototype.draw=draw;
          throw new Error('Injected draw failure');
        };
      });
      await wait(()=>swarmDebug.visual().fallback&&document.querySelector('#still').naturalWidth>0);
      await drawer(/Injected draw failure/);
      await page.evaluate(chapter,2);await live();
    }else if(scenario==='worker'){
      allowConsole=s=>s.includes('Injected worker failure');
      await context.route(url=>url.pathname.endsWith('/worker.mjs'),async route=>{
        const response=await route.fetch();
        await route.fulfill({response,body:(await response.text())+
          "\nself.onmessage=function initFailure(){throw new Error('Injected worker failure');};"});
      });
      await go();
      await wait(()=>!document.querySelector('#visualNote').hidden);
      await drawer(/Injected worker failure[\s\S]*at initFailure/);
      await page.evaluate(chapter,1);
      await wait(()=>!document.querySelector('#still').hidden&&document.querySelector('#still').src.endsWith('story-2.jpg')&&document.querySelector('#still').naturalWidth>0);
    }else if(scenario==='webgl1'){
      allowConsole=s=>/WebGL context/.test(s);
      await go();await wait(()=>window.swarmDebug?.snapshot()?.messages>1);
      await drawer(/Error creating WebGL context/);
      await page.evaluate(chapter,5);
      await wait(()=>!document.querySelector('#still').hidden&&document.querySelector('#still').src.endsWith('story-6.jpg')&&document.querySelector('#still').naturalWidth>0);
    }else throw Error('Unknown case '+scenario);
    assert.deepEqual(exceptions,[]);
    assert.deepEqual(errors.filter(s=>!allowConsole(s)),[]);
    assert.deepEqual(requests.filter(s=>!allowRequest(s)),[]);
    console.log(scenario+' passed');
  }finally{await context.close();}
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/opt/google/chrome/chrome',
    args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader',
      ...(cases.includes('webgl1')?['--disable-webgl2','--disable-accelerated-2d-canvas']:[])]});
  try{for(const scenario of cases)await run(browser,scenario);}
  finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
