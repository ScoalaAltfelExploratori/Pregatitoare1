const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { unzipSync, strFromU8 } = require('fflate');
const { JSDOM } = require('jsdom');

test('Tutorial 1 links to a standalone, code-free bus scene for Android', () => {
  const dir = path.join(__dirname, '../scratchjr/Tutorials/01-drive-across-the-city');
  const tutorial = new JSDOM(fs.readFileSync(path.join(dir, 'index.html'), 'utf8'));
  const lesson = tutorial.window.document;
  assert.deepEqual([...lesson.querySelectorAll('a[href$=".sjr"]')].map(a => a.getAttribute('href')),
    ['import/Autobuz.sjr', 'import/Dan.sjr']);
  for (const [section, name] of [['.start', 'autobuz'], ['#dan .continuation', 'dan']]) {
    const card = lesson.querySelector(section);
    assert.match(card.querySelector('h2, h3').textContent, /Scanează codul QR/);
    assert.match(card.textContent, /Apasă direct pe cod/);
    assert.equal(card.querySelector('a.qr[download] img').getAttribute('src'), 'import/qr-' + name + '.png');
    assert.equal(card.querySelector('a.qr').textContent.trim(), '');
  }
  assert.equal(lesson.querySelectorAll('.guide li img').length, 4);
  const page = path.resolve(dir, 'import/index.html');
  const pilot = new JSDOM(fs.readFileSync(page, 'utf8'));
  const doc = pilot.window.document;
  assert.equal(doc.querySelectorAll('.guide li img').length, 4);
  for (const link of doc.querySelectorAll('img, a:not([href^="#"]), link')) {
    const ref = link.getAttribute('src') || link.getAttribute('href');
    assert.ok(fs.existsSync(path.resolve(path.dirname(page), ref.split('#')[0])), ref);
  }
  const downloads = doc.querySelectorAll('a[download]');
  assert.equal(downloads.length, 1);
  assert.ok(downloads[0].matches('.qr:has(img)'));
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
  const read = ref => JSON.parse(strFromU8(unzipSync(fs.readFileSync(path.join(dir,ref)))['project/data.json'])).json.page1;
  const ride = read('ana.sjr');
  const second = read(lesson.querySelector('#dan .qr').getAttribute('href'));
  assert.equal(lesson.querySelectorAll('.qr').length,2);
  assert.equal(lesson.querySelectorAll('.ride-step').length,12);
  assert.equal(lesson.querySelectorAll('.extra').length,2);
  assert.deepEqual(second.p1_dan.scripts,[]);
  for (const id of scene.sprites) {
    assert.deepEqual({...ride[id],scripts:[]},scene[id]);
    assert.deepEqual(second[id],ride[id]);
  }
  const puzzle = read('puzzle.sjr');
  assert.deepEqual(puzzle.p1_ana, ride.p1_ana);
  assert.deepEqual(puzzle.p1_autobuz.scripts[0].map(b=>b.slice(0,2)),[
    ['onflag','null'],['forward',6],['message','Orange'],['forward',4],['message','Red'],['forward',4],['message','Blue']
  ]);
  assert.deepEqual(puzzle.p1_dan.scripts[1].map(b=>b.slice(0,2)),[
    ['onmessage','Red'],['forward',4],['show','null'],['up',1]
  ]);
  for (const image of lesson.images) assert.ok(fs.existsSync(path.join(dir,image.src)), image.src);
  for (const fig of lesson.querySelectorAll('.code')) {
    const {stage,actor,strip,count} = fig.dataset;
    const script = read(stage+'.sjr')[actor].scripts[Number(strip)-1];
    assert.ok(script.length >= Number(count));
    if (!fig.closest('.ride-step')) assert.equal(script.length,Number(count));
  }
  tutorial.window.close();
  pilot.window.close();
});
