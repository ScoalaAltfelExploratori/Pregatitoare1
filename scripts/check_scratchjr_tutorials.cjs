// Import each solution into ScratchJr Desktop Reborn, capture its blocks and run it.
const { chromium } = require('playwright');
const { unzipSync, strFromU8 } = require('fflate');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');
const { verifyMission } = require('./verify_tutorial_missions.cjs');
const root = path.resolve(__dirname, '../scratchjr/Tutorials');
const colors = ['Orange', 'Red', 'Yellow', 'Green', 'Blue', 'Purple'];

async function captureStrip(page, blocks, strip, directory, file) {
  const defs = strip.flatMap(b => b[0] === 'repeat' ? [b, ...b[4]] : [b]);
  // Select dropdown values through the editor so its menu icons are fully drawn.
  for (const [i, block] of defs.entries()) {
    if (!['message', 'onmessage', 'setspeed'].includes(block[0])) continue;
    const choice = block[0] === 'setspeed' ? block[1] : colors.indexOf(block[1]);
    const dropdown=blocks.nth(i).locator('canvas[width="48"][height="27"]');
    const item=page.locator('.menustyle .ddchoice').nth(choice);
    await dropdown.click({force:true});
    try { await item.waitFor({timeout:800}); }
    catch { await dropdown.click({force:true}); }
    await item.click({force:true});
  }
  const boxes = await blocks.evaluateAll(items => items.flatMap(el => {
    const rects = [el, ...el.querySelectorAll('.textfield,.numfield')];
    return rects.map(x => x.getBoundingClientRect().toJSON());
  }));
  const x = Math.floor(Math.min(...boxes.map(r => r.left))) - 3;
  const y = Math.floor(Math.min(...boxes.map(r => r.top))) - 3;
  const width = Math.ceil(Math.max(...boxes.map(r => r.right))) - x + 3;
  const height = Math.ceil(Math.max(...boxes.map(r => r.bottom))) - y + 3;
  assert.ok(x>=0 && y>=0 && x+width<=page.viewportSize().width && y+height<=page.viewportSize().height, file+' is outside the visible workspace');
  await page.screenshot({path:path.join(directory,file),clip:{x,y,width,height}});
}

async function capture(page, data, directory, variant, sheet) {
  for (const [index, pageId] of data.pages.entries()) {
    if(index>0) await page.locator(`[id="pagethumb ${index+1}"]`).click();
    const scene = data[pageId];
    await page.locator('#'+scene.sprites[0]).waitFor();
    const sceneFile = variant ? sheet.querySelector(`[data-model="${variant}"] img[data-page="${index+1}"]`)?.getAttribute('src') : `scena-${index+1}.jpg`;
    if(sceneFile) await page.locator('#stage').screenshot({path:path.join(directory,sceneFile),quality:92});
    for (const [i, id] of scene.sprites.entries()) {
      await page.locator('.spritethumb').nth(i).click();
      const all = page.locator('#'+id+'_scripts > div');
      let start = 0;
      for (const [j, strip] of scene[id].scripts.entries()) {
        const n = strip.reduce((sum,b) => sum + 1 + (b[0]==='repeat' ? b[4].length : 0), 0);
        const part = page.locator(`#${id}_scripts > div:nth-child(n+${start+1}):nth-child(-n+${start+n})`);
        assert.equal(await part.count(), n);
        const file = variant ? sheet.querySelector(`[data-model="${variant}"] [data-sprite="${id}"][data-strip="${j+1}"] img`).getAttribute('src') : `${id.replace('_','-')}-${j+1}.png`;
        if (!variant || file.startsWith(variant+'-')) await captureStrip(page,part,strip,directory,file);
        start += n;
      }
      assert.equal(await all.count(),start);
    }
  }
  if(data.pages.length>1) await page.locator('[id="pagethumb 1"]').click();
}

async function startRecording(page, data) {
  const sizes = Object.fromEntries(data.pages.flatMap(pid=>data[pid].sprites.map(id=>[id,data[pid][id]])));
  await page.evaluate(sizes => {
    window.tutorialFrames = [];
    window.tutorialRecording = true;
    function frame() {
      const state = {};
      for (const [id, actor] of Object.entries(sizes)) {
        const el = document.getElementById(id);
        if (!el || el.closest('.stagepage')?.style.visibility === 'hidden') continue;
        const css = getComputedStyle(el);
        const matrix = new DOMMatrix(css.transform);
        state[id] = [Math.round(matrix.e + Math.floor(actor.cx)), Math.round(matrix.f + Math.floor(actor.cy)), Number(css.opacity)];
      }
      state.text = document.getElementById('stage').innerText.trim();
      state.running = document.querySelector('#go.off') !== null;
      window.tutorialFrames.push(state);
      if(window.tutorialRecording) requestAnimationFrame(frame);
    }
    frame();
  },sizes);
}

