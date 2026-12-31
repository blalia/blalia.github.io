(function () {
  "use strict";

  var root = document.querySelector("[data-inclusion]");
  if (!root) return;

  var tablist = root.querySelector(".dir-tabs");
  var allTabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var tabs = allTabs.filter(function (el) { return !el.hasAttribute("hidden"); });
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var isRtl = document.documentElement.dir === "rtl";
  var activeTab = tabs.length ? tabs[0].getAttribute("data-tab") : "genere";
  var activeObserver = null;
  var activeScrollend = null;

  var supportsScrollTargetGroup =
    typeof CSS !== "undefined" &&
    typeof CSS.supports === "function" &&
    CSS.supports("scroll-target-group", "auto");

  function decodeHash(raw) {
    try {
      return decodeURIComponent(raw);
    } catch (e) {
      return raw;
    }
  }

  function isAvailableTab(name) {
    for (var i = 0; i < tabs.length; i++) {
      if (tabs[i].getAttribute("data-tab") === name) return true;
    }
    return false;
  }

  function getActivePanel() {
    for (var i = 0; i < panels.length; i++) {
      if (panels[i].getAttribute("data-panel") === activeTab) return panels[i];
    }
    return null;
  }

  function setActiveTocLink(toc, tocLinks, activeLink) {
    for (var i = 0; i < tocLinks.length; i++) {
      var link = tocLinks[i];
      var isCurrent = link === activeLink;
      link.classList.toggle("is-current", isCurrent);
      if (isCurrent) {
        link.setAttribute("aria-current", "location");
        if (toc.scrollWidth > toc.clientWidth) {
          var targetLeft = link.offsetLeft - (toc.clientWidth - link.offsetWidth) / 2;
          toc.scrollTo({ left: Math.max(0, targetLeft), behavior: "auto" });
        }
      } else {
        link.removeAttribute("aria-current");
      }
    }
  }

  function bindTocScrollspy() {
    if (activeObserver) {
      activeObserver.disconnect();
      activeObserver = null;
    }
    if (activeScrollend) {
      document.removeEventListener("scrollend", activeScrollend);
      activeScrollend = null;
    }

    var panel = getActivePanel();
    if (!panel) return;
    var toc = panel.querySelector(".page-toc");
    if (!toc) return;
    var tocLinks = Array.prototype.slice.call(toc.querySelectorAll('a[href^="#"]'));
    if (!tocLinks.length) return;

    setActiveTocLink(toc, tocLinks, tocLinks[0]);

    if (supportsScrollTargetGroup) {
      activeScrollend = function () {
        var currentLink = toc.querySelector("a:target-current");
        if (currentLink) setActiveTocLink(toc, tocLinks, currentLink);
      };
      activeScrollend();
      document.addEventListener("scrollend", activeScrollend);
    } else if ("IntersectionObserver" in window) {
      var sections = [];
      var linkById = Object.create(null);
      for (var j = 0; j < tocLinks.length; j++) {
        var id = tocLinks[j].getAttribute("href").slice(1);
        var sec = document.getElementById(id);
        if (sec) {
          sections.push(sec);
          linkById[id] = tocLinks[j];
        }
      }
      if (sections.length) {
        activeObserver = new IntersectionObserver(
          function (entries) {
            for (var k = 0; k < entries.length; k++) {
              if (entries[k].isIntersecting) {
                var active = linkById[entries[k].target.id];
                if (active) setActiveTocLink(toc, tocLinks, active);
              }
            }
          },
          { rootMargin: "-15% 0px -70% 0px", threshold: 0 }
        );
        for (var m = 0; m < sections.length; m++) {
          activeObserver.observe(sections[m]);
        }
      }
    }
  }

  function applyState() {
    if (!isAvailableTab(activeTab) && tabs.length) {
      activeTab = tabs[0].getAttribute("data-tab");
    }
    for (var i = 0; i < tabs.length; i++) {
      var val = tabs[i].getAttribute("data-tab");
      tabs[i].setAttribute("aria-pressed", val === activeTab ? "true" : "false");
    }
    for (var j = 0; j < panels.length; j++) {
      var key = panels[j].getAttribute("data-panel");
      panels[j].hidden = (activeTab !== key) ? "until-found" : false;
    }
    bindTocScrollspy();
  }

  function setTab(next, updateHash) {
    if (!isAvailableTab(next) && tabs.length) {
      next = tabs[0].getAttribute("data-tab");
    }
    activeTab = next;
    applyState();
    if (updateHash && history.replaceState) {
      history.replaceState(null, "", "#" + next);
    }
  }

  function syncFromHash() {
    var raw = decodeHash((location.hash || "").replace(/^#/, ""));
    var h = raw.toLowerCase();
    if (isAvailableTab(h)) {
      activeTab = h;
      applyState();
      return;
    }
    if (raw) {
      var targetEl = document.getElementById(raw);
      if (targetEl && root.contains(targetEl)) {
        var owner = targetEl.closest ? targetEl.closest("[data-panel]") : null;
        if (owner) {
          var ownerKey = owner.getAttribute("data-panel");
          if (ownerKey && isAvailableTab(ownerKey)) activeTab = ownerKey;
        }
        applyState();
        targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
    }
    activeTab = tabs.length ? tabs[0].getAttribute("data-tab") : "genere";
    applyState();
  }

  root.addEventListener("beforematch", function (e) {
    var panel = e.target && e.target.closest ? e.target.closest("[data-panel]") : null;
    if (!panel) return;
    var key = panel.getAttribute("data-panel");
    if (key && isAvailableTab(key)) setTab(key, true);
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
