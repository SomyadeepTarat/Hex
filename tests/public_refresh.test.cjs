// Exercise the actual polling callback without a browser, network, or API key.
const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const script = fs.readFileSync(path.join(__dirname, '../src/hex/public/app.js'), 'utf8');

for (const outcome of ['emergency', 'clarification_required', 'recommended']) {
  test('hospital updates after ' + outcome, async () => {
    const nodes = new Map();
    const document = {
      getElementById(id) {
        if (!nodes.has(id)) nodes.set(id, {innerHTML: '', querySelectorAll: () => []});
        return nodes.get(id);
      },
      querySelectorAll: () => [],
    };
    let poll, version = 1;
    const requests = [];
    const result = {
      outcome, emergency_guidance_required: outcome === 'emergency',
      guidance: 'Keep this warning', interpretation: {symptom_tags: ['cough'], requested_resources: []},
      alternatives: [], limitations: [], explanation: 'Example',
    };
    const context = vm.createContext({
      document, AbortController, setTimeout, clearTimeout,
      setInterval(fn) { poll = fn; },
      async fetch(url, options) {
        let data = {};
        if (url.endsWith('/hospitals')) data = {zones: [], hospitals: [{version}]};
        if (url.endsWith('/recommendations')) {
          requests.push(JSON.parse(options.body));
          data = result;
        }
        return {ok: true, json: async () => data};
      },
    });
    vm.runInContext(script, context);
    await new Promise(resolve => setImmediate(resolve));
    context.result = result;
    vm.runInContext("stage='results'; search={use_groq:true,requested_resources:[]}; renderOptions(result)", context);
    const before = document.getElementById('results').innerHTML;
    version++;
    await poll();
    if (outcome === 'recommended') {
      assert.equal(requests.length, 1);
      assert.equal(requests[0].use_groq, false);
    } else {
      assert.equal(requests.length, 0);
      assert.equal(document.getElementById('results').innerHTML, before);
    }
  });
}
