'use strict';
const { chromium, webkit } = require('playwright');
const { createHash } = require('node:crypto');
const { gunzipSync } = require('node:zlib');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const fixtures = require('./cases.json');
const candidate = '24e794294f8d9303815d19c229a5b877662923d7';
const entryHash = '6bdf3339ea26be3bee3d182422b179f9680c8ab19b92b5102ff442050d02e68b';
const moduleHash = '58d750f8a04735bc4ce8ac4221fd128989279c841192239e335ea348efa0f43c';
const scriptHash = '62e8fc6baa23b30fb0cecf487394fe6df84012c097491db4cfebbfbd7bbc939b';
const host = 'http://127.0.0.1:8431';
const hash = value => createHash('sha256').update(value).digest('hex');
const now = () => new Date().toISOString();
const scenarios = [
  ['r0003','submitted'], ['r0003','blank'],
  ['r0007','submitted'], ['r0007','blank'], ['r0007','draft'],
  ['h0004','hints'], ['h0059','hints']
];
fs.mkdirSync('d2-records', {recursive:true});

async function trial(browser, engine, id, mode) {
  const c = fixtures[id];
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  page.setDefaultTimeout(12000);
  const input = page.locator('[data-competition-input="final"]:visible');
  const form = page.locator('form[data-competition-form="main"]:visible');
  const feedback = form.locator('.feedback[data-answer-status]');
  const hints = page.locator('.competition-hints[data-scope-id="main"]:visible');
  const check = form.locator('[data-action="check"]');
  const rec = {candidate, engine, version: browser.version(), id, mode, prior:c.prior,
    start:now(), pageErrors:[], documents:[], history:[]};
  page.on('pageerror',e=>rec.pageErrors.push(String(e)));
  async function load(reload) {
    const packet = page.waitForResponse(r => new URL(r.url()).pathname === '/assets/final-integration/'+moduleHash+'.json');
    packet.catch(()=>{});
    const url = host+'/qa/?'+c.query;
    const doc = reload ? await page.reload({waitUntil:'domcontentloaded'}) : await page.goto(url,{waitUntil:'domcontentloaded'});
    const wire = await packet;
    const bytes = await wire.body();
    const identity = {url:doc.url(),entryStatus:doc.status(),entry:hash(await doc.body()),moduleStatus:wire.status(),
      module:hash(bytes),script:hash(gunzipSync(Buffer.from(JSON.parse(bytes).gz,'base64')))};
    rec.documents.push(identity);
    assert.equal(identity.entryStatus,200);assert.equal(identity.moduleStatus,200);
    assert.equal(identity.entry,entryHash);assert.equal(identity.module,moduleHash);assert.equal(identity.script,scriptHash);
    await input.waitFor({timeout:55000});
    identity.stem = (await page.locator('.task-title:visible').innerText()).trim();
    identity.task = await page.evaluate(()=>playerTask().id);
    identity.fixture = await page.getByText(c.fixture,{exact:true}).count();
    assert.equal(identity.stem,c.stem);assert.equal(identity.task,c.task);assert.ok(identity.fixture);
  }
  async function capture(label) {
    const row={label,at:now(),input:await input.inputValue(),feedback:await feedback.allTextContents(),
      grade:await feedback.count()?await feedback.getAttribute('data-answer-status'):null,
      accessibility:await page.locator('body').ariaSnapshot()};
    const records=await page.evaluate(()=>{
      const store=JSON.parse(document.querySelector('#learning-delivery').textContent).store;
      const root=JSON.parse(localStorage.getItem(store));
      const persisted=[];
      function walk(obj) {
        if (!obj || typeof obj !== 'object') return;
        if (Array.isArray(obj.competition?.attempts)) { persisted.push(obj.competition.attempts); return; }
        for (const value of Object.values(obj)) if(value && typeof value==='object') walk(value);
      }
      walk(root);
      return {live:saved.competition.attempts, persisted};
    });
    row.attempts=records.live;
    row.persistedRecordSets=records.persisted;
    assert.ok(records.persisted.length===1 || (!records.live.length && !records.persisted.length));
    if(records.persisted.length) assert.deepEqual(records.live,records.persisted[0]);
    rec.history.push(row);
    return row;
  }
  try {
    await load(false);
    const initial=await capture('clean');
    assert.equal(initial.input,'');assert.deepEqual(initial.feedback,[]);assert.equal(initial.attempts.length,0);
    if(mode!=='blank') await input.fill(c.wrong);
    if(mode==='submitted'||mode==='hints') {
      await check.click();await feedback.waitFor();
    }
    const before=await capture('before');
    assert.equal(before.input,mode==='blank'?'':c.wrong);
    if(mode==='submitted'||mode==='hints') {
      assert.deepEqual(before.feedback,[c.immediate]);assert.equal(before.grade,'needs_revision');
      assert.equal(before.attempts.length,1);
      const a=before.attempts[0];
      assert.equal(a.taskId,c.task);assert.equal(a.freeInput,c.wrong);assert.equal(a.correct,false);
      assert.equal(a.firstAttempt,true);assert.equal(a.scopeId,'main');assert.ok(a.submissionKey);
    } else {
      assert.deepEqual(before.feedback,[]);assert.equal(before.attempts.length,0);
    }
    if(mode!=='hints') {
      await load(true);
      const after=await capture('afterRealReload');
      assert.equal(after.input,before.input);assert.equal(after.grade,before.grade);
      assert.deepEqual(after.feedback,before.feedback);assert.deepEqual(after.attempts,before.attempts);
      assert.deepEqual(after.persistedRecordSets,before.persistedRecordSets);
    } else {
      for(const [step,action] of [['h1','competitionHint'],['h2','competitionHintMore']]) {
        await hints.locator('[data-action="'+action+'"]:visible').click();
        const text=await hints.locator('[data-hint-id="main-'+step+'"] p').innerText();
        const observed=await capture(step);observed.hint=text;
        assert.equal(text,c[step]);
        if(step==='h2'){
          assert.ok(await hints.locator('[aria-label="朗读第2条提示"]').isVisible());
          assert.ok(!text.includes(c.right));
          if(id==='h0059'){
            const figure = hints.locator('svg:visible');
            assert.ok(await figure.count());
            observed.figure = await figure.first().evaluate(el=>el.outerHTML);
          }
        }
      }
      await input.fill(c.right);await check.click();
      const accepted=await capture('correct');
      assert.equal(accepted.grade,'correct');assert.equal(accepted.attempts.length,2);
      assert.equal(accepted.attempts[1].freeInput,c.right);assert.equal(accepted.attempts[1].correct,true);
    }
    assert.deepEqual(rec.pageErrors,[]);
    rec.result='PASS';
  } catch(error) {
    rec.result='FAILED_OR_INCOMPLETE';rec.error=String(error.stack||error);
    rec.lastVisible=await page.locator('body').innerText({timeout:2000}).catch(()=>null);
    process.exitCode=1;
  } finally {
    rec.end=now();fs.writeFileSync('d2-records/'+[engine,id,mode].join('-')+'.json',JSON.stringify(rec,null,2));
    console.log(JSON.stringify({engine,id,mode,version:rec.version,result:rec.result,error:rec.error}));
    await ctx.close();
  }
}
(async()=>{
  for(const [engine,type] of Object.entries({chromium,webkit})){
    const browser=await type.launch();
    try {for(const [id,mode] of scenarios) await trial(browser,engine,id,mode);}
    finally {await browser.close();}
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
