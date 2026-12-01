/* Run with Node, Playwright and Chrome installed. Uses the normal ScratchJr import and stage controls. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const lesson = path.resolve(__dirname, '..');
const out = path.join(lesson, 'capturi_laborator');
const manifest = JSON.parse(fs.readFileSync(path.join(lesson, 'curier.json'), 'utf8'));
const palette = ['Orange', 'Red', 'Yellow', 'Green', 'Blue', 'Purple'];

async function capturePrograms(page, project, actors) {
  for (const [actorIndex, actor] of actors.entries()) {
    if (!actor.scripts.length) continue;
    await page.locator('.spritethumb').nth(actorIndex).click();
    const blocks = page.locator('#p1_' + actor.id + '_scripts > div');
    const count = actor.scripts.reduce((n, s) => n + 1 + s.actions.length, 0);
    assert.equal(await blocks.count(), count);
    let offset = 0;
    for (const [scriptIndex, script] of actor.scripts.entries()) {
      const sequence = [script.trigger, ...script.actions];
      for (const [i, block] of sequence.entries()) {
        // On first import the port can draw an empty envelope. Reselect the existing
        // value through the dropdown so the illustrated solution shows the icon.
        if (!['message', 'onmessage', 'setspeed'].includes(block.block)) continue;
        const choice = block.block === 'setspeed' ? Number(block.value) : palette.indexOf(block.value);
        assert.ok(choice >= 0);
        await blocks.nth(offset + i).locator('canvas[width="48"][height="27"]').click({ force: true });
        await page.locator('.menustyle .ddchoice').nth(choice).click({ force: true });
      }
      const boxes = await blocks.evaluateAll((elements, [start, count]) =>
        elements.slice(start, start + count).map(el => el.getBoundingClientRect().toJSON()),
        [offset, sequence.length]);
      const x = Math.floor(Math.min(...boxes.map(b => b.left))) - 4;
      const y = Math.floor(Math.min(...boxes.map(b => b.top))) - 4;
      const width = Math.ceil(Math.max(...boxes.map(b => b.right))) - x + 4;
      const height = Math.ceil(Math.max(...boxes.map(b => b.bottom))) - y + 4;
      assert.ok(x >= 0 && y >= 536 && x + width <= 1280 && y + height <= 800);
      await page.screenshot({path: path.join(out, project.key + '-' + actor.id + '-' + scriptIndex + '.jpg'),
        quality: 92, clip: { x, y, width, height }});
      offset += sequence.length;
    }
  }
}

async function scenario(browser, project) {
  const context = await browser.newContext({viewport: {width: 1280, height: 800}});
  try {
    const page = await context.newPage();
    await page.goto('https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/home.html');
    const file = path.join(lesson, 'solutii_curier', project.file);
    const sha256 = crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
    assert.equal(sha256, project.sha256);
    const chooser = page.waitForEvent('filechooser');
    await page.getByText('Open', {exact: true}).click();
    await (await chooser).setFiles(file);
    await page.locator('h4').filter({hasText: project.name}).click();
    await page.locator('#p1_mara').waitFor();
    await page.waitForFunction(() => document.querySelector('#p1_mara canvas')?.width > 0);
    const actors = project.pages[0].sprites;
    const stage = page.locator('#stage');
    const captureStage = label => stage.screenshot({path: path.join(out, project.key + '-' + label + '.jpg'), quality: 92});
    await captureStage('scena');
    await capturePrograms(page, project, actors);
    await page.locator('.spritethumb').first().click();
    await page.locator('#p1_mara').click({position: {x: 90, y: 70}, force: true});
    const transportPhoto = async () => {
      if (!['m2', 'm3', 'creatie'].includes(project.key)) return;
      const part = project.key === 'm2' ? 'baterie' : 'camera';
      await page.waitForFunction(id => {
        const part = document.getElementById('p1_' + id);
        const center = new DOMMatrix(getComputedStyle(part).transform).e + 20;
        return center >= 205 && center < 290;
      }, part);
      await captureStage('transport');
    };
    const [frames] = await Promise.all([page.evaluate(async ({actors, key}) => {
      const result = [];
      let active = false;
      for (let i = 0; i < 600; i++) {
        const a = {};
        for (const actor of actors) {
          const element = document.getElementById('p1_' + actor.id);
          const css = getComputedStyle(element);
          const m = new DOMMatrix(css.transform);
          a[element.id] = {x: Math.round(m.e + actor.size[0] / 2),
            y: Math.round(m.f + actor.size[1] / 2), opacity: Number(css.opacity)};
        }
        const go = document.querySelector('#go').className;
        active ||= go === 'go off';
        const text = document.body.innerText;
        const speech = text.includes('Pot testa roverul!') || text.includes('Am bateria!');
        result.push({t: Date.now(), a, go, page: 'page1', speech});
        if ((active && go === 'go on') || (key === 'start' && i >= 14)) break;
        await new Promise(resolve => setTimeout(resolve, 45));
      }
      return result;
    }, {actors, key: project.key}), transportPhoto()]);
    assert.equal(frames.at(-1).go, 'go on');
    await captureStage('final');
    fs.writeFileSync(path.join(out, project.key + '.json'), JSON.stringify({key: project.key, sha256, frames}));
    console.log(project.key, frames.length, 'frames');
  } finally {
    await context.close();
  }
}

(async () => {
  fs.mkdirSync(out, {recursive: true});
  const browser = await chromium.launch({channel: 'chrome', headless: true});
  try {
    for (let i = 0; i < manifest.projects.length; i += 2) {
      await Promise.all(manifest.projects.slice(i, i + 2).map(p => scenario(browser, p)));
    }
  } finally {
    await browser.close();
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
