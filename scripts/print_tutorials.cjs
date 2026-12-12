// Print the pupil-facing website steps, including the gallery block captures.
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function build() {
  const root = path.resolve(__dirname, '../scratchjr/Tutorials');
  const browser = await chromium.launch({channel: 'msedge'});
  try {
    const page = await browser.newPage();
    await page.emulateMedia({media: 'print'});
    for (const dir of fs.readdirSync(root).filter(name => /^\d\d-/.test(name))) {
      await page.goto(pathToFileURL(path.join(root, dir, 'index.html')).href);
      await page.evaluate(async () => {
        document.querySelectorAll('.schedule, .turn, .bar, .jump, .skip, a[download]').forEach(el => el.remove());
        document.querySelectorAll('details').forEach(el => { el.open = true; });
        for (const mission of document.querySelectorAll('article.mission')) {
          const intro = document.createElement('div');
          intro.className = 'mission-intro';
          const heading = mission.querySelector('h3');
          const action = heading.nextElementSibling;
          const sizes = action.nextElementSibling;
          heading.before(intro);
          intro.append(heading, action);
          if (sizes?.matches('.sizes')) intro.append(sizes);
        }
        document.querySelectorAll('a[href]:not(footer a)').forEach(link => link.replaceWith(...link.childNodes));
        for (const image of document.images) image.loading = 'eager';
        await Promise.all([...document.images].map(image => image.decode()));
        await document.fonts.ready;
      });
      await page.pdf({path:path.join(root, dir, 'Fisa_tutorial_'+dir.slice(0,2)+'.pdf'),
        format:'A4', printBackground:true, preferCSSPageSize:true, displayHeaderFooter:true,
        headerTemplate:'<span></span>',footerTemplate:'<div style="width:100%;text-align:right;padding-right:14mm;font:9px Arial;color:#344e49"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});
    }
  } finally { await browser.close(); }
}
build().catch(error => { console.error(error); process.exitCode = 1; });
