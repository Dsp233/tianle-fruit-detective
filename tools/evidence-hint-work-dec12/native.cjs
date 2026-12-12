'use strict';
const fs = require('node:fs');
const {createHash} = require('node:crypto');
const {gunzipSync} = require('node:zlib');
const assert = require('node:assert/strict');
const {chromium,webkit} = require('playwright');
const fixtures = require('./cases.json');
const candidate = '86e16adc7ba0499d848a8dee17061368b7c44616';
const entryHash = '6bdf3339ea26be3bee3d182422b179f9680c8ab19b92b5102ff442050d02e68b';
const moduleHash = '58d750f8a04735bc4ce8ac4221fd128989279c841192239e335ea348efa0f43c';
const scriptHash = '62e8fc6baa23b30fb0cecf487394fe6df84012c097491db4cfebbfbd7bbc939b';
const hash = value => createHash('sha256').update(value).digest('hex');
fs.mkdirSync('hint-records',{recursive:true});

async function exercise(browser, engine, id, mode) {
  const fixture = fixtures[id];
  const context = await browser.newContext();
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  const action = name => page.locator('[data-action="'+name+'"]:visible');
  const rec = {candidate,id,mode,engine,version:browser.version(),start:new Date().toISOString(),
    priorReport:fixture.priorReport,history:[],errors:[]};
  page.on('pageerror',e=>rec.errors.push(String(e)));
  const capture = async label => {
    const state = await page.locator('body').ariaSnapshot();
    const attempts = await page.evaluate(()=>saved.competition.attempts);
    rec.history.push({label,at:new Date().toISOString(),state,attempts});
    return attempts;
  };
  try {
    rec.url = 'http://127.0.0.1:8431/qa/?'+fixture.query;
    const packet = page.waitForResponse(r=>new URL(r.url()).pathname==='/assets/final-integration/'+moduleHash+'.json',{timeout:60000});
    packet.catch(()=>{});
    const doc = await page.goto(rec.url,{waitUntil:'domcontentloaded'});
    const res = await packet;
    const bytes = await res.body();
    rec.delivery={entryStatus:doc.status(),packetStatus:res.status(),entry:hash(await doc.body()),module:hash(bytes),script:hash(gunzipSync(Buffer.from(JSON.parse(bytes).gz,'base64')))};
    assert.deepEqual(rec.delivery,{entryStatus:200,packetStatus:200,entry:entryHash,module:moduleHash,script:scriptHash});
    await action('reasoningOpen').waitFor({timeout:60000});
    rec.stem=(await page.locator('.task-title:visible').innerText()).trim();
    assert.equal(rec.stem,fixture.stem);
    rec.task=await page.evaluate(()=>playerTask().id);
    assert.equal(rec.task,fixture.task);
    assert.deepEqual(await capture('clean'),[]);
    if(mode==='route'){
      await action('reasoningOpen').click();
      await page.locator('[data-action="reasoningRoute"][data-code="family-quantities"]:visible').click();
      const panel=page.locator('.reasoning-panel:visible');
      async function focus(stage){
        if(await panel.getAttribute('data-reasoning-stage')===stage) return;
        const prerequisite=panel.locator('[data-action="reasoningPrerequisite"][data-code="'+stage+'"]:visible');
        if(await prerequisite.count()) await prerequisite.click();
        else {
          await panel.locator('.reasoning-goals summary').click();
          await panel.locator('[data-action="reasoningFocus"][data-code="'+stage+'"]:visible').click();
        }
        assert.equal(await panel.getAttribute('data-reasoning-stage'),stage);
      }
      for(const [stage,value] of fixture.pre){
        await focus(stage);
        await panel.locator('[data-competition-input="reasoning"]').fill(value);
        await action('reasoningCheck').click();
        await capture(stage+' confirmed '+value);
      }
      await focus(fixture.stage);
      assert.equal(await panel.locator('.reasoning-hint:visible').count(),0);
      for(const [i,hint] of fixture.hints.entries()){
        await action('reasoningHint').click();
        assert.equal(await panel.getAttribute('data-reasoning-stage'),fixture.stage);
        const observed=await panel.locator('.reasoning-hint:visible').innerText();
        assert.equal(observed,hint);
        assert.deepEqual(await capture('H'+(i+1)),[]);
      }
    } else {
      const options=action('competitionPick');
      const opts=(await options.allInnerTexts()).map(s=>s.trim());
      assert.deepEqual(opts.sort(),fixture.choices.slice().sort());
      const form=page.locator('form[data-competition-form="main"]:visible');
      const hints=page.locator('.competition-hints[data-scope-id="main"]:visible');
      const feedback=form.locator('.feedback[data-answer-status]');
      const pick=async value=>options.filter({hasText:new RegExp('^'+value+'$')}).click();
      const submitted=mode==='wrong';
      await pick(fixture.wrong);
      assert.deepEqual(await capture('wrong selected, before submit'),[]);
      if(submitted){
        await form.locator('[data-action="check"]').click();
        assert.equal(await feedback.innerText(),fixture.wrongText);
        assert.equal(await feedback.getAttribute('data-answer-status'),'needs_revision');
        const a=await capture('first wrong submitted');
        assert.equal(a.length,1);assert.equal(a[0].taskId,fixture.task);assert.equal(a[0].correct,false);assert.equal(a[0].firstAttempt,true);
      }
      const figureCaption=fixture.figure.caption;
      for(const [step,control,want] of [['h1','competitionHint',fixture.h1],['h2','competitionHintMore',submitted?fixture.h2:fixture.controlH2]]){
        await hints.locator('[data-action="'+control+'"]:visible').click();
        assert.equal(await hints.locator('[data-hint-id="main-'+step+'"] p').innerText(),want);
        const svg=page.getByRole('img',{name:fixture.figure.svgAccessibleName,exact:true}).first();
        assert.ok(await svg.isVisible());
        const markup=await svg.evaluate(el=>el.outerHTML);
        if(fixture.figure.straightSegmentPath) assert.ok(markup.includes(fixture.figure.straightSegmentPath));
        assert.ok((await page.locator('body').innerText()).includes(figureCaption));
        rec[step+'SVG']=markup;
        const attempts=await capture(step);
        assert.equal(attempts.length,submitted?1:0);
      }
      if(submitted){
        await pick(fixture.right);await form.locator('[data-action="check"]').click();
        assert.equal(await feedback.innerText(),fixture.rightText);
        assert.equal(await feedback.getAttribute('data-answer-status'),'correct');
        const a=await capture('correct submitted');assert.equal(a.length,2);assert.equal(a[1].correct,true);
      }
    }
    assert.deepEqual(rec.errors,[]);rec.result='PASS';
  } catch(e){
    rec.result='INCOMPLETE_OR_FAILED';rec.error=String(e.stack||e);process.exitCode=1;
    rec.lastState=await page.locator('body').ariaSnapshot({timeout:1500}).catch(()=>null);
  } finally {
    rec.end=new Date().toISOString();fs.writeFileSync('hint-records/'+[engine,id,mode].join('-')+'.json',JSON.stringify(rec,null,2));
    console.log(JSON.stringify({id,engine,mode,result:rec.result,error:rec.error}));await context.close();
  }
}
(async()=>{
  for(const [engine,type] of Object.entries({chromium,webkit})){
    const browser=await type.launch();
    try {
      for(const [id,c] of Object.entries(fixtures)){
        for(const mode of c.stage ? ['route'] : ['draft','wrong']) await exercise(browser,engine,id,mode);
      }
    } finally {await browser.close();}
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
