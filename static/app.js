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

// Big place pages (Melanie, Jan 1, 2027): a kind-by-kind
// group that waited behind its Show tap fetches its own
// cards and opens right there. The tap is a plain link to
// the full page, so with this script off -- or if the fetch
// fails -- the tap still shows everything, just all at once.
document.addEventListener("click", function (event) {
  var tap = event.target.closest("[data-show-group]");
  if (!tap) return;
  var wrap = tap.closest("[data-place-group]");
  if (!wrap || !window.fetch) return;
  event.preventDefault();
  var box = wrap.querySelector("[data-group-cards]");
  var body = "ids=" + encodeURIComponent(wrap.getAttribute("data-ids") || "") +
    "&zip=" + encodeURIComponent(wrap.getAttribute("data-zip") || "");
  var at = new URLSearchParams(window.location.search).get("at");
  if (at) body += "&at=" + encodeURIComponent(at);
  fetch("/smart/group-cards", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: body
  }).then(function (resp) {
    if (!resp.ok) throw new Error("group fetch failed");
    return resp.text();
  }).then(function (html) {
    box.innerHTML = html;
    tap.parentElement.remove();
  }).catch(function () {
    window.location = tap.href;
  });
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

// A picked county sets the same form's state box, so Rockingham
// in Virginia never searches North Carolina by mistake. The
// dropdowns themselves are plain native selects and work with
// this script off; the server reads the picked place either way.
document.addEventListener("change", function (event) {
  var picker = event.target.closest("select[data-sync-state]");
  if (!picker || !picker.form) return;
  var option = picker.options[picker.selectedIndex];
  var state = picker.form.querySelector("select[name='state']");
  if (option && option.getAttribute("data-state") && state) {
    state.value = option.getAttribute("data-state");
  }
  var fills = picker.getAttribute("data-fills");
  if (fills && picker.value) {
    var box = document.getElementById(fills);
    if (box) box.value = picker.value;
  }
});

// One place per page (Melanie, Dec 19, 2026): every tool on a page
// shares the place typed in the page's place box. Fields marked
// .shared-place stay in sync -- the visible box at the top of the
// home page fills the hidden place fields of the search, quick
// help and Right Now forms, so nobody is asked for a place twice.
document.addEventListener("input", function (event) {
  var box = event.target;
  if (!box.classList || !box.classList.contains("shared-place")) return;
  document.querySelectorAll(".shared-place").forEach(function (el) {
    if (el !== box) el.value = box.value;
  });
});
document.addEventListener("DOMContentLoaded", function () {
  var boxes = document.querySelectorAll(".shared-place");
  var filled = "";
  boxes.forEach(function (el) { if (el.value) filled = el.value; });
  if (filled) boxes.forEach(function (el) { el.value = filled; });
});
