"use strict";

function checklistProgress(values) {
  const total = values.length;
  const checked = values.filter(value => value === true).length;
  return { checked, total };
}

function attachChecklist(root) {
  const inputs = Array.from(root.querySelectorAll("[data-check]"));
  const progress = root.querySelector("#progress");
  const status = root.querySelector("#status");
  const reset = root.querySelector("#reset");
  if (!inputs.length || !progress || !status || !reset) return;

  function update() {
    const result = checklistProgress(inputs.map(input => input.checked));
    progress.max = result.total;
    progress.value = result.checked;
    status.textContent = result.checked === result.total
      ? `${result.checked} of ${result.total} checked — checklist complete`
      : `${result.checked} of ${result.total} checked`;
  }

  inputs.forEach(input => input.addEventListener("change", update));
  reset.addEventListener("click", () => {
    inputs.forEach(input => { input.checked = false; });
    update();
  });
  update();
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { checklistProgress, attachChecklist };
} else if (typeof document !== "undefined") {
  attachChecklist(document);
}