async function observe(page, data, number) {
  await startRecording(page,data);
  await page.locator('#go').click();
  await page.waitForFunction(()=>document.querySelector('#go.off'));
  if(number===7) {
    await page.waitForFunction(() => {
      const xs=window.tutorialFrames.map(f=>f.p1_broasca?.[0]);
      return xs.filter((x,i)=>i && x===xs[0] && xs[i-1]>x).length>=2;
    });
    await page.locator('#go').click();
  }
  await page.waitForFunction(()=>document.querySelector('#go.on'));
  const frames = await page.evaluate(()=>{window.tutorialRecording=false;return window.tutorialFrames;});
  const first=frames[0], last=frames.at(-1);
  const moved=(id,axis)=>last[id][axis]-first[id][axis];
  if(number===0) {
    assert.equal(moved('p1_taxi',0),6*24);
    assert.equal(moved('p1_taxi',1),0);
  }
  if(number===1) {
    assert.equal(moved('p1_autobuz',0),96);
    for (const id of ['p1_ana','p1_dan']) assert.deepEqual(last[id],first[id]);
  }
  if(number===2) {
    assert.ok(frames.some(f=>f.p1_iepure[0]-first.p1_iepure[0]===144 && f.p1_caine[0]-first.p1_caine[0]<144));
    assert.equal(moved('p1_caine',0),144);
  }
  if(number===3) {assert.equal(moved('p1_soare',1),48);assert.equal(last.p1_soare[2],0);}
  if(number===4) {assert.ok(frames.some(f=>f.p1_soare?.[2]===0));assert.equal(last.p2_luna[1],96);}
  if(number===5) {assert.equal(moved('p1_liliac',0),96);assert.equal(last.p1_broasca[2],0);assert.ok(frames.some(f=>f.p1_broasca[1]<first.p1_broasca[1]));}
  if(number===6) {
    const ys=frames.map(f=>f.p1_minge[1]), bottom=ys[0]+48;
    assert.equal(ys.filter((y,i)=>i && y===bottom && ys[i-1]<bottom).length,3);
    assert.equal(moved('p1_minge',1),0);
  }
  if(number>=8) {
    assert.equal(moved('p1_caine',0),96);
    const lines = number===8 ? ['Salut!', 'Bună!'] : ['Jucăm?', 'Da!', 'Hai!'];
    const said = frames.map(f=>f.text).filter((t,i,arr)=>t && t!==arr[i-1]);
    assert.deepEqual(said,lines);
  }
}

async function run(browser, dir, variant) {
  const directory=path.join(root,dir), number=parseInt(dir,10);
  const file=path.join(directory,(variant || 'solutie')+'.sjr');
  const data=JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json']));
  const context=await browser.newContext({viewport:{width:1280,height:800}});
  try {
    const page=await context.newPage();
    page.setDefaultTimeout(30000);
    await page.goto(process.env.SCRATCHJR_HOME || 'https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/home.html');
    const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Open',{exact:true}).click()]);
    await chooser.setFiles(file);
    await page.locator('h4').filter({hasText:data.name}).click();
    await page.locator('#go.on').waitFor();
    await page.locator('#'+data.json.page1.sprites[0]).waitFor();
    if(!variant && number===1) {
      for (const [file,selector] of Object.entries({setbkg:'#setbkg',personaj:'.addsprite',grid:'#grid',go:'#go'})) {
        await page.locator(selector).screenshot({path:path.join(directory,`buton-${file}.png`)});
      }
    }
    const sheet = variant && new JSDOM(fs.readFileSync(path.join(directory,'index.html'),'utf8'));
    const resultFile = sheet && sheet.window.document.querySelector(`[data-model="${variant}"] img[data-result]`)?.getAttribute('src');
    try { await capture(page,data.json,directory,variant,sheet && sheet.window.document); }
    finally { if(sheet) sheet.window.close(); }
    if(variant) {
      await startRecording(page,data.json);
      await verifyMission(page,number,variant);
      if(resultFile) await page.locator('#stage').screenshot({path:path.join(directory,resultFile),quality:92});
    } else await observe(page,data.json,number);
    console.log('OK',dir,variant || '');
  } finally {await context.close();}
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const lessonIds=process.argv.slice(2).filter(n=>/^\d\d$/.test(n));
    const dirs=fs.readdirSync(root).filter(n=>/^\d\d-/.test(n) && (!lessonIds.length || lessonIds.includes(n.slice(0,2))));
    const stages=['atelier','puzzle','rezerva-1','rezerva-2'];
    const requested=stages.filter(key=>process.argv.includes(key));
    const variants=requested.length ? requested : (process.argv.includes('--extras') ? stages : [null]);
    for (const dir of dirs) {
      for (const variant of variants) {
        if (dir.startsWith('00-') && variant) continue;
        try { await run(browser,dir,variant); }
        catch (error) { console.error(dir,variant,error); process.exitCode=1; }
      }
    }
  } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
