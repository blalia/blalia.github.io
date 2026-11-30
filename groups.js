(function () {
  "use strict";

  var root = document.querySelector("[data-directory]");
  if (!root) return;

  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var compareCards = Array.prototype.slice.call(root.querySelectorAll("[data-select-tab]"));
  var switchBtns = Array.prototype.slice.call(root.querySelectorAll("[data-switch-tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var searchInput = document.getElementById("group-search");
  var clearBtn = document.getElementById("group-search-clear");
  var emptyMsg = document.getElementById("group-search-empty");
  var controls = document.getElementById("dir-controls");

  var activeTab = "community";

  function normalize(str) {
    return (str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  // Precompute normalized search strings for every card
  var cards = Array.prototype.slice.call(root.querySelectorAll("[data-search]"));
  for (var i = 0; i < cards.length; i++) {
    cards[i]._norm = normalize(cards[i].getAttribute("data-search"));
  }

  function applyState() {
    var query = searchInput ? normalize(searchInput.value) : "";
    var isSearching = query.length > 0;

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
        panel.hidden = true;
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
          var hit = !isSearching || card._norm.indexOf(query) !== -1;
          card.hidden = !hit;
          if (hit) subMatches++;
        }

        sub.hidden = subMatches === 0;
        panelMatches += subMatches;
      }

      // Hide cross-panel switch nudge while searching or viewing "all"
      var switchBox = panel.querySelector(".switch-card");
      if (switchBox) switchBox.hidden = isSearching || activeTab === "all";

      panel.hidden = isSearching && panelMatches === 0;
      totalVisible += panelMatches;
    }

    if (emptyMsg) emptyMsg.hidden = !isSearching || totalVisible > 0;
  }

  function setTab(next, updateHash, scrollToBar) {
    if (next !== "community" && next !== "chat" && next !== "all") next = "community";
    activeTab = next;
    if (searchInput && searchInput.value) searchInput.value = "";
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
    var h = (location.hash || "").toLowerCase();
    if (h === "#chat") activeTab = "chat";
    else if (h === "#all") activeTab = "all";
    else if (h === "#community" || h === "#impara") activeTab = "community";
    applyState();
  }

  var jumpLearnLinks = Array.prototype.slice.call(root.querySelectorAll("[data-jump-learn]"));
  for (var l = 0; l < jumpLearnLinks.length; l++) {
    jumpLearnLinks[l].addEventListener("click", function () {
      activeTab = "community";
      if (searchInput && searchInput.value) searchInput.value = "";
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
    searchInput.addEventListener("input", applyState);
    searchInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && searchInput.value) {
        searchInput.value = "";
        applyState();
      }
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      if (searchInput) {
        searchInput.value = "";
        searchInput.focus();
      }
      applyState();
    });
  }

  window.addEventListener("hashchange", syncFromHash);
  syncFromHash();
})();
