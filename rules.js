(function () {
  "use strict";

  var root = document.querySelector("[data-rules]");
  if (!root) return;

  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var activeTab = "community";

  function applyState() {
    for (var i = 0; i < tabs.length; i++) {
      var val = tabs[i].getAttribute("data-tab");
      tabs[i].setAttribute("aria-pressed", val === activeTab ? "true" : "false");
    }
    for (var j = 0; j < panels.length; j++) {
      var key = panels[j].getAttribute("data-panel");
      panels[j].hidden = activeTab !== "all" && activeTab !== key;
    }
  }

  function setTab(next, updateHash) {
    if (next !== "community" && next !== "chat" && next !== "italiano" && next !== "all") {
      next = "community";
    }
    activeTab = next;
    applyState();
    if (updateHash && history.replaceState) {
      var targetHash = next === "all" ? "" : "#" + next;
      history.replaceState(null, "", targetHash || location.pathname + location.search);
    }
  }

  function syncFromHash() {
    var h = (location.hash || "").toLowerCase();
    if (h === "#chat") activeTab = "chat";
    else if (h === "#italiano") activeTab = "italiano";
    else if (h === "#all") activeTab = "all";
    else if (h === "#community") activeTab = "community";
    applyState();
  }

  for (var i = 0; i < tabs.length; i++) {
    tabs[i].addEventListener("click", function () {
      setTab(this.getAttribute("data-tab"), true);
    });
  }

  window.addEventListener("hashchange", syncFromHash);
  syncFromHash();
})();
