(function () {
  "use strict";

  var root = document.querySelector("[data-directory]");
  if (!root) return;

  var tablist = root.querySelector(".dir-tabs");
  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var compareCards = Array.prototype.slice.call(root.querySelectorAll("[data-select-tab]"));
  var switchBtns = Array.prototype.slice.call(root.querySelectorAll("[data-switch-tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var searchInput = document.getElementById("group-search");
  var clearBtn = document.getElementById("group-search-clear");
  var countEl = document.getElementById("group-search-count");
  var emptyMsg = document.getElementById("group-search-empty");
  var controls = document.getElementById("dir-controls");

  var activeTab = "community";
  var isRtl = document.documentElement.dir === "rtl";

  function normalize(str) {
    return (str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  function decodeHash(raw) {
    try {
      return decodeURIComponent(raw);
    } catch (e) {
      return raw;
    }
  }

  // Precompute normalized search strings for every card
  var cards = Array.prototype.slice.call(root.querySelectorAll("[data-search]"));
  for (var i = 0; i < cards.length; i++) {
    cards[i]._norm = normalize(cards[i].getAttribute("data-search"));
  }

  function syncQueryParam(rawQuery) {
    if (!history.replaceState) return;
    var url = new URL(location.href);
    var trimmed = (rawQuery || "").trim();
    if (trimmed) url.searchParams.set("q", trimmed);
    else url.searchParams.delete("q");
    if (url.href !== location.href) {
      history.replaceState(null, "", url.pathname + url.search + url.hash);
    }
  }

  function applyState() {
    var query = searchInput ? normalize(searchInput.value) : "";
    var tokens = query ? query.split(/\s+/).filter(Boolean) : [];
    var isSearching = tokens.length > 0;

    if (clearBtn) clearBtn.hidden = !isSearching;

    for (var t = 0; t < tabs.length; t++) {
      var tabVal = tabs[t].getAttribute("data-tab");
      var isSelected = !isSearching && tabVal === activeTab;
      tabs[t].setAttribute("aria-pressed", isSelected ? "true" : "false");
    }

    for (var c = 0; c < compareCards.length; c++) {
      var cVal = compareCards[c].getAttribute("data-select-tab");
      compareCards[c].setAttribute("aria-pressed", (!isSearching && cVal === activeTab) ? "true" : "false");
    }

    var totalVisible = 0;

    for (var p = 0; p < panels.length; p++) {
      var panel = panels[p];
      var panelKey = panel.getAttribute("data-panel");
      var panelAllowed = isSearching || activeTab === "all" || activeTab === panelKey;

      if (!panelAllowed) {
        panel.hidden = "until-found";
        continue;
      }

      var groups = Array.prototype.slice.call(panel.querySelectorAll("[data-subgroup]"));
      var panelMatches = 0;

      for (var g = 0; g < groups.length; g++) {
        var sub = groups[g];
        var subCards = Array.prototype.slice.call(sub.querySelectorAll("[data-search]"));
        var subMatches = 0;

        for (var k = 0; k < subCards.length; k++) {
          var card = subCards[k];
          var hit = true;
          for (var tk = 0; tk < tokens.length; tk++) {
            if (card._norm.indexOf(tokens[tk]) === -1) {
              hit = false;
              break;
            }
          }
          card.hidden = !hit;
          if (hit) subMatches++;
        }

        sub.hidden = subMatches === 0;
        panelMatches += subMatches;
      }

      // Hide cross-panel switch nudge while searching or viewing "all"
      var switchBox = panel.querySelector(".switch-card");
      if (switchBox) switchBox.hidden = isSearching || activeTab === "all";

      panel.hidden = isSearching && panelMatches === 0 ? true : false;
      totalVisible += panelMatches;
    }

    if (countEl) countEl.textContent = totalVisible + " / " + cards.length;
    if (emptyMsg) emptyMsg.hidden = !isSearching || totalVisible > 0;
  }

  function setTab(next, updateHash, scrollToBar) {
    if (next !== "community" && next !== "chat" && next !== "all") next = "community";
    activeTab = next;
    if (searchInput && searchInput.value) {
      searchInput.value = "";
      syncQueryParam("");
    }
    applyState();
    if (updateHash && history.replaceState) {
      var targetHash = next === "all" ? "" : "#" + next;
      history.replaceState(null, "", targetHash || location.pathname + location.search);
    }
    if (scrollToBar && controls) {
      controls.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function syncFromHash() {
    var raw = decodeHash((location.hash || "").replace(/^#/, ""));
    var h = raw.toLowerCase();
    if (h === "chat") activeTab = "chat";
    else if (h === "all") activeTab = "all";
    else if (h === "community" || h === "impara") activeTab = "community";
    else if (raw) {
      var targetEl = document.getElementById(raw);
      var owner = targetEl && targetEl.closest ? targetEl.closest("[data-panel]") : null;
      if (owner) {
        activeTab = owner.getAttribute("data-panel") || activeTab;
        applyState();
        targetEl.scrollIntoView({ block: "start" });
        return;
      }
    }
    applyState();
  }

  // Reveal matching panel when browser find-in-page lands inside hidden="until-found"
  root.addEventListener("beforematch", function (e) {
    var panel = e.target && e.target.closest ? e.target.closest("[data-panel]") : null;
    if (!panel) return;
    var key = panel.getAttribute("data-panel");
    if (key) setTab(key, true, false);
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
      setTab(tabs[targetIdx].getAttribute("data-tab"), true, false);
    });
  }

  var jumpLearnLinks = Array.prototype.slice.call(root.querySelectorAll("[data-jump-learn]"));
  for (var l = 0; l < jumpLearnLinks.length; l++) {
    jumpLearnLinks[l].addEventListener("click", function () {
      activeTab = "community";
      if (searchInput && searchInput.value) {
        searchInput.value = "";
        syncQueryParam("");
      }
      applyState();
    });
  }

  for (var t = 0; t < tabs.length; t++) {
    tabs[t].addEventListener("click", function () {
      setTab(this.getAttribute("data-tab"), true, false);
    });
  }

  for (var c = 0; c < compareCards.length; c++) {
    compareCards[c].addEventListener("click", function () {
      setTab(this.getAttribute("data-select-tab"), true, true);
    });
  }

  for (var s = 0; s < switchBtns.length; s++) {
    switchBtns[s].addEventListener("click", function () {
      setTab(this.getAttribute("data-switch-tab"), true, true);
    });
  }

  if (searchInput) {
    var initQ = new URLSearchParams(location.search).get("q");
    if (initQ) searchInput.value = initQ;

    searchInput.addEventListener("input", function () {
      syncQueryParam(searchInput.value);
      applyState();
    });
    searchInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && searchInput.value) {
        searchInput.value = "";
        syncQueryParam("");
        applyState();
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
      var active = document.activeElement;
      if (active) {
        var tag = active.tagName;
        if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || active.isContentEditable) return;
      }
      e.preventDefault();
      searchInput.focus();
      searchInput.select();
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      if (searchInput) {
        searchInput.value = "";
        syncQueryParam("");
        searchInput.focus();
      }
      applyState();
    });
  }

  window.addEventListener("hashchange", syncFromHash);
  syncFromHash();
})();
