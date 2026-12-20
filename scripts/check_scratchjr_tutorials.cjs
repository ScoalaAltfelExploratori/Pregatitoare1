// Import each solution into ScratchJr Desktop Reborn, capture its blocks and run it.
const { chromium } = require('playwright');
const { unzipSync, zipSync, strFromU8, strToU8 } = require('fflate');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');
const { verifyMission, verifyBus } = require('./verify_tutorial_missions.cjs');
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
    if(process.argv.includes('--scenes-only')) continue;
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
  if(number===1) {
    verifyBus(frames,'solutie');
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

async function openProject(page, file, name) {
  await page.goto(process.env.SCRATCHJR_HOME || 'https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/home.html');
  const input=page.locator('#open-project-file-input');
  await page.locator('#openproject').click();
  try { await input.waitFor({state:'attached',timeout:1500}); }
  catch { await page.locator('#openproject').click(); }
  await input.setInputFiles(file);
  await page.locator('h4').filter({hasText:name}).click();
  await page.locator('#go.on').waitFor();
}

// Exercise the loose block a child would tap, starting at the stock gallery size.
async function checkGallerySizes(browser) {
  const examples = new Map();
  const archives = [];
  for (const dir of fs.readdirSync(root).filter(name=>/^\d\d-/.test(name))) {
    const folder = path.join(root,dir);
    for (const file of fs.readdirSync(folder).filter(name=>name.endsWith('.sjr'))) archives.push(path.join(folder,file));
  }
  for (const [i,slug] of ['stafeta','muzeu','autobuz','spectacol'].entries()) {
    const folder = path.join(root,'../../materiale',`Lectia_0${i+1}_ScratchJr`, 'solutii_'+slug);
    for (const file of fs.readdirSync(folder).filter(name=>name.endsWith('.sjr'))) archives.push(path.join(folder,file));
  }
  for (const file of archives) {
    const project = JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json'])).json;
    for (const pid of project.pages) for (const id of project[pid].sprites) {
      const sprite = project[pid][id];
      if (sprite.type==='sprite') examples.set(sprite.md5+' '+sprite.scale,sprite);
    }
  }
  const pictureDir = path.resolve(root,'../blocuri-marime');
  fs.mkdirSync(pictureDir,{recursive:true});
  const galleryPage=await browser.newPage({viewport:{width:1280,height:800}});
  try {
    const taxi=path.join(root,'00-cu-taxiul/solutie.sjr');
    const title=JSON.parse(strFromU8(unzipSync(fs.readFileSync(taxi))['project/data.json'])).name;
    await openProject(galleryPage,taxi,title);
    await galleryPage.locator('.addsprite').click({position:{x:30,y:20}});
    for (const asset of new Set([...examples.values()].map(s=>s.md5))) {
      const thumb=galleryPage.locator(`#libframe .assetbox[id="${asset}"]`);
      assert.equal(await thumb.evaluate(el=>el.scale),0.5,asset);
    }
  } finally {await galleryPage.close();}
  const pictures = new Set();
  for (const [key, sprite] of examples) {
    const steps = Math.round((0.5-sprite.scale)*20);
    if (!steps) {assert.equal(sprite.scale,0.5); continue;}
    const cmd = steps>0 ? 'shrink':'grow';
    const number = Math.abs(steps);
    const archive = unzipSync(fs.readFileSync(path.join(root,'00-cu-taxiul/solutie.sjr')));
    const data = JSON.parse(strFromU8(archive['project/data.json']));
    const scene=data.json.page1;
    for (const id of scene.sprites) delete scene[id];
    scene.sprites=['sample']; scene.layers=['sample']; scene.lastSprite='sample';
    const strip=[[cmd,number,50,45]];
    scene.sample={...sprite,id:'sample',shown:true,homeshown:true,scale:0.5,homescale:0.5,defaultScale:0.5,
      xcoor:240,homex:240,ycoor:180,homey:180,scripts:[strip]};
    data.name='Probă '+key;
    archive['project/data.json']=strToU8(JSON.stringify(data));
    const context=await browser.newContext({viewport:{width:1280,height:800}});
    try {
      const page=await context.newPage();
      await openProject(page,{name:'proba.sjr',mimeType:'application/octet-stream',buffer:Buffer.from(zipSync(archive))},data.name);
      const block=page.locator('#sample_scripts > div').first();
      const file=cmd+'-'+number+'.png';
      if (!pictures.has(file)) {
        await captureStrip(page,block,strip,pictureDir,file);
        pictures.add(file);
      }
      const scale=()=>page.locator('#sample').evaluate(el=>new DOMMatrix(getComputedStyle(el).transform).a);
      assert.equal(await scale(),0.5,key);
      await block.click({position:{x:22,y:20}});
      await page.waitForFunction(target=>Math.abs(new DOMMatrix(getComputedStyle(document.getElementById('sample')).transform).a-target)<0.00001,sprite.scale,{timeout:5000});
      await page.waitForFunction(()=>document.querySelector('#go.on'));
      const box=await block.boundingBox();
      const palette=await page.locator('#palette').boundingBox();
      await page.mouse.move(box.x+22,box.y+20); await page.mouse.down();
      await page.mouse.move(palette.x+palette.width/2,palette.y+palette.height/2,{steps:15});
      await page.mouse.up();
      await block.waitFor({state:'hidden',timeout:3000});
      await page.locator('#flip').click();
      await page.locator('h4').filter({hasText:data.name}).click();
      await page.locator('#go.on').waitFor();
      assert.equal(await page.locator('#sample_scripts .numfield').count(),0,key);
      assert.equal(await scale(),sprite.scale,key);
      console.log('OK',key,cmd,number);
    } finally {await context.close();}
  }
}

async function captureBusSteps(browser, directory) {
  const read = name => unzipSync(fs.readFileSync(path.join(directory,name+'.sjr')));
  const decode = zip => JSON.parse(strFromU8(zip['project/data.json']));
  const sheet = new JSDOM(fs.readFileSync(path.join(directory,'index.html'),'utf8'));
  const doc = sheet.window.document;
  const source = stage => decode(read(stage)).json.page1;
  const draft = decode(read('import/Autobuz'));
  const scene = draft.json.page1;
  const shots = path.join(directory,'capturi');
  fs.mkdirSync(shots,{recursive:true});
  fs.mkdirSync(path.join(directory,'blocuri'),{recursive:true});
  const expected = [
    [204,228,204,1], [204,228,204,1], [204,228,228,1], [204,228,228,0],
    [396,228,228,0], [396,228,228,0], [396,420,228,1], [396,420,204,1],
    [396,420,204,1,156,228,0], [396,420,204,1,156,228,0],
    [396,420,204,1,252,228,1], [396,420,204,1,252,204,1]
  ];
  async function load(data, archive) {
    const page = await browser.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1.5});
    archive['project/data.json'] = strToU8(JSON.stringify(data));
    await openProject(page,{name:'pas.sjr',mimeType:'application/octet-stream',buffer:Buffer.from(zipSync(archive))},data.name);
    await page.locator('#backdrop.in').waitFor({state:'hidden'});
    return page;
  }
  async function captureCode(page, model, figure) {
    const {actor,strip,count}=figure.dataset;
    const sprite=model[actor], idx=Number(strip)-1;
    const blocks=sprite.scripts[idx];
    assert.equal(blocks.length,Number(count));
    await page.locator('.spritethumb').nth(model.sprites.indexOf(actor)).click({position:{x:22,y:22}});
    const offset=sprite.scripts.slice(0,idx).reduce((n,s)=>n+s.length,0);
    const elements=page.locator(`#${actor}_scripts > div:nth-child(n+${offset+1}):nth-child(-n+${offset+blocks.length})`);
    assert.equal(await elements.count(),blocks.length);
    await captureStrip(page,elements,blocks,directory,figure.querySelector('img').getAttribute('src'));
  }
  const steps=[...doc.querySelectorAll('.ride-step')];
  assert.equal(steps.length,expected.length);
  for (const [i, step] of steps.entries()) {
    if(i===8) {
      const both=source('import/Dan');
      for(const id of scene.sprites) assert.deepEqual(scene[id],both[id]);
      assert.deepEqual(both.p1_dan.scripts,[]);
      Object.assign(scene,both);
    }
    const figure=step.querySelector('.code');
    const {actor,strip,count,stage}=figure.dataset;
    const idx=Number(strip)-1, final=source(stage);
    scene[actor].scripts[idx]=final[actor].scripts[idx].slice(0,Number(count));
    const completed=[0,3,7,11].includes(i);
    if(completed) assert.deepEqual(scene,final);
    draft.name='Autobuz - pasul '+(i+1);
    const page=await load(draft,read(stage));
    try {
      if(i===0) await page.locator('#stage').screenshot({path:path.join(directory,'scena-1.jpg'),quality:94});
      if(i===8) await page.locator('#stage').screenshot({path:path.join(directory,'import/dan.png')});
      await captureCode(page,scene,figure);
      await startRecording(page,draft.json);
      await page.locator('#go').click();
      await page.waitForFunction(()=>window.tutorialFrames.some(f=>f.running) && document.querySelector('#go.on'));
      const frames=await page.evaluate(()=>{window.tutorialRecording=false;return window.tutorialFrames;});
      const end=frames.at(-1);
      assert.deepEqual([end.p1_autobuz[0],...end.p1_ana,...(end.p1_dan||[])],expected[i],draft.name);
      if(completed) verifyBus(frames,stage);
      await page.locator('#stage').screenshot({path:path.join(directory,step.querySelector('figure:not(.code) img').getAttribute('src')),quality:94});
      console.log('OK',draft.name);
    } finally {await page.close();}
  }
  for(const key of ['rezerva-1','rezerva-2']) {
    const zip=read(key), project=decode(zip), page=await load(project,zip);
    try {
      for(const fig of doc.querySelectorAll(`figure[data-stage="${key}"]`)) await captureCode(page,project.json.page1,fig);
      await startRecording(page,project.json);
      await verifyMission(page,1,key);
      await page.locator('#stage').screenshot({path:path.join(shots,key+'.jpg'),quality:94});
      console.log('OK',key);
    } finally {await page.close();}
  }
  // Pause for the picture at the first school stop by ending this copy at red.
  const zip=read('puzzle'), stop=decode(zip);
  stop.json.page1.p1_autobuz.scripts[0].length=5;
  const page=await load(stop,zip);
  try {
    await page.locator('#go').click();
    await page.locator('#go.off').waitFor();
    await page.locator('#go.on').waitFor();
    await page.locator('#stage').screenshot({path:path.join(shots,'dan-coboara.jpg'),quality:94});
  } finally {await page.close();sheet.window.close();}
}

