(function () {
  "use strict";

  var root = document.querySelector("[data-inclusion]");
  if (!root) return;

  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var activeTab = "genere";

  function isAvailableTab(name) {
    for (var i = 0; i < tabs.length; i++) {
      if (tabs[i].getAttribute("data-tab") === name) {
        return !tabs[i].hasAttribute("hidden");
      }
    }
    return false;
  }

  function applyState() {
    if (!isAvailableTab(activeTab)) activeTab = "genere";
    for (var i = 0; i < tabs.length; i++) {
      var val = tabs[i].getAttribute("data-tab");
      tabs[i].setAttribute("aria-pressed", val === activeTab ? "true" : "false");
    }
    for (var j = 0; j < panels.length; j++) {
      var key = panels[j].getAttribute("data-panel");
      panels[j].hidden = activeTab !== key || !isAvailableTab(key);
    }
  }

  function setTab(next, updateHash) {
    if (!isAvailableTab(next)) next = "genere";
    activeTab = next;
    applyState();
    if (updateHash && history.replaceState) {
      history.replaceState(null, "", "#" + next);
    }
  }

  function syncFromHash() {
    var h = (location.hash || "").toLowerCase();
    if (h === "#accessibilita" && isAvailableTab("accessibilita")) {
      activeTab = "accessibilita";
    } else {
      activeTab = "genere";
    }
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
