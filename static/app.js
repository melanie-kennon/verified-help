// Copy buttons and two keyboard shortcuts. No tracking, no client
// data, nothing sent anywhere.
document.addEventListener("click", function (event) {
  var button = event.target.closest("[data-copy-target]");
  if (!button) return;
  var box = document.getElementById(button.getAttribute("data-copy-target"));
  if (!box) return;
  box.select();
  if (navigator.clipboard) { navigator.clipboard.writeText(box.value); }
  else { document.execCommand("copy"); }
  button.textContent = "Copied";
});
document.addEventListener("keydown", function (event) {
  if (event.target.matches("input, textarea, select")) return;
  if (event.key === "/") {
    var box = document.querySelector("input[type='text'], input:not([type])");
    if (box) { event.preventDefault(); box.focus(); }
  }
  if (event.key === "r" || event.key === "R") {
    var link = document.querySelector("a[href$='/right-now']");
    if (link) { window.location = link.href; }
  }
});
document.addEventListener("click", function (event) {
  if (event.target.closest("[data-print]")) window.print();
});

// Situations filter: hides cards (and empty groups) in the page
// already loaded. The typed word never leaves the browser.
document.addEventListener("input", function (event) {
  if (!event.target.matches("[data-situation-filter]")) return;
  var word = event.target.value.trim().toLowerCase();
  var shown = 0;
  document.querySelectorAll("[data-situation-group]").forEach(function (group) {
    var groupShown = 0;
    group.querySelectorAll("[data-situation-card]").forEach(function (card) {
      var hit = !word ||
        (card.getAttribute("data-situation-search") || "").indexOf(word) !== -1;
      card.hidden = !hit;
      if (hit) { groupShown += 1; shown += 1; }
    });
    group.hidden = groupShown === 0;
  });
  var none = document.querySelector("[data-situation-filter-none]");
  if (none) none.hidden = shown !== 0;
});
