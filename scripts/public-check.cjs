const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
(async () => {
  const base = new URL(process.env.PORTFOLIO_URL);
  assert.equal(base.protocol, 'https:');
  assert.equal(base.hostname, 'viniciuscribeiro.github.io');
  const browser = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
  try {
    const page = await browser.newPage();
    // Newly created files can reach the Pages CDN after the deployment completes.
    for (let attempt = 1; ; attempt++) {
      try {
        for (const file of ['index.html','en.html','stream.html','refactor.html','store.html','orm.html','mesh.html','agents.html','knowledge.html','audit.html','fraud.html','market.html','vision.html']) {
          const response = await page.goto(new URL(file,base).href);
          assert.equal(response.status(),200);
          const resources=await page.locator('script[src]').evaluateAll(tags=>tags.map(t=>t.getAttribute('src')));
          assert.ok(resources.some(src=>/^site\.[a-f0-9]{12}\.js$/.test(src)));
          if (file==='index.html') await page.locator('#repo-summary:not(:empty)').waitFor({timeout:8000});
          else if (file==='en.html') assert.equal(await page.locator('html').getAttribute('lang'),'en');
          else {
            await page.locator('dialog[open]').waitFor({timeout:8000});
            await page.locator('#steps button').last().click();
            assert.match(await page.locator('#explain').innerText(),/\d+ \/ \d+/);
          }
          console.log('PUBLIC OK '+file);
        }
        break;
      } catch (error) {
        if (attempt===6) throw error;
        await new Promise(resolve=>setTimeout(resolve,10000));
      }
    }
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1;});
