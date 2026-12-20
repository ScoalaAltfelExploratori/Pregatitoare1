const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { unzipSync, strFromU8 } = require('fflate');
const { JSDOM } = require('jsdom');

const root = path.resolve(__dirname, '../scratchjr/Tutorials');
function checkGrid(entry, dir, stage, id) {
  const link = entry.querySelector('a.grid-picture');
  const file = 'grile/' + stage + '-' + id + '.jpg';
  assert.equal(link.dataset.actor, id);
  assert.equal(link.getAttribute('href'), file);
  assert.equal(link.querySelector('img').getAttribute('src'), file);
  assert.ok(fs.existsSync(path.join(dir, file)), file);
}

for (const name of fs.readdirSync(root).filter(name => /^\d\d-/.test(name))) {
  test(name + ' shows the gallery size when each character is introduced', () => {
    const dir = path.join(root, name);
    const dom = new JSDOM(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'));
    const seen = new Set();
    const stages = ['solutie', 'jumatate', 'atelier', 'retur', 'ana', 'puzzle', 'rezerva-1', 'rezerva-2'];
    for (const stage of stages) {
      const file = path.join(dir, stage + '.sjr');
      if (!fs.existsSync(file)) continue;
      const bytes = unzipSync(fs.readFileSync(file))['project/data.json'];
      const project = JSON.parse(strFromU8(bytes)).json;
      const section = dom.window.document.querySelector(stage === 'solutie' ? '.work' :
        name.startsWith('01-') && stage === 'puzzle' ? '#dan' : '#' + stage);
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
          if (!name.startsWith('00-')) checkGrid(entry, dir, stage, id);
          const col = Math.round((sprite.homex + 12) / 24);
          const row = 15 - Math.round((sprite.homey - 12) / 24);
          assert.equal(entry.querySelector('.grid-position').textContent, `coloana ${col}, rândul ${row}`);
          if (/^0[012]-/.test(name)) {
            const file = name.startsWith('02-') ? 'Cursa.sjr' : name.startsWith('00-') ? (id === 'p1_luca' ? 'Luca.sjr' : 'Taxi.sjr')
              : (id === 'p1_dan' ? 'Dan.sjr' : 'Autobuz.sjr');
            const prepared = unzipSync(fs.readFileSync(path.join(dir, 'import', file)));
            const model = JSON.parse(strFromU8(prepared['project/data.json'])).json.page1[id];
            assert.deepEqual([sprite.homex,sprite.homey,sprite.scale],[model.homex,model.homey,model.scale]);
            assert.equal(entry.querySelector('b'), null);
            continue;
          }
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

const materials = path.resolve(root, '../../materiale');
const lessons = JSON.parse(fs.readFileSync(path.join(materials, 'fise_elev.json'), 'utf8'));
for (const lesson of lessons) {
  test('course lesson ' + lesson.number + ' gives the saved grid cell for new and repositioned sprites', () => {
    const dir = path.join(materials, 'Lectia_' + String(lesson.number).padStart(2, '0') + '_ScratchJr');
    const dom = new JSDOM(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'));
    const previous = new Map();
    for (const step of lesson.steps) {
      const file = path.join(dir, 'solutii_' + lesson.project, step.key + '.sjr');
      const data = JSON.parse(strFromU8(unzipSync(fs.readFileSync(file))['project/data.json'])).json;
      const scope = step.key === 'm1' ? '.sheet-steps > .sizes' : '#' + step.key + ' .sizes';
      const entries = [...dom.window.document.querySelectorAll(scope + ' li')].map(li => [
        li.firstChild.textContent.replace(/ — $/, ''), li.querySelector('.grid-position').textContent
      ]);
      const expected = [];
      for (const [index,pid] of data.pages.entries()) {
        const scene = data[pid];
        for (const id of scene.sprites) {
          const sprite = scene[id];
          if (sprite.type !== 'sprite' || (!sprite.shown && !sprite.scripts.length)) continue;
          const page = lesson.number === 6 && ['m2','m3'].includes(step.key) ? 2 : index+1;
          const key = [page, scene.md5, id.replace(/^p\d+_/, '')].join('/');
          const col = Math.round((sprite.homex+12)/24);
          const row = 15-Math.round((sprite.homey-12)/24);
          const position = `coloana ${col}, rândul ${row}`;
          if (previous.get(key) === position) continue;
          previous.set(key,position);
          const names = lesson.number === 1 ? {A:'Iepurele A',B:'Câinele B',C:'Iepurele C'} : {};
          const entry = dom.window.document.querySelector(`${scope} a[href="grile/${step.key}-${id}.jpg"]`).parentElement;
          checkGrid(entry, dir, step.key, id);
          assert.equal(entry.querySelector('.grid-position').textContent, position);
          expected.push([names[sprite.name] || sprite.name,position]);
        }
      }
      assert.deepEqual(entries.sort(),expected.sort(),step.key);
    }
    dom.window.close();
  });
}
