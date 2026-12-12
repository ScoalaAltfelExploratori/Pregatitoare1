const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { unzipSync, strFromU8 } = require('fflate');
const { JSDOM } = require('jsdom');

const root = path.resolve(__dirname, '../scratchjr/Tutorials');
for (const name of fs.readdirSync(root).filter(name => /^\d\d-/.test(name))) {
  test(name + ' shows the gallery size when each character is introduced', () => {
    const dir = path.join(root, name);
    const dom = new JSDOM(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'));
    const seen = new Set();
    const stages = ['solutie', 'jumatate', 'atelier', 'retur', 'puzzle', 'rezerva-1', 'rezerva-2'];
    for (const stage of stages) {
      const file = path.join(dir, stage + '.sjr');
      if (!fs.existsSync(file)) continue;
      const bytes = unzipSync(fs.readFileSync(file))['project/data.json'];
      const project = JSON.parse(strFromU8(bytes)).json;
      const section = dom.window.document.querySelector(stage === 'solutie' ? '.work' : '#' + stage);
      const entries = [...section.querySelectorAll('ul.sizes > li')];
      for (const pid of project.pages) {
        const scene = project[pid];
        for (const id of scene.sprites) {
          const sprite = scene[id];
          assert.equal(sprite.defaultScale, 0.5);
          assert.equal(sprite.scale, sprite.homescale);
          if (seen.has(id)) continue;
          seen.add(id);
          const entry = entries.find(li => li.textContent.split(' — ')[0].split(', ').includes(sprite.name));
          assert.ok(entry, stage + ': ' + sprite.name);
          const steps = Math.round((0.5 - sprite.scale) * 20);
          assert.equal((10 - steps) / 20, sprite.scale);
          const instruction = steps === 0 ? '0 micșorări' :
            (steps > 0 ? 'Micșorează ' : 'Mărește ') + Math.abs(steps);
          assert.equal(entry.querySelector('b').textContent, instruction);
          if (steps) {
            const image = entry.querySelector('img').getAttribute('src');
            assert.equal(path.basename(image), (steps > 0 ? 'shrink-' : 'grow-') + Math.abs(steps) + '.png');
            assert.ok(fs.existsSync(path.resolve(dir, image)));
          }
        }
      }
    }
    dom.window.close();
  });
}
