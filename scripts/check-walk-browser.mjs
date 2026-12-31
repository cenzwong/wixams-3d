import { createRequire } from 'node:module';
import { build } from 'esbuild';
import { readFileSync, mkdirSync } from 'node:fs';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.env.QA_DIR || '/tmp/wixams-walk';
mkdirSync(out, { recursive: true });
// Instrument only the local test response. Production exposes no scene handles.
const source = readFileSync('src/main.js', 'utf8').replace(
  /walk = createWalk\(.*?\);/, '$&\nwindow.qa = { engine, walk, allPlots, cameraRig };');
const bundle = await build({ stdin: { contents: source, resolveDir: 'src' },
  bundle: true, write: false, format: 'esm', target: 'es2022' });
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  for (const [id, end] of [['V2-BARRATT-476','V2-BARRATT-475'], ['V3-TW1-P118','V3-TW1-P123']]) {
    const page = await browser.newPage({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 0.5 });
    page.setDefaultTimeout(90000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/main.js', route => route.fulfill({ contentType: 'text/javascript', body: bundle.outputFiles[0].text }));
    await page.goto('http://127.0.0.1:4173/#cv=source-plans&dim=2d&plot=' + id, {waitUntil:'domcontentloaded'});
    await page.waitForFunction(() => window.qa && document.querySelector('#walk-start'));
    await page.evaluate(() => window.qa.cameraRig.tick(10));
    const snapshot = () => page.evaluate(() => {
      const { engine } = window.qa, c = engine.orthoCamera;
      return [location.hash, engine.getCameraMode(), c.zoom, ...c.position.toArray(),
        ...engine.controls.target.toArray(), ...c.projectionMatrix.elements];
    });
    for (const edges of [false,true]) {
      await page.locator('#lyr-fences').evaluate((el, on) => { if (el.checked !== on) el.click(); }, edges);
      await page.screenshot({path:out+'/'+id+'-'+edges+'-map.png'});
      const before = await snapshot();
      assert.ok(before[0].includes('plot='+id) && before[0].includes('cv=source-plans'), before[0]);
      assert.equal(before[1], '2d');
      await page.locator('#walk-start').evaluate(el => el.click());
      await page.evaluate(() => {
        window.qa.times = [];
        function sample(t) {
          if (!document.body.classList.contains('walking')) return;
          window.qa.times.push(t);
          requestAnimationFrame(sample);
        }
        requestAnimationFrame(sample);
      });
      const prefix = out+'/'+id+'-'+edges+'-';
      for (let frame=0; frame<6; frame++) {
        const point = await page.evaluate(({frame,id,end}) => {
          const {walk, allPlots} = window.qa;
          const a = allPlots.find(p=>p.id===id), b = allPlots.find(p=>p.id===end);
          const camera = walk.tick(0);
          const dx=b.x-a.x, dz=b.z-a.z;
          const key = dx*Math.cos(camera.rotation.y)-dz*Math.sin(camera.rotation.y)>0?'d':'a';
          const press = type => { for (const k of [key,'Shift']) window.dispatchEvent(new KeyboardEvent(type,{key:k})); };
          if (frame) {
            press('keydown');
            for(let i=0;i<Math.ceil(Math.hypot(dx,dz)/2.25);i++) walk.tick(0.1);
            press('keyup');
          }
          return camera.position.toArray();
        }, {frame,id,end});
        console.log(id,edges,frame,point);
        await page.screenshot({path:prefix+frame+'.png'});
      }
      await page.keyboard.press('Escape');
      await page.waitForFunction(()=>!document.body.classList.contains('walking'));
      assert.deepEqual(await snapshot(), before);
      assert.equal(await page.evaluate(()=>document.activeElement.id),'walk-start');
      assert.deepEqual(errors, []);
      console.log('Restored',id,edges,await page.evaluate(() => {
        const times = window.qa.times;
        const ms = times.slice(1).map((t,i)=>t-times[i]).sort((a,b)=>a-b);
        return { count: ms.length, medianMs: ms[Math.floor(ms.length/2)], maxMs: ms.at(-1) };
      }));
    }
    await page.close();
  }
} finally { await browser.close(); }