async function captureCourseScenes(browser) {
  const lessons = [
    ['stafeta','m1','m1-final.jpg'], ['muzeu','start','start.jpg'],
    ['autobuz','m3','m3_final.jpg'], ['spectacol','m3','m3_dir.jpg']
  ];
  for (const [index,[slug,key,photo]] of lessons.entries()) {
    const folder=path.resolve(root,'../../materiale',`Lectia_0${index+1}_ScratchJr`);
    const file=path.join(folder,'solutii_'+slug,key+'.sjr');
    const data=JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json']));
    const context=await browser.newContext({viewport:{width:1280,height:800}});
    try {
      const page=await context.newPage();
      await openProject(page,file,data.name);
      await page.locator('#backdrop.in').waitFor({state:'hidden'});
      if (index===0) {
        await page.locator('#go').click();
        await page.locator('#go.off').waitFor();
        await page.locator('#go.on').waitFor();
      } else if (index===2) {
        await page.locator('#p1_bus').click();
        await page.locator('#p2_bus:visible').waitFor();
        await page.waitForFunction(()=>getComputedStyle(document.getElementById('p2_mara')).opacity==='1' && document.querySelector('#go.on'));
      } else if (index===3) {
        const scene=data.json.page1;
        await page.locator('.spritethumb').nth(scene.sprites.indexOf('p1_dir')).click();
      }
      const destination=path.join(folder,'capturi_'+slug,photo);
      if (index===0) await page.locator('#stage').screenshot({path:destination,quality:92});
      else await page.screenshot({path:destination,quality:92});
      console.log('OK',photo);
    } finally {await context.close();}
  }
}

