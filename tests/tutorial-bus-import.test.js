const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { unzipSync, strFromU8 } = require('fflate');
const { JSDOM } = require('jsdom');

test('Tutorial 1 links to a standalone, code-free bus scene for Android', () => {
  const dir = path.join(__dirname, '../scratchjr/Tutorials/01-drive-across-the-city');
  const tutorial = new JSDOM(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'));
  const href = tutorial.window.document.querySelector('.bus-import a').getAttribute('href');
  const page = path.resolve(dir, href);
  const pilot = new JSDOM(fs.readFileSync(page, 'utf8'));
  const doc = pilot.window.document;
  assert.equal(doc.querySelectorAll('.guide li img').length, 4);
  for (const link of doc.querySelectorAll('img, a:not([href^="#"]), link')) {
    const ref = link.getAttribute('src') || link.getAttribute('href');
    assert.ok(fs.existsSync(path.resolve(path.dirname(page), ref)), ref);
  }
  const downloads = doc.querySelectorAll('a[download]');
  assert.equal(downloads.length, 1);
  const file = downloads[0].getAttribute('href');
  assert.equal(file, 'Autobuz.sjr');
  const zip = unzipSync(fs.readFileSync(path.resolve(path.dirname(page), file)));
  const project = JSON.parse(strFromU8(zip['project/data.json']));
  assert.ok(zip['project/thumbnails/' + project.thumbnail.md5]);
  assert.ok(doc.body.textContent.includes(project.name));
  assert.deepEqual(project.json.pages, ['page1']);
  const scene = project.json.page1;
  assert.equal(scene.md5, 'City.svg');
  assert.deepEqual(scene.sprites.map(id => scene[id].md5).sort(), ['Bus.svg','Girl1.svg','School.svg']);
  for (const id of scene.sprites) {
    assert.deepEqual(scene[id].scripts, []);
    assert.equal(scene[id].scale, scene[id].homescale);
  }
  assert.equal(scene.p1_autobuz.homex + 14 * 24, 396);
  assert.equal(scene.p1_ana.homex - scene.p1_autobuz.homex, 7 * 24); // door is one square ahead
  tutorial.window.close();
  pilot.window.close();
});
