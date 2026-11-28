// Exercise the production guide on loopback, optionally recording the frames
// from this same tour. A single browser and renderer serve every camera.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright-core');
const address=process.argv[2],capture=process.argv.includes('--capture');
const screens=path.join(__dirname,'../screens');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||
    ['/opt/google/chrome/chrome','/usr/bin/chromium'].find(fs.existsSync),
    args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const page=await browser.newPage({viewport:capture?{width:1920,height:1080}:{width:1090,height:800},deviceScaleFactor:1});
    const errors=[];
    page.on('console',m=>{if(m.type()==='error'){console.error(m.text());errors.push(m.text());}});
    page.on('pageerror',e=>{console.error(e);errors.push(e.message);});
    page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
    page.on('requestfailed',r=>errors.push('Request failed '+r.url()));
    page.on('request',r=>{if(r.url().startsWith('http')&&new URL(r.url()).origin!==new URL(address).origin)errors.push('Off-site '+r.url());});
    await page.goto(address);
    await page.waitForFunction(()=>window.swarmDebug?.snapshot()?.messages>1&&swarmDebug.visual().loaded.length===4&&swarmDebug.visual().stars===8920,null,{timeout:60000}).catch(async e=>{console.error(await page.locator('#loading').textContent(),await page.evaluate(()=>window.swarmDebug?.visual()));throw e;});
    assert.equal(await page.locator('#engineers').evaluate(el=>el.open),false);
    assert(await page.locator('#back').isDisabled());
    const body=await page.locator('body').textContent();
    assert.doesNotMatch(body,/mirror|ladder|time rate|elapsed time|mission time|polar plume|planets traveling/i);
    assert.equal(await page.locator('input[type=range],#speed,#cursor,#play,[data-age]').count(),0);
    assert.equal(await page.locator('select:visible').count(),0);
    async function ready(i){
      await page.waitForFunction(i=>swarmDebug.visual().scene===i&&swarmDebug.visual().settled&&
        document.querySelectorAll('.tag:not([hidden])').length>0,i);
      assert.equal(await page.locator('#chapters [aria-current=step]').count(),i<6?1:0);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    }
    async function photo(file){if(capture)console.log('Recording',file);if(capture)await page.screenshot({path:path.join(screens,'story_'+file+'.png'),timeout:60000});}
    for(let i=0;i<7;i++){
      if(i>0){if(i%2)await page.locator('#next').click();else await page.keyboard.press('ArrowRight');}
      await ready(i);
      const expected=[
        ['Sunlight collector','Swarm around the Sun'],['Heated north pole','Polar relay','Sunlight collector'],
        ['Heated north pole','Escaping gas'],['Push on the Sun','Escaping gas'],
        ['Orbit helper · Earth','Gravity pulls inward'],['Comet shepherd','Comet','Nudged path','Old path'],
        ['Our solar system']
      ];
      assert.deepEqual((await page.locator('.tag:visible').allTextContents()).sort(),expected[i].sort());
      if(i===1)assert.match(await page.locator('#allocation').textContent(),/81.06%.*18.80%.*0.14%.*computing0%/);
      if(i===2)assert(await page.evaluate(()=>swarmDebug.visual().parcels>50));
      if(i===4)assert.equal(await page.evaluate(()=>swarmDebug.visual().gravity),8);
      if(i===6)assert.match(await page.locator('#sentence').textContent(),/4.37 light-years.*1.19 million years.*braking/);
      await photo(i===6?'end':i+1);
    }
    await page.getByRole('button',{name:'Explore freely'}).click();
    await page.waitForFunction(()=>swarmDebug.visual().free);
    const eyes=()=>page.evaluate(()=>swarmDebug.visual().eye);
    const pre=await eyes(),box=await page.locator('canvas').boundingBox();
    const x=box.x+box.width/2,y=box.y+box.height/2;
    await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x+90,y+36,{steps:4});await page.mouse.up();
    assert.notDeepEqual(await eyes(),pre);
    await page.locator('#chapters button').nth(2).click();
    await page.waitForFunction(()=>swarmDebug.visual().free&&swarmDebug.visual().scene===2&&swarmDebug.visual().settled);
    await page.locator('#back').click();
    for(let i=5;i>=0;i--){
      if(i%2)await page.keyboard.press('ArrowLeft');else await page.locator('#back').click();
      assert.equal(await page.locator('body').getAttribute('data-scene'),String(i+1));
    }
    const state=await page.evaluate(()=>swarmDebug.snapshot().solar);
    assert(state.track.active&&!state.hybrid&&state.planets.length===8&&state.orbits.every(o=>o.e<1));
    assert(state.track.flow>1e14&&state.forces.length===9);
    await page.locator('#engineers>summary').click();
    await page.locator('#article').selectOption('shepherd');
    assert.match(await page.locator('#articleInfo').textContent(),/reference comet/);
    await page.waitForFunction(()=>document.querySelector('#engineers').open&&document.querySelectorAll('#telemetry div').length===6);
    assert.equal(await page.locator('#articleModel').getAttribute('href'),'assets/shepherd.glb');
    assert.equal(await page.locator('#forces div').count(),8);
    await page.locator('#engineers>summary').click();
    await page.setViewportSize({width:412,height:844});await page.locator('#chapters button').nth(1).click();
    await ready(1);
    assert.deepEqual((await page.locator('.tag:visible').allTextContents()).sort(),['Heated north pole','Polar relay','Sunlight collector']);
    await page.evaluate(()=>scrollTo(0,0));await photo('mobile');
    for(const sel of ['#sentence','#back','#next','#engineers>summary']){
      const bounds=await page.locator(sel).boundingBox();assert(bounds.x>=0&&bounds.x+bounds.width<=413);
    }
    assert.deepEqual(errors,[]);console.log('Six scenes, end, free camera, reverse navigation, drawer, mobile and direct integration passed. Zero browser or request errors.');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