async function gridClip(page) {
  // Leave space for the numbered axes above the floating block palette.
  await page.addStyleTag({content:'#stageframe { top: -24px; }'});
  const {x,y,width,height} = await page.locator('#stage').boundingBox();
  const cell = width / 20;
  return {x:x-cell-6, y:y-2, width:width+cell+10, height:height+cell+8};
}

async function capturePlacements(browser, directory) {
  const sheet = new JSDOM(fs.readFileSync(path.join(directory, 'index.html'), 'utf8'));
  const projects = new Map();
  for (const link of sheet.window.document.querySelectorAll('.grid-picture')) {
    const section = link.closest('article');
    const model = section || sheet.window.document.querySelector('.sheet-step, .help, .bus-course #start');
    const file = path.join(directory, model.querySelector('a[download]').getAttribute('href'));
    if (!projects.has(file)) projects.set(file, []);
    projects.get(file).push({
      actor: link.dataset.actor,
      expected: link.parentNode.querySelector('.grid-position').textContent,
      output: path.join(directory, link.getAttribute('href'))
    });
  }
  sheet.window.close();
  for (const [file, entries] of projects) {
    const data = JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json']));
    const page = await browser.newPage({viewport:{width:1280,height:1000},deviceScaleFactor:2});
    try {
      await openProject(page, file, data.name);
      await page.locator('#backdrop.in').waitFor({state:'hidden'});
      const clip = await gridClip(page);
      let current = 1;
      for (const {actor, expected, output} of entries) {
        const number = Number(actor.match(/^p(\d+)_/)[1]);
        const scene = data.json[data.json.pages[number-1]];
        assert.ok(scene[actor], actor);
        if (current !== number) {
          await page.locator(`[id="pagethumb ${number}"]`).click();
          current = number;
        }
        const actors = scene.sprites.filter(id => scene[id].type === 'sprite');
        await page.locator('.spritethumb').nth(actors.indexOf(actor)).click({position:{x:24,y:24}});
        await page.locator('#grid').click();
        await page.waitForFunction(value => {
          const label = id => document.querySelector(id).textContent.trim();
          return 'coloana '+label('#xcursor')+', rândul '+label('#ycursor') === value;
        },expected,{timeout:3500});
        // Show the selected layer during placement, before the program hides it.
        // Only this disposable editor view changes, never the saved project.
        const preview = await page.addStyleTag({content:`#${actor} { opacity:1 !important; z-index:100 !important; }`});
        await page.locator('#'+actor).waitFor({state:'visible'});
        fs.mkdirSync(path.dirname(output), {recursive:true});
        await page.screenshot({path:output, quality:94, clip});
        await preview.evaluate(el => el.remove());
        await page.locator('#grid').click();
        console.log('OK', path.basename(output), expected);
      }
    } finally { await page.close(); }
  }
}

