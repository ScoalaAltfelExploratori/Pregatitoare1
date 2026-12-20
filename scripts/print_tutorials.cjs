// Print the pupil-facing website steps, including the gallery block captures.
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function build() {
  const lesson = process.argv[2] === '--lesson' ? process.argv[3].padStart(2, '0') : null;
  const root = path.resolve(__dirname, lesson ? '../materiale' : '../scratchjr/Tutorials');
  const folders = lesson ? ['Lectia_' + lesson + '_ScratchJr'] : fs.readdirSync(root)
    .filter(name => /^\d\d-/.test(name) && (!process.argv.includes('--bus') || name.startsWith('01-'))
      && (!process.argv.includes('--race') || name.startsWith('02-'))
      && (!process.argv.includes('--rides') || /^0[012]-/.test(name)));
  const browser = await chromium.launch({channel: 'msedge'});
  try {
    const page = await browser.newPage();
    await page.emulateMedia({media: 'print'});
    for (const dir of folders) {
      await page.goto(pathToFileURL(path.join(root, dir, 'index.html')).href);
      if (lesson) await page.setContent(fs.readFileSync(0, 'utf8'));
      await page.evaluate(async (dir) => {
        // The QR itself is also the link on the tablet reading the PDF.
        const published = 'https://scoalaaltfelexploratori.github.io/Pregatitoare1/scratchjr/Tutorials/'+dir+'/';
        for (const qr of document.querySelectorAll('a.qr[download]')) {
          qr.href = new URL(qr.getAttribute('href'), published).href;
          qr.removeAttribute('download');
        }
        document.querySelectorAll('.turn, .bar, .jump, .skip, a[download], .site-navigation, .skip-link, .sheet-links, .lesson-pager, .action').forEach(el => el.remove());
        // A character's name and its programs belong together across page breaks.
        for (const heading of document.querySelectorAll('.block-examples > :is(h3, h4)')) {
          if (!heading.nextElementSibling?.matches('figure, p')) continue;
          const group = document.createElement('section');
          group.className = 'character-programs';
          heading.before(group);
          group.append(heading);
          while (group.nextElementSibling?.matches('figure, p')) group.append(group.nextElementSibling);
        }
        // Keep the last instruction or credit with the final example.
        const lastProgram = document.querySelector('.sheet-step:last-of-type .character-programs:last-child');
        if (lastProgram) lastProgram.append(document.querySelector('.sheet-steps > p:last-child'));
        const finalTask = document.querySelector('.workshop > article.mission:last-child');
        if (finalTask && !document.querySelector('.answers')) finalTask.append(document.querySelector('footer'));
        for (const mission of document.querySelectorAll('article.mission')) {
          const intro = document.createElement('div');
          intro.className = 'mission-intro';
          const heading = mission.querySelector('h3');
          const action = heading.nextElementSibling;
          heading.before(intro);
          intro.append(heading, action);
          while (intro.nextElementSibling?.matches('h4, .sizes')) intro.append(intro.nextElementSibling);
        }
        document.querySelectorAll('.grid-picture, :is(.bus-course,.taxi-course,.race-course) a:not(.qr):has(img)').forEach(link => link.removeAttribute('href'));
        document.querySelectorAll('a[href]:not(footer a, .qr)').forEach(link => link.replaceWith(...link.childNodes));
        for (const image of document.images) image.loading = 'eager';
        await Promise.all([...document.images].map(image => image.decode()));
        await document.fonts.ready;
      }, dir);
      const file = lesson ? 'Fisa_elev_Lectia_' + lesson + '.pdf' : 'Fisa_tutorial_' + dir.slice(0,2) + '.pdf';
      await page.pdf({path:path.join(root, dir, file), outline:true, tagged:true,
        format:'A4', printBackground:true, preferCSSPageSize:true, displayHeaderFooter:true,
        headerTemplate:'<span></span>',footerTemplate:'<div style="width:100%;text-align:right;padding-right:14mm;font:9px Arial;color:#344e49"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});
    }
  } finally { await browser.close(); }
}
build().catch(error => { console.error(error); process.exitCode = 1; });
