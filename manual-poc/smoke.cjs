const { chromium } = require('playwright');
const assert = require('node:assert/strict');

async function check() {
  const origin = process.env.MANUAL_ORIGIN || 'http://127.0.0.1:8765';
  const integrated = process.argv.includes('--integrated');
  const browser = await chromium.launch(process.env.CI ? {} : {channel: 'chrome'});
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(12000);
    await page.route('**/*', route => route.request().url().startsWith(origin + '/') ?
      route.continue() : route.abort());
    const pdfs = new Set();
    for (const [route, query] of [['/manual/', 'workload'], ['/fr/manuel/', 'charge']]) {
      if (integrated) {
        const fr = route.startsWith('/fr/');
        await page.goto(origin + (fr ? '/fr/' : '/'));
        const menu = page.locator('a.nav-link').filter({hasText: fr ? 'Guide du labo' : 'Lab Manual'}).first();
        const [book] = await Promise.all([page.waitForEvent('popup'), menu.click()]);
        await book.waitForURL(origin + route);
        await book.close();
        assert.ok(await page.locator('a[href="https://github.com/rempsyc/lab"]').first()
          .evaluate(a => a.target === '_blank' && a.relList.contains('noopener')));
        await page.goto(origin + (fr ? '/fr/guide-labo/' : '/lab-manual/'));
        await page.waitForURL(origin + route);
        const archived = await page.request.get(origin + '/downloads/sage-lab-manual-' + (fr ? 'fr' : 'en') + '.pdf');
        assert.equal((await archived.body()).subarray(0, 5).toString(), '%PDF-');
      } else {
        await page.goto(origin + route);
      }
      const chapters = await page.locator('main section.level2 p strong a').evaluateAll(as => as.map(a => a.href));
      assert.equal(chapters.length, 27);
      for (const url of [origin + route, ...chapters]) {
        await page.setViewportSize({width: 1340, height: 870});
        assert.equal((await page.goto(url)).status(), 200);
        assert.equal(await page.locator('main h1:visible').count(), 1);
        assert.ok(await page.locator('img').evaluateAll(imgs => imgs.every(i =>
          i.src === 'https://www.computerhope.com/issues/pictures/fingers.jpg' || i.naturalWidth > 0)), url);
        if (await page.locator('main h2').count()) assert.ok(await page.locator('#TOC a').count(), url);
        if (/lab-philosophy|philosophie-labo/.test(url)) {
          assert.ok(await page.locator('main p a[href^="https://"]:not([href*="labosage.com"])').first()
            .evaluate(a => a.target === '_blank' && a.relList.contains('noopener')));
          assert.notEqual(await page.locator('.actions [hreflang]').getAttribute('target'), '_blank');
          const gap = await page.locator('main ul > li + li').first().evaluate(item =>
            item.getBoundingClientRect().top - item.previousElementSibling.getBoundingClientRect().bottom);
          assert.ok(gap >= 10, 'Body list items should have visible spacing');
        }
        if (url.endsWith('/candidatures-dpsy.html')) {
          const links = await page.locator('main li label a').evaluateAll(as => as.map(a => a.href));
          for (const slug of ['philosophie-labo', 'capacite-encadrement', 'choisir-projet-etudiant', 'competences-recherche']) {
            assert.ok(links.includes(origin + route + slug + '.html'), slug);
          }
        }
        if (/ra-onboarding|accueil-auxiliaires/.test(url)) {
          const boxes = page.locator('main input[type=checkbox]');
          assert.equal(await boxes.count(), 11);
          await boxes.first().check();
          assert.ok(await boxes.first().isChecked());
        }
        const downloads = await page.locator('.actions [download]').evaluateAll(as => as.map(a => a.href));
        assert.deepEqual(downloads, [origin + route + (route === '/manual/' ? 'sage-en.pdf' : 'sage-fr.pdf')]);
        for (const href of downloads) {
          if (pdfs.has(href)) continue;
          const response = await page.request.get(href);
          assert.equal((await response.body()).subarray(0, 5).toString(), '%PDF-');
          pdfs.add(href);
        }
        await page.setViewportSize({width: 390, height: 844});
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390, url);
        await page.locator('.actions [hreflang]').click();
        assert.ok(!page.url().startsWith(origin + route));
        await page.locator('.actions [hreflang]').click();
        assert.equal(page.url().replace(/index\.html$/, ''), url);
      }
      await page.setViewportSize({width: 1340, height: 870});
      await page.goto(origin + route);
      const toggle = page.locator('.sidebar-item-toggle').first();
      if (await toggle.getAttribute('aria-expanded') === 'false') {
        await toggle.click();
        await page.locator('#quarto-sidebar-section-1.show').waitFor();
      }
      await toggle.click();
      await page.locator('#quarto-sidebar-section-1').waitFor({state: 'hidden'});
      await page.locator('.nav-page-next a').click();
      assert.equal(page.url(), chapters[0]);
      await page.locator('.nav-page-previous a').click();
      await page.locator('.quarto-color-scheme-toggle:visible').first().click();
      await page.locator('body.quarto-dark').waitFor();
      await page.locator('.quarto-color-scheme-toggle:visible').first().click();
      await page.locator('#quarto-search input').fill(query);
      await page.locator('.aa-Item').first().waitFor();
      console.log(route, 'passed');
    }
    assert.equal(pdfs.size, 2);
  } finally {
    await browser.close();
  }
}
check().catch(error => { console.error(error); process.exitCode = 1; });