async function run(browser, dir, variant, gridOnly=false) {
  const directory=path.join(root,dir), number=parseInt(dir,10);
  const file=path.join(directory,(variant || 'solutie')+'.sjr');
  const data=JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json']));
  const context=await browser.newContext({viewport:{width:1280,height:gridOnly ? 1000 : 800},deviceScaleFactor:gridOnly ? 2 : 1});
  try {
    const page=await context.newPage();
    page.setDefaultTimeout(30000);
    await openProject(page,file,data.name);
    await page.locator('#'+data.json.page1.sprites[0]).waitFor();
    if(gridOnly) {
      const selected=variant ? 'p1_luca' : 'p1_taxi';
      await page.locator('.spritethumb').nth(data.json.page1.sprites.indexOf(selected)).click();
      await page.locator('#grid').click();
      const gridFile=variant ? 'grila-luca.png' : 'grila-pornire.png';
      await page.screenshot({path:path.join(directory,gridFile),clip:await gridClip(page)});
      return;
    }
    if(number===1) {
      await startRecording(page,data.json);
      await verifyMission(page,1,variant || 'solutie');
      console.log('OK',dir,variant || 'solutie');
      return;
    }
    const sheet = variant && new JSDOM(fs.readFileSync(path.join(directory,'index.html'),'utf8'));
    const resultFile = sheet && sheet.window.document.querySelector(`#${variant} img[data-result]`)?.getAttribute('src');
    try { await capture(page,data.json,directory,variant,sheet && sheet.window.document); }
    finally { if(sheet) sheet.window.close(); }
    if(variant || number===0) {
      await startRecording(page,data.json);
      await verifyMission(page,number,variant);
      const photo = number===0 && !variant ? 'mara-in-taxi.jpg' : resultFile;
      if(photo) await page.locator('#stage').screenshot({path:path.join(directory,photo),quality:92});
    } else await observe(page,data.json,number);
    console.log('OK',dir,variant || '');
  } finally {await context.close();}
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    if (process.argv.includes('--qr-rides')) {
      for (const [dir,lesson,files] of [
        ['00-cu-taxiul',0,['import/Taxi','import/Luca','solutie','jumatate','atelier','retur','puzzle','rezerva-1','rezerva-2']],
        ['01-drive-across-the-city',1,['solutie','atelier','ana','puzzle','rezerva-1','rezerva-2']],
        ['02-run-a-race',2,['import/Cursa','solutie','revansa','atelier','puzzle','rezerva-1','rezerva-2']]
      ]) {
        const selected = process.argv.slice(2).filter(n=>/^\d\d$/.test(n));
        if (selected.length && !selected.includes(dir.slice(0,2))) continue;
        for (const file of files) {
          const archive = path.join(root,dir,file+'.sjr');
          const project = JSON.parse(strFromU8(unzipSync(fs.readFileSync(archive))['project/data.json']));
          const page = await browser.newPage({viewport:{width:1280,height:800}});
          try {
            await openProject(page,archive,project.name);
            const scene = project.json.page1;
            for (const id of scene.sprites) await page.locator('#'+id).waitFor();
            await startRecording(page,project.json);
            if (file.startsWith('import/')) {
              const start = await page.evaluate(()=>window.tutorialFrames[0]);
              for (const id of scene.sprites) assert.deepEqual(start[id],[scene[id].homex,scene[id].homey,1]);
              if (file==='import/Luca') {
                await verifyMission(page,0,'start-luca');
                assert.deepEqual(await page.evaluate(()=>window.tutorialFrames.at(-1).p1_luca),[401,146,1]);
              }
            } else await verifyMission(page,lesson,file==='solutie' && !lesson ? null : file);
            console.log('OK',dir,file);
          } finally { await page.close(); }
        }
      }
      return;
    }
    if (process.argv.includes('--placement-grids')) {
      const lessons = Array.from({length:10}, (_,i) => path.resolve(root, '../../materiale',
        'Lectia_'+String(i+1).padStart(2,'0')+'_ScratchJr'));
      const tutorials = fs.readdirSync(root).filter(dir => /^0[1-9]-/.test(dir)).map(dir => path.join(root,dir));
      const selection = process.argv.slice(3);
      for (const directory of [...tutorials, ...lessons]) {
        if (selection.length && !selection.includes(path.basename(directory))) continue;
        console.log(path.basename(directory));
        try { await capturePlacements(browser, directory); }
        catch (error) { console.error(directory,error); process.exitCode = 1; }
      }
      return;
    }
    if(process.argv.includes('--check-positions')) {
      for (const [dir,file] of [['00-cu-taxiul','puzzle.sjr'],['01-drive-across-the-city','solutie.sjr']]) {
        const folder = path.join(root,dir);
        const sheet = new JSDOM(fs.readFileSync(path.join(folder,'index.html'),'utf8'));
        const project = JSON.parse(strFromU8(unzipSync(fs.readFileSync(path.join(folder,file)))['project/data.json']));
        const page = await browser.newPage({viewport:{width:1280,height:800}});
        try {
          await openProject(page,path.join(folder,file),project.name);
          const scene = project.json.page1;
          for (const [i,id] of scene.sprites.entries()) {
            const name = scene[id].name;
            const entry = [...sheet.window.document.querySelectorAll('.sizes li')].find(li=>li.firstChild.textContent===name+' — ');
            const expected = entry.querySelector('.grid-position').textContent;
            await page.locator('.spritethumb').nth(i).click({position:{x:24,y:24}});
            await page.locator('#grid').click();
            await page.waitForFunction(value => {
              const label = id => document.querySelector(id).textContent.trim();
              return 'coloana '+label('#xcursor')+', rândul '+label('#ycursor') === value;
            },expected,{timeout:5000});
            console.log(name,expected);
            await page.locator('#grid').click();
          }
        } finally {sheet.window.close(); await page.close();}
      }
      return;
    }
    if(process.argv.includes('--course-scenes')) {
      await captureCourseScenes(browser);
      return;
    }
    if(process.argv.includes('--gallery-sizes')) {
      await checkGallerySizes(browser);
      return;
    }
    if(process.argv.includes('--taxi-grids')) {
      for (const variant of [null,'puzzle']) await run(browser,'00-cu-taxiul',variant,true);
      return;
    }
    if(process.argv.includes('--bus-steps')) {
      await captureBusSteps(browser,path.join(root,'01-drive-across-the-city'));
      return;
    }
    const lessonIds=process.argv.slice(2).filter(n=>/^\d\d$/.test(n));
    const dirs=fs.readdirSync(root).filter(n=>/^\d\d-/.test(n) && (!lessonIds.length || lessonIds.includes(n.slice(0,2))));
    const stages=['atelier','puzzle','rezerva-1','rezerva-2'];
    const taxiStages=['jumatate','atelier','retur','puzzle','rezerva-1','rezerva-2'];
    const requested=[...taxiStages,'ana','revansa'].filter(key=>process.argv.includes(key));
    for (const dir of dirs) {
      const available=dir.startsWith('00-') ? taxiStages : dir.startsWith('01-') ? ['atelier','ana','puzzle','rezerva-1','rezerva-2'] : dir.startsWith('02-') ? ['revansa',...stages] : stages;
      const variants=requested.length ? requested.filter(key=>available.includes(key)) : (process.argv.includes('--all-stages') ? [null,...available] : process.argv.includes('--extras') ? available : [null]);
      for (const variant of variants) {
        try { await run(browser,dir,variant); }
        catch (error) { console.error(dir,variant,error); process.exitCode=1; }
      }
    }
  } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
