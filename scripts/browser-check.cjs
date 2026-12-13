const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require('playwright-core');
(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROME_BIN || '/usr/bin/google-chrome',args:['--no-sandbox']});
  try{
    fs.mkdirSync('evidence',{recursive:true});
    for(const [size,width,height] of [['desktop',1440,960],['mobile',390,844]]){
      for(const colorScheme of ['dark','light']){
        const context=await browser.newContext({viewport:{width,height},colorScheme,isMobile:size==='mobile',hasTouch:size==='mobile'});
        const page=await context.newPage();
        const errors=[];
        page.on('pageerror',e=>errors.push(e.message));
        page.on('response',r=>{if(r.url().startsWith('http://127.0.0.1')&&r.status()>=400)errors.push(r.status()+' '+r.url());});
        await page.goto('http://127.0.0.1:8765/index.html');
        await page.waitForSelector('#numbers:not(:empty)');
        assert.equal(await page.locator('.card:visible').count(),11);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        await page.getByRole('button',{name:'Pausar'}).click();
        await page.screenshot({path:'evidence/'+size+'-'+colorScheme+'.png'});
        // Run axe in the isolated test world without weakening the site's CSP.
        const axe = fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8');
        await page.evaluate(axe);
        const audit = await page.evaluate(async()=>window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}}));
        assert.deepEqual(audit.violations.map(v=>[v.id,v.nodes.map(n=>[n.target,n.failureSummary])]),[]);
        const sizeBytes=await page.evaluate(()=>performance.getEntriesByType('resource').reduce((n,r)=>n+r.encodedBodySize,0));
        console.log('WCAG automated checks passed '+size+' '+colorScheme+'; local browser resource payload '+sizeBytes+' bytes');
        await page.locator('[data-filter=refactor]').click();
        assert.equal(await page.locator('.card:visible').count(),5);
        await page.locator('[data-project=refactor]').click();
        await page.getByRole('button',{name:'Gemini',exact:true}).click();
        assert.match(await page.locator('#explain').innerText(),/refatoração/);
        await page.keyboard.press('Escape');
        assert.equal(await page.locator('dialog:visible').count(),0);
        await page.locator('#lang').click();
        assert.equal(await page.locator('html').getAttribute('lang'),'en');
        await page.locator('[data-filter=all]').click();
        for(const b of await page.locator('.demo').all()){
          await b.click();
          assert.ok((await page.locator('#steps button').count())>=3);
          await page.locator('#steps button').last().click();
          assert.ok((await page.locator('#explain').innerText()).length>20);
          await page.locator('#close').click();
        }
        await page.locator('#input').fill('What did you build with Python?');
        await page.locator('#input').press('Enter');
        assert.match(await page.locator('#answer').innerText(),/Django/);
        const before=await page.locator('#snake').evaluate(e=>e.currentSrc);
        await page.locator('#theme').click();
        await page.waitForFunction(url=>document.querySelector('#snake').currentSrc!==url,before);
        await page.locator('[data-filter=store]').click();
        assert.equal(await page.locator('.card:visible').count(),2);
        await page.emulateMedia({reducedMotion:'reduce'});
        await page.waitForFunction(()=>document.querySelector('#motion').textContent==='Animate');
        await page.locator('#rotation').fill('180');
        await page.goto('http://127.0.0.1:8765/en.html');
        assert.equal(await page.locator('html').getAttribute('lang'),'en');
        await page.goto('http://127.0.0.1:8765/mesh.html?lang=en');
        await page.locator('dialog[open]').waitFor();
        assert.equal(await page.locator('#walk-title').innerText(),'Distributed architecture');
        await page.locator('#close').click();
        await page.goto('http://127.0.0.1:8765/assets/snake-'+colorScheme+'.svg');
        await page.emulateMedia({reducedMotion:'no-preference'});
        const motion=await page.evaluate(()=>{const svg=document.documentElement,head=document.getElementById('move');if(!head)return svg.querySelectorAll('rect title').length>0 && [...svg.querySelectorAll('rect title')].every(t=>t.textContent.endsWith('· 0'));const shape=head.parentNode;svg.pauseAnimations();svg.setCurrentTime(1);const a=shape.getCTM();svg.setCurrentTime(4);const b=shape.getCTM();return a.e!==b.e||a.f!==b.f;});
        assert.ok(motion);
        await page.screenshot({path:'evidence/snake-'+size+'-'+colorScheme+'.png'});
        assert.deepEqual(errors,[]);
        console.log('PASS '+size+' '+colorScheme+' — layout, projects, themes, languages, terminal, reduced motion, snake movement');
        await context.close();
      }
    }
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
