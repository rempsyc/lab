const { chromium } = require('playwright');
const assert = require('node:assert/strict');

async function check() {
  const integrated = process.argv.includes('--integrated');
  const split = integrated || process.argv.includes('--split-preview');
  const origin = process.env.MANUAL_ORIGIN || 'http://127.0.0.1:' + (split && !integrated ? 8769 : 8765);
  const browser = await chromium.launch(process.env.CI ? {} : {channel: 'chrome'});
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(12000);
    await page.route('**/*', route => route.request().url().startsWith(origin + '/') ?
      route.continue() : route.abort());
    const pdfs = new Set();
    const editions = [['/manual/', 'workload', 'sage-en'], ['/fr/manuel/', 'charge', 'sage-fr']];
    if (split) editions.push(['/primer/', 'empathy', 'primer-en'], ['/fr/precis/', 'empathie', 'primer-fr']);
    for (const [route, query, stem] of editions) {
      const primer = stem.startsWith('primer-');
      if (integrated) {
        const fr = route.startsWith('/fr/');
        await page.goto(origin + (fr ? '/fr/' : '/'));
        if (primer) {
          assert.equal(await page.locator('a.nav-link[href="' + route + '"]').count(), 0);
          await page.goto(origin + (fr ? '/fr/recherche/' : '/research/'));
          const links = page.locator('main a[href^="' + route + '"]');
          assert.equal(await links.count(), 4);
          assert.equal(await page.locator('main a[href*="/concepts/"]').count(), 0);
          assert.ok(await links.first().evaluate(a => a.closest('p').previousElementSibling.matches('h2')));
          for (const href of await links.evaluateAll(as => as.map(a => a.href))) {
            assert.equal((await page.request.get(href)).status(), 200);
          }
        }
        const entry = page.locator((primer ? 'main a' : 'a.nav-link') + '[href="' + route + '"]').first();
        const [book] = await Promise.all([page.waitForEvent('popup'), entry.click()]);
        await book.waitForURL(origin + route);
        await book.close();
        assert.ok(await page.locator('a[href="https://github.com/rempsyc/lab"]').first()
          .evaluate(a => a.target === '_blank' && a.relList.contains('noopener')));
        const former = fr ? '/fr/manuel/' : '/manual/';
        const oldChapter = primer ? (fr ? 'concepts/altruisme' : 'concepts/altruism')
                                  : (fr ? 'philosophie-labo' : 'lab-philosophy');
        const suffix = '?from=bookmark#quarto-document-content';
        await page.goto(origin + (fr ? '/fr/' : '/') + oldChapter + '/' + suffix);
        await page.waitForURL(origin + route + oldChapter.split('/').pop() + '.html' + suffix);
        await page.goto(origin + (primer ? former + 'concepts.html' : fr ? '/fr/guide-labo/' : '/lab-manual/'));
        await page.waitForURL(origin + route);
        if (primer) {
          const bookmark = (fr ? 'altruisme' : 'altruism') + '.html#quarto-document-content';
          await page.goto(origin + former + bookmark);
          await page.waitForURL(origin + route + bookmark);
          await page.goto(origin + route);
        } else {
          const archived = await page.request.get(origin + '/downloads/sage-lab-manual-' + (fr ? 'fr' : 'en') + '.pdf');
          assert.equal((await archived.body()).subarray(0, 5).toString(), '%PDF-');
        }
      } else {
        await page.goto(origin + route);
      }
      assert.equal(await page.locator('main section.level2').count(), 0);
      const reading = page.locator('main p a');
      assert.equal(await reading.count(), split ? (primer ? 1 : 2) : 0);
      if (split && !primer) {
        assert.equal(await reading.last().evaluate(a => a.href), origin + (route.startsWith('/fr/') ? '/fr/precis/' : '/primer/'));
        assert.equal(await reading.last().getAttribute('target'), '_blank');
        assert.ok(await reading.last().evaluate(a => !!(a.compareDocumentPosition(document.querySelector('.actions')) & Node.DOCUMENT_POSITION_FOLLOWING)));
      }
      assert.ok(await page.locator('#sec-manual > p').count() >= 3);
      const chapters = await page.locator('a.sidebar-link:has(.chapter-title)').evaluateAll(as => as.map(a => a.href));
      assert.equal(chapters.length, primer ? 8 : split ? 18 : 27);
      const references = origin + route + 'references.html';
      assert.equal(await page.locator('a.sidebar-link[href$="references.html"]').count(), 1);
      if (split) {
        assert.notEqual(await reading.first().getAttribute('target'), '_blank');
        await reading.first().click();
        assert.equal(page.url().split('#')[0], chapters[0]);
      }
      let checkedCitation = false;
      for (const url of [origin + route, ...chapters, references]) {
        await page.setViewportSize({width: 1340, height: 870});
        assert.equal((await page.goto(url)).status(), 200);
        if (integrated) assert.equal(await page.locator('main[data-pagefind-body]').count(), 1, url);
        assert.equal(await page.locator('main h1:visible').count(), 1, url);
        if (url === references) {
          assert.ok(checkedCitation && await page.locator('#refs .csl-entry').count() > 0);
        } else if (!checkedCitation && await page.locator('main .citation a').count()) {
          const citation = page.locator('main .citation a').first();
          const href = await citation.evaluate(a => a.href);
          assert.ok(href.startsWith(references + '#ref-'), href);
          await citation.click();
          await page.waitForURL(href);
          assert.equal(await page.locator('#refs .csl-entry:target').count(), 1);
          await page.goto(url);
          checkedCitation = true;
        }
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
        assert.deepEqual(downloads, [origin + route + stem + '.pdf']);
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
      if (!primer) {
        if (await toggle.getAttribute('aria-expanded') === 'false') {
          await toggle.click();
          await page.locator('#quarto-sidebar-section-1.show').waitFor();
        }
        await toggle.click();
        await page.locator('#quarto-sidebar-section-1').waitFor({state: 'hidden'});
      }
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
    assert.equal(pdfs.size, editions.length);
  } finally {
    await browser.close();
  }
}
check().catch(error => { console.error(error); process.exitCode = 1; });
