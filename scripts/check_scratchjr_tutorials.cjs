// Import each solution into ScratchJr Desktop Reborn, capture its blocks and run it.
const { chromium } = require('playwright');
const { unzipSync, strFromU8 } = require('fflate');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../scratchjr/Tutorials');
const colors = ['Orange', 'Red', 'Yellow', 'Green', 'Blue', 'Purple'];

async function captureStrip(page, blocks, strip, directory, file) {
  const defs = strip.flatMap(b => b[0] === 'repeat' ? [b, ...b[4]] : [b]);
  // Select dropdown values through the editor so its menu icons are fully drawn.
  for (const [i, block] of defs.entries()) {
    if (!['message', 'onmessage', 'setspeed'].includes(block[0])) continue;
    const choice = block[0] === 'setspeed' ? block[1] : colors.indexOf(block[1]);
    await blocks.nth(i).locator('canvas[width="48"][height="27"]').click({force:true});
    await page.locator('.menustyle .ddchoice').nth(choice).click({force:true});
  }
  const boxes = await blocks.evaluateAll(items => items.flatMap(el => {
    const rects = [el, ...el.querySelectorAll('.textfield,.numfield')];
    return rects.map(x => x.getBoundingClientRect().toJSON());
  }));
  const x = Math.floor(Math.min(...boxes.map(r => r.left))) - 3;
  const y = Math.floor(Math.min(...boxes.map(r => r.top))) - 3;
  const width = Math.ceil(Math.max(...boxes.map(r => r.right))) - x + 3;
  const height = Math.ceil(Math.max(...boxes.map(r => r.bottom))) - y + 3;
  await page.screenshot({path:path.join(directory,file),clip:{x,y,width,height}});
}

async function capture(page, data, directory) {
  for (const [index, pageId] of data.pages.entries()) {
    await page.locator(`[id="pagethumb ${index+1}"]`).click();
    const scene = data[pageId];
    await page.locator('#'+scene.sprites[0]).waitFor();
    await page.locator('#stage').screenshot({path:path.join(directory,`scena-${index+1}.jpg`),quality:92});
    for (const [i, id] of scene.sprites.entries()) {
      await page.locator('.spritethumb').nth(i).click();
      const all = page.locator('#'+id+'_scripts > div');
      let start = 0;
      for (const [j, strip] of scene[id].scripts.entries()) {
        const n = strip.reduce((sum,b) => sum + 1 + (b[0]==='repeat' ? b[4].length : 0), 0);
        const part = page.locator(`#${id}_scripts > div:nth-child(n+${start+1}):nth-child(-n+${start+n})`);
        assert.equal(await part.count(), n);
        await captureStrip(page,part,strip,directory,`${id.replace('_','-')}-${j+1}.png`);
        start += n;
      }
      assert.equal(await all.count(),start);
    }
  }
  await page.locator('[id="pagethumb 1"]').click();
}

async function observe(page, data, number) {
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
        state[id] = [Math.round(matrix.e + actor.cx), Math.round(matrix.f + actor.cy), Number(css.opacity)];
      }
      state.text = document.getElementById('stage').innerText.trim();
      window.tutorialFrames.push(state);
      if(window.tutorialRecording) requestAnimationFrame(frame);
    }
    frame();
  },sizes);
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
  if(number===1) assert.equal(moved('p1_masina',0),144);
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

async function run(browser, dir) {
  const directory=path.join(root,dir), number=parseInt(dir,10);
  const file=path.join(directory,'solutie.sjr');
  const data=JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json']));
  const context=await browser.newContext({viewport:{width:1280,height:800}});
  try {
    const page=await context.newPage();
    page.setDefaultTimeout(18000);
    await page.goto('https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/home.html');
    const chooser=page.waitForEvent('filechooser');
    await page.getByText('Open',{exact:true}).click();
    await (await chooser).setFiles(file);
    await page.locator('h4').filter({hasText:data.name}).click();
    await page.locator('#go.on').waitFor();
    if(number===1) {
      for (const [file,selector] of Object.entries({setbkg:'#setbkg',personaj:'.addsprite',grid:'#grid',go:'#go'})) {
        await page.locator(selector).screenshot({path:path.join(directory,`buton-${file}.png`)});
      }
    }
    await capture(page,data.json,directory);
    await observe(page,data.json,number);
    console.log('OK',dir);
  } finally {await context.close();}
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const dirs=fs.readdirSync(root).filter(n=>/^\d\d-/.test(n) && (!process.argv[2] || process.argv.slice(2).includes(n.slice(0,2))));
    for(let i=0;i<dirs.length;i+=2) {
      const results=await Promise.allSettled(dirs.slice(i,i+2).map(dir=>run(browser,dir)));
      results.forEach((result,j)=>{if(result.status==='rejected'){console.error(dirs[i+j],result.reason);process.exitCode=1;}});
    }
  } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
