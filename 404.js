(function () {
  "use strict";

  var select = document.getElementById("lang-select");
  if (!select) return;

  var seg = (location.pathname || "/").split("/").filter(Boolean)[0] || "";
  if (!/^[a-z]{3}$/.test(seg)) return;

  var opts = select.options;
  var matched = false;
  for (var i = 0; i < opts.length; i++) {
    if (opts[i].value === seg) {
      opts[i].selected = true;
      matched = true;
      break;
    }
  }
  if (!matched) return;

  var links = document.querySelectorAll("[data-recover-slug]");
  for (var j = 0; j < links.length; j++) {
    var slug = links[j].getAttribute("data-recover-slug") || "";
    links[j].setAttribute("href", "/" + seg + "/" + slug);
  }
})();
