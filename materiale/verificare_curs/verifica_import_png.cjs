// Run with Node, Playwright, jsdom and Chrome installed. Pass lesson numbers to select a subset.
const { chromium } = require('playwright');
const { JSDOM } = require('jsdom');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const downloads = path.resolve(__dirname, '../../scratchjr/resurse');

async function addToStage(page, asset) {
    if (asset.background) {
        await page.locator('#setbkg').click();
    } else {
        await page.locator('.addsprite').click({ position: { x: 30, y: 20 } });
    }
    const choices = page.locator('#libframe .assetbox');
    const before = await choices.evaluateAll(nodes => nodes.map(node => node.id));
    const [chooser] = await Promise.all([
        page.waitForEvent('filechooser'),
        page.locator('#library_importme').click()
    ]);
    await chooser.setFiles(asset.file);
    const thumbnailId = await page.waitForFunction(ids => {
        return Array.from(document.querySelectorAll('#libframe .assetbox')).find(node => !ids.includes(node.id))?.id;
    }, before);
    const thumbnail = page.locator('.assetbox[id=' + JSON.stringify(await thumbnailId.jsonValue()) + ']');
    const displayName = await thumbnail.evaluate(node => node.fieldname);
    await thumbnail.locator('img').evaluate(image => image.decode());
    await thumbnail.click();
    await page.locator('#okbut').click();
    await page.locator('#library_importme').waitFor({ state: 'hidden' });
    return asset.background ? '#stage [id^="page"] > div:first-child img'
        : '#stage [id=' + JSON.stringify(displayName + ' 1') + '] > :last-child';
}

async function checkStageImage(page, asset) {
    const source = 'data:image/png;base64,' + (await fs.readFile(asset.file)).toString('base64');
    const shown = page.locator(asset.selector);
    await shown.waitFor({ state: 'visible' });
    const check = await shown.evaluate(async (image, uri) => {
        const original = new Image();
        original.src = uri;
        await original.decode();
        if (image instanceof HTMLImageElement) await image.decode();
        const canvas = document.createElement('canvas');
        canvas.width = original.width;
        canvas.height = original.height;
        const ctx = canvas.getContext('2d', { willReadFrequently: true });
        function pixels(input) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(input, 0, 0, canvas.width, canvas.height);
            return ctx.getImageData(0, 0, canvas.width, canvas.height).data;
        }
        const actual = pixels(image), expected = pixels(original);
        let ink = 0, error = 0;
        for (let i = 0; i < actual.length; i += 4) {
            if (actual[i + 3] > 0) ink++;
            for (let c = 0; c < 3; c++) {
                error += Math.abs(actual[i + c] * actual[i + 3] - expected[i + c] * expected[i + 3]) / 255;
            }
            error += Math.abs(actual[i + 3] - expected[i + 3]);
        }
        const hash = await crypto.subtle.digest('SHA-256', actual);
        return { ink, meanError: error / actual.length, hash: Array.from(new Uint8Array(hash)) };
    }, source);
    assert.ok(check.ink > 0 && check.meanError < 5, asset.file + ' differs from the PNG on stage');
    return check.hash;
}

async function checkLesson(browser, n) {
    const folder = path.join(downloads, 'lectia-' + String(n).padStart(2, '0') + '-png');
    const dom = new JSDOM(await fs.readFile(path.join(folder, 'index.html'), 'utf8'));
    const assets = Array.from(dom.window.document.querySelectorAll('.assets a[download]'), link => ({
        file: path.join(folder, link.getAttribute('href')), background: !!link.closest('.decor')
    }));
    dom.window.close();
    assert.equal(assets.filter(asset => asset.background).length, 1);
    assert.ok(assets.length > 1);
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    try {
        const page = await context.newPage();
        await page.goto('https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/index.html');
        await page.locator('#usageNoanswer.show, #startcode.show').first().waitFor();
        if (await page.locator('#usageNoanswer.show').count()) await page.locator('#usageNoanswer').click();
        await page.locator('#startcode').click();
        await page.locator('#newproject').click();
        for (const asset of assets) {
            asset.selector = await addToStage(page, asset);
            asset.hash = await checkStageImage(page, asset);
        }
        await page.locator('#flip').click();
        const project = page.locator('h4').filter({ hasText: /Project/ });
        await project.waitFor();
        await page.reload();
        await project.click();
        for (const asset of assets) {
            assert.deepEqual(await checkStageImage(page, asset), asset.hash, asset.file + ' after reopening');
        }
        console.log('L' + n + ': ' + assets.length + ' PNGs imported, saved and matched after reopening.');
    } finally {
        await context.close();
    }
}

(async () => {
    const lessons = process.argv.length > 2 ? process.argv.slice(2).map(Number) : [5, 6, 7, 8, 9, 10];
    const browser = await chromium.launch({ channel: 'chrome', headless: true });
    try {
        for (const n of lessons) await checkLesson(browser, n);
    } finally {
        await browser.close();
    }
})().catch(error => { console.error(error); process.exitCode = 1; });
