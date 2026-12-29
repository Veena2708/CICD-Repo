const { test } = require("node:test");
const assert = require("node:assert/strict");
const { checklistProgress, attachChecklist } = require("../site/app.js");

test("empty, partial and complete checklist counts", () => {
  assert.deepEqual(checklistProgress([]), { checked: 0, total: 0 });
  assert.deepEqual(checklistProgress([true, false, true, false]), { checked: 2, total: 4 });
  assert.deepEqual(checklistProgress([true, true]), { checked: 2, total: 2 });
});

test("handle change and reset using lightweight DOM doubles", () => {
  const element = () => ({
    checked: false,
    handlers: {},
    addEventListener(name, callback) { this.handlers[name] = callback; }
  });
  const inputs = [element(), element()];
  const progress = {}, status = {}, reset = element();
  const root = {
    querySelectorAll() { return inputs; },
    querySelector(selector) { return { "#progress": progress, "#status": status, "#reset": reset }[selector]; }
  };
  attachChecklist(root);
  assert.equal(status.textContent, "0 of 2 checked");
  inputs[0].checked = true;
  inputs[0].handlers.change();
  assert.equal(progress.value, 1);
  inputs[1].checked = true;
  inputs[1].handlers.change();
  assert.match(status.textContent, /checklist complete/);
  reset.handlers.click();
  assert.deepEqual(inputs.map(input => input.checked), [false, false]);
  assert.equal(progress.value, 0);
  assert.equal(status.textContent, "0 of 2 checked");
});

test("missing DOM controls do not throw", () => {
  assert.doesNotThrow(() => attachChecklist({
    querySelectorAll: () => [], querySelector: () => null
  }));
});
