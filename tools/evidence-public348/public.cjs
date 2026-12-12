'use strict';
const fs = require('node:fs');
const { createHash } = require('node:crypto');
const assert = require('node:assert/strict');
const { chromium, webkit } = require('playwright');
const cases = require('./cases.json');

const base = 'https://dsp233.github.io/tianle-fruit-detective/';
const sha = 'f055cf6b0389bdd1868bedb9d6650399d5035b24';
const qaHash = 'ee77afd54313da9d74b879ebf174222386574602e111e011cb8e0c0a72e9c2c3';
const packet = 'd6eec8826b2a755ce96b646f268051c9a5dd2cca68b239d72bbc82dfb5057bc1';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const now = () => new Date().toISOString();
const out = 'public348-evidence';
fs.mkdirSync(out, { recursive: true });

async function marker(request) {
  const response = await request.get(base + 'amc8-g1-release.json?verify348=' + Date.now());
  assert.equal(response.status(), 200);
  const data = await response.json();
  assert.equal(data.sourceSha, sha);
  assert.equal(data.mode, 'release');
  return { url: response.url(), utc: now(), sourceSha: data.sourceSha, mode: data.mode };
}

async function runCase(browser, engine, c) {
  const context = await browser.newContext();
  const page = await context.newPage();
  page.setDefaultTimeout(40000);
  const record = { engine, browserVersion: browser.version(), case: c.id, startUtc: now(), history: [], pageErrors: [] };
  const action = name => page.locator('[data-action="' + name + '"]:visible');
  const panel = page.locator('.reasoning-panel:visible');
  const options = () => action('competitionPick').allInnerTexts();
  page.on('pageerror', error => record.pageErrors.push(String(error)));
  try {
    record.before = await marker(context.request);
    const packetResponse = page.waitForResponse(r => r.url() === base + 'assets/final-integration/' + packet + '.json', {timeout: 100000});
    packetResponse.catch(() => {});
    record.url = base + 'qa/?' + c.query;
    const doc = await page.goto(record.url, {waitUntil: 'domcontentloaded', timeout: 90000});
    assert.equal(doc.status(), 200);
    record.entryHash = hash(await doc.body());
    assert.equal(record.entryHash, qaHash);
    await action('reasoningOpen').waitFor({timeout: 90000});
    const actualPacket = await packetResponse;
    record.packetHash = hash(await actualPacket.body());
    assert.equal(actualPacket.status(), 200);
    assert.equal(record.packetHash, packet);
    record.question = await page.locator('body').innerText();
    assert.ok(record.question.includes(c.question));
    record.identity = await page.evaluate(() => {
      const task = playerTask();
      return { id: task.id, math: task.competition.math, recipe: task.competition.recipe };
    });
    assert.equal(record.identity.id, c.task);
    for (const [k, v] of Object.entries(c.recipe)) assert.deepEqual(record.identity.recipe[k], v);
    for (const [k, v] of Object.entries(c.math)) assert.deepEqual(record.identity.math[k], v);
    record.optionsBefore = await options();
    assert.deepEqual([...record.optionsBefore].sort(), [...c.choices].sort());
    await action('reasoningOpen').click();
    await page.locator('[data-action="reasoningRoute"][data-code="family-quantities"]:visible').click();
    async function capture(step) {
      const stage = await panel.getAttribute('data-reasoning-stage');
      const text = await panel.innerText();
      record.history.push({step, stage, text, utc: now()});
      return {stage, text};
    }
    async function ensureStage(expected) {
      if (await panel.getAttribute('data-reasoning-stage') === expected) return;
      const prereq = panel.locator('[data-action="reasoningPrerequisite"][data-code="' + expected + '"]:visible');
      if (await prereq.count()) await prereq.click();
      else {
        await panel.locator('.reasoning-goals summary').click();
        await panel.locator('[data-action="reasoningFocus"][data-code="' + expected + '"]:visible').click();
      }
      assert.equal(await panel.getAttribute('data-reasoning-stage'), expected);
    }
    async function enter(value) {
      const input = panel.locator('[data-competition-input="reasoning"]');
      await input.fill(value);
      assert.equal(await input.inputValue(), value);
      await action('reasoningCheck').click();
    }
    for (const [stage, val] of c.pre) {
      await ensureStage(stage);
      await enter(val);
      const s = await capture('confirmed ' + stage + ' = ' + val);
      assert.ok(s.text.includes('这一步与条件一致。'));
    }
    await ensureStage('target');
    await capture('target');
    await enter(c.wrong);
    const rejected = await capture('wrong ' + c.wrong);
    assert.equal(rejected.stage, 'target');
    assert.ok(rejected.text.includes(c.feedback));
    for (const [label, wanted] of [['H1', c.h1], ['H2', c.h2]]) {
      await action('reasoningHint').click();
      const hint = await capture(label);
      assert.equal(hint.stage, 'target');
      assert.equal(await panel.locator('.reasoning-hint').innerText(), wanted);
      assert.ok(hint.text.includes(c.feedback));
    }
    for (const s of record.history.filter(x => x.stage === 'target')) {
      for (const value of [c.right, String(c.id === '0034' ? 3.5 : 13.75)]) assert.ok(!s.text.includes(value));
    }
    await enter(c.right);
    const accepted = await capture('right ' + c.right);
    assert.equal(accepted.stage, 'route');
    assert.ok(accepted.text.includes('数量关系已核验'));
    assert.ok(accepted.text.includes(c.right));
    record.optionsAfter = await options();
    assert.deepEqual(record.optionsAfter, record.optionsBefore);
    record.after = await marker(context.request);
    record.result = 'PASS';
  } catch (error) {
    record.result = 'INCOMPLETE_OR_FAILED';
    record.error = String(error.stack || error);
    record.lastVisibleBody = await page.locator('body').innerText({timeout:2000}).catch(() => null);
    process.exitCode = 1;
  } finally {
    record.endUtc = now();
    fs.writeFileSync(out + '/' + engine + '-' + c.id + '.json', JSON.stringify(record, null, 2));
    console.log(JSON.stringify({engine, case:c.id, result:record.result, browserVersion:record.browserVersion, utc:record.endUtc, error:record.error}));
    await context.close();
  }
}

(async () => {
  for (const [engine, type] of Object.entries({chromium, webkit})) {
    const browser = await type.launch();
    try {
      for (const c of cases) await runCase(browser, engine, c);
    } finally {
      await browser.close();
    }
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
