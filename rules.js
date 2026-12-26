(function () {
  "use strict";

  var root = document.querySelector("[data-rules]");
  if (!root) return;

  var tablist = root.querySelector(".dir-tabs");
  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var activeTab = "community";
  var isRtl = document.documentElement.dir === "rtl";

  function decodeHash(raw) {
    try {
      return decodeURIComponent(raw);
    } catch (e) {
      return raw;
    }
  }

  function applyState() {
    for (var i = 0; i < tabs.length; i++) {
      var val = tabs[i].getAttribute("data-tab");
      tabs[i].setAttribute("aria-pressed", val === activeTab ? "true" : "false");
    }
    for (var j = 0; j < panels.length; j++) {
      var key = panels[j].getAttribute("data-panel");
      panels[j].hidden = (activeTab !== "all" && activeTab !== key) ? "until-found" : false;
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
    var raw = decodeHash((location.hash || "").replace(/^#/, ""));
    var h = raw.toLowerCase();
    if (h === "chat") activeTab = "chat";
    else if (h === "italiano") activeTab = "italiano";
    else if (h === "all") activeTab = "all";
    else if (h === "community") activeTab = "community";
    else if (raw) {
      var targetEl = document.getElementById(raw);
      var owner = targetEl && targetEl.closest ? targetEl.closest("[data-panel]") : null;
      if (owner) {
        activeTab = owner.getAttribute("data-panel") || activeTab;
        applyState();
        targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
    }
    applyState();
  }

  root.addEventListener("beforematch", function (e) {
    var panel = e.target && e.target.closest ? e.target.closest("[data-panel]") : null;
    if (!panel) return;
    var key = panel.getAttribute("data-panel");
    if (key) setTab(key, true);
  });

  if (tablist) {
    tablist.addEventListener("keydown", function (e) {
      var idx = tabs.indexOf(document.activeElement);
      if (idx === -1) return;
      var nextKey = isRtl ? "ArrowLeft" : "ArrowRight";
      var prevKey = isRtl ? "ArrowRight" : "ArrowLeft";
      var targetIdx = -1;
      if (e.key === nextKey) targetIdx = (idx + 1) % tabs.length;
      else if (e.key === prevKey) targetIdx = (idx - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") targetIdx = 0;
      else if (e.key === "End") targetIdx = tabs.length - 1;
      if (targetIdx === -1) return;
      e.preventDefault();
      tabs[targetIdx].focus();
      setTab(tabs[targetIdx].getAttribute("data-tab"), true);
    });
  }

  for (var i = 0; i < tabs.length; i++) {
    tabs[i].addEventListener("click", function () {
      setTab(this.getAttribute("data-tab"), true);
    });
  }

  window.addEventListener("hashchange", syncFromHash);
  syncFromHash();
})();
