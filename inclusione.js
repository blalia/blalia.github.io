(function () {
  "use strict";

  var root = document.querySelector("[data-inclusion]");
  if (!root) return;

  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var activeTab = "genere";

  function decodeHash(raw) {
    try {
      return decodeURIComponent(raw);
    } catch (e) {
      return raw;
    }
  }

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
    var raw = decodeHash((location.hash || "").replace(/^#/, ""));
    var h = raw.toLowerCase();
    if (h === "accessibilita" && isAvailableTab("accessibilita")) {
      activeTab = "accessibilita";
      applyState();
      return;
    }
    if (raw && h !== "genere") {
      var targetEl = document.getElementById(raw);
      if (targetEl && root.contains(targetEl)) {
        activeTab = "genere";
        applyState();
        targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
    }
    activeTab = "genere";
    applyState();
  }

  for (var i = 0; i < tabs.length; i++) {
    tabs[i].addEventListener("click", function () {
      setTab(this.getAttribute("data-tab"), true);
    });
  }

  window.addEventListener("hashchange", syncFromHash);
  syncFromHash();

  // Scrollspy ARIA sync for the 14-chapter guide TOC
  var toc = root.querySelector(".page-toc");
  if (!toc) return;
  var tocLinks = Array.prototype.slice.call(toc.querySelectorAll('a[href^="#"]'));
  if (!tocLinks.length) return;

  function setActiveTocLink(activeLink) {
    for (var i = 0; i < tocLinks.length; i++) {
      var link = tocLinks[i];
      var isCurrent = link === activeLink;
      link.classList.toggle("is-current", isCurrent);
      if (isCurrent) {
        link.setAttribute("aria-current", "location");
        if (toc.scrollWidth > toc.clientWidth) {
          try {
            link.scrollIntoView({ block: "nearest", inline: "nearest" });
          } catch (e) {}
        }
      } else {
        link.removeAttribute("aria-current");
      }
    }
  }

  var supportsScrollTargetGroup =
    typeof CSS !== "undefined" &&
    typeof CSS.supports === "function" &&
    CSS.supports("scroll-target-group", "auto");

  if (supportsScrollTargetGroup) {
    var syncAriaCurrent = function () {
      var currentLink = toc.querySelector("a:target-current");
      if (currentLink) setActiveTocLink(currentLink);
    };
    syncAriaCurrent();
    document.addEventListener("scrollend", syncAriaCurrent);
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
      setActiveTocLink(tocLinks[0]);
      var observer = new IntersectionObserver(
        function (entries) {
          for (var k = 0; k < entries.length; k++) {
            if (entries[k].isIntersecting) {
              var active = linkById[entries[k].target.id];
              if (active) setActiveTocLink(active);
            }
          }
        },
        { rootMargin: "-15% 0px -70% 0px", threshold: 0 }
      );
      for (var m = 0; m < sections.length; m++) {
        observer.observe(sections[m]);
      }
    }
  }
})();
