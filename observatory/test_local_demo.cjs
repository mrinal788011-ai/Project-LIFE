const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const elements = {};
const document = { querySelector(id) { return elements[id] ??= {}; } };
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], { document });
const file = elements['#file'], tick = elements['#tick'];
async function open(data) {
  const raw = JSON.stringify(data);
  file.files = [{ size: Buffer.byteLength(raw), text: async () => raw }];
  await file.onchange();
}
async function test() {
  const raw = execFileSync(process.env.PYTHON || 'python', ['-m', 'life.finite_demo',
    '--reset', '--steps', '32'], { cwd: root, timeout: 10000 });
  const data = JSON.parse(raw);
  await open(data);
  assert.equal(tick.disabled, false);
  assert.match(elements['#status'].textContent, /32 recorded ticks · seed 1800/);
  for (let i = 0; i < 32; i++) {
    tick.value = i;
    tick.oninput();
    assert.deepEqual(JSON.parse(elements['#event'].textContent), data.events[i]);
  }
  for (const change of [{ seed: 42 }, { next_tick: 31 }]) {
    await open({ ...data, checkpoint: { ...data.checkpoint, ...change } });
    assert.equal(tick.disabled, true);
    assert.equal(elements['#event'].textContent, '');
  }
  console.log('Passed 32 local demo ticks and two inconsistent checkpoints');
}
test().catch(error => { console.error(error); process.exitCode = 1; });
