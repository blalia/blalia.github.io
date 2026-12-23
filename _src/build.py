#!/usr/bin/env python3
"""Generatore statico per blalia.github.io (zero dipendenze esterne).

Legge i template HTML in _src/templates/ e i dati in _src/data/, generando:
- lang.js (selettore lingua + banner di suggerimento multipagina)
- 103 pagine Home (index.html + <iso3>/index.html)
- 103 pagine Gruppi (gruppi/index.html + <iso3>/gruppi/index.html)
- 103 pagine Regole (regole/index.html + <iso3>/regole/index.html)
- 103 pagine Inclusione (inclusione/index.html + <iso3>/inclusione/index.html)
"""

import html
import json
import re
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
SITE_DIR = SRC_DIR.parent
DATA_DIR = SRC_DIR / "data"
LOCALES_DIR = DATA_DIR / "locales"
TEMPLATES_DIR = SRC_DIR / "templates"
BASE_URL = "https://blalia.github.io"

LANGUAGES = json.loads((DATA_DIR / "languages.json").read_text(encoding="utf-8"))
GROUPS_DATA = json.loads((DATA_DIR / "groups.json").read_text(encoding="utf-8"))

TPL_HEAD = (TEMPLATES_DIR / "head.html").read_text(encoding="utf-8").rstrip("\n")
TPL_TOPBAR = (TEMPLATES_DIR / "topbar.html").read_text(encoding="utf-8").rstrip("\n")
TPL_FOOTER = (TEMPLATES_DIR / "footer.html").read_text(encoding="utf-8").rstrip("\n")
TPL_HOME = (TEMPLATES_DIR / "home.html").read_text(encoding="utf-8")
TPL_GROUPS = (TEMPLATES_DIR / "groups.html").read_text(encoding="utf-8")
TPL_RULES = (TEMPLATES_DIR / "rules.html").read_text(encoding="utf-8")
TPL_INCLUSION = (TEMPLATES_DIR / "inclusione.html").read_text(encoding="utf-8")

ITALIAN_LANG = {
    "native": "Italiano",
    "it": "Italiano",
    "iso3": "",
    "bcp47": "it",
    "dir": "ltr",
    "is_italian": True,
}


def render_template(template: str, ctx: dict[str, str]) -> str:
    out = template
    for key, val in ctx.items():
        out = out.replace("{{" + key + "}}", val)
    leftover = re.findall(r"\{\{[a-z0-9_]+\}\}", out)
    if leftover:
        raise ValueError(f"Unresolved template placeholders: {leftover}")
    return out


_CSS_TRIM_BEFORE = frozenset("{};,)")
_CSS_TRIM_AFTER = frozenset("{};,:(")


def _is_css_ident(ch: str) -> bool:
    return bool(ch) and (ch.isascii() and (ch.isalnum() or ch in "_-"))


def minify_css(src: str) -> str:
    out: list[str] = []
    i = 0
    n = len(src)
    last_was_space = False
    last_sig = ""
    last_non_ws_is_comment = False

    def push_char(ch: str) -> None:
        nonlocal last_was_space, last_sig, last_non_ws_is_comment
        out.append(ch)
        last_was_space = False
        last_sig = ch
        last_non_ws_is_comment = False

    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""

        if ch in ('"', "'"):
            if last_was_space and last_sig not in _CSS_TRIM_AFTER:
                out.append(" ")
            quote = ch
            s = [ch]
            i += 1
            while i < n:
                c = src[i]
                s.append(c)
                if c == "\\" and i + 1 < n:
                    i += 1
                    s.append(src[i])
                elif c == quote:
                    i += 1
                    break
                i += 1
            out.append("".join(s))
            last_was_space = False
            last_sig = quote
            last_non_ws_is_comment = False
            continue

        if ch == "/" and nxt == "*":
            end = src.find("*/", i + 2)
            if end == -1:
                raise ValueError("Unclosed CSS comment detected")
            comment = src[i : end + 2]
            if comment.startswith("/*!") or re.search(r"license|font awesome", comment, re.I):
                if last_was_space and out and last_sig not in "{};":
                    out.append(" ")
                out.append(comment.replace("\r\n", "\n"))
                last_was_space = False
                last_sig = "/"
                last_non_ws_is_comment = True
            else:
                next_char = src[end + 2] if end + 2 < n else ""
                if (
                    not last_was_space
                    and not last_non_ws_is_comment
                    and _is_css_ident(last_sig)
                    and _is_css_ident(next_char)
                ):
                    last_was_space = True
            i = end + 2
            continue

        if ch in " \t\n\r\f":
            if out and last_sig not in _CSS_TRIM_AFTER:
                last_was_space = True
            i += 1
            continue

        if ch == "}" and last_sig == ";" and not last_non_ws_is_comment:
            while out and out[-1] in (" ", ";"):
                out.pop()
            last_was_space = False
            push_char("}")
            i += 1
            continue

        if last_was_space:
            if ch not in _CSS_TRIM_BEFORE and last_sig not in _CSS_TRIM_AFTER:
                out.append(" ")
            last_was_space = False

        push_char(ch)
        i += 1

    return "".join(out).strip() + "\n"


def check_css_braces(css: str, label: str) -> None:
    depth = 0
    i = 0
    n = len(css)
    while i < n:
        ch = css[i]
        nxt = css[i + 1] if i + 1 < n else ""
        if ch in ('"', "'"):
            q = ch
            i += 1
            while i < n:
                if css[i] == "\\":
                    i += 2
                    continue
                if css[i] == q:
                    break
                i += 1
            i += 1
            continue
        if ch == "/" and nxt == "*":
            end = css.find("*/", i + 2)
            assert end != -1, f"{label}: commento CSS non chiuso"
            i = end + 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            assert depth >= 0, f"{label}: parentesi graffa chiusa in eccesso"
        i += 1
    assert depth == 0, f"{label}: parentesi graffe sbilanciate (depth={depth})"


def build_json_ld(lang: dict, active_page: str, canonical_url: str, page_name: str, home_label: str) -> str:
    lang_prefix = "" if lang.get("is_italian") else f"{lang['iso3']}/"
    home_url = f"{BASE_URL}/{lang_prefix}"
    if active_page == "home":
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Organization",
                    "@id": f"{BASE_URL}/#organization",
                    "name": "Blalia",
                    "url": f"{BASE_URL}/",
                    "foundingDate": "2016",
                    "logo": {
                        "@type": "ImageObject",
                        "url": f"{BASE_URL}/512.png",
                        "width": 512,
                        "height": 512,
                    },
                    "sameAs": [
                        "https://blalia.net/",
                        "https://t.me/Gruppi",
                        "https://t.me/RegoleGruppi",
                        "https://t.me/ParlaConBlalia",
                    ],
                },
                {
                    "@type": "WebSite",
                    "@id": f"{canonical_url}#website",
                    "url": canonical_url,
                    "name": "Blalia",
                    "inLanguage": lang["bcp47"],
                    "publisher": {"@id": f"{BASE_URL}/#organization"},
                },
            ],
        }
    else:
        payload = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": home_label, "item": home_url},
                {"@type": "ListItem", "position": 2, "name": page_name, "item": canonical_url},
            ],
        }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def esc_attr(s: str) -> str:
    return html.escape(s, quote=True)


def esc_text(s: str) -> str:
    return html.escape(s, quote=False)


def render_inline_strong(s: str) -> str:
    return (
        esc_text(s)
        .replace("{strong_open}", "<strong>")
        .replace("{strong_close}", "</strong>")
    )


def render_ai_note_block(ai_note: str, href: str, is_italian: bool, include_comment: bool = False) -> str:
    lang_attr = ' lang="it"' if is_italian else ""
    hidden_attr = " hidden" if is_italian else ""
    body = (
        esc_text(ai_note)
        .replace("{link_open}", f'<a href="{href}" hreflang="it"{lang_attr}>')
        .replace("{link_close}", "</a>")
    )
    comment = (
        "      <!-- Avviso traduzione: nella versione italiana resta nascosto.\n"
        "           Nelle versioni tradotte togliere l’attributo hidden e tradurre il testo. -->\n"
        if include_comment and is_italian
        else ""
    )
    return f'{comment}      <aside class="ai-note"{hidden_attr}>\n        <p>{body}</p>\n      </aside>'


def render_rules_page_link(s: str, href: str) -> str:
    return (
        esc_text(s)
        .replace("{link_open}", f'<a href="{href}">')
        .replace("{link_close}", "</a>")
    )


def render_contact_and_admin(s: str, is_rtl: bool) -> str:
    dir_attr = ' dir="ltr"' if is_rtl else ""
    contact_a = f'<a href="https://t.me/ParlaConBlalia"{dir_attr}>@ParlaConBlalia</a>'
    admin_code = f'<code class="inline-code"{dir_attr}>@admin</code>'
    report_code = f'<code class="inline-code"{dir_attr}>/report</code>'
    bot_a = f'<a href="https://t.me/blaliabot"{dir_attr}>@blaliabot</a>'
    appeal_code = f'<code class="inline-code"{dir_attr}>/ricorso</code>'
    chat_cmds = " · ".join(
        f'<code class="inline-code"{dir_attr}>{cmd}</code>'
        for cmd in ("#regole", "#gruppi", "#inclusione", "#aiuto")
    )
    faq_a = f'<a href="https://t.me/domandefrequenti"{dir_attr}>@domandefrequenti</a>'
    return (
        esc_text(s)
        .replace("{contact_link}", contact_a)
        .replace("{admin_tag}", admin_code)
        .replace("{report_cmd}", report_code)
        .replace("{bot_link}", bot_a)
        .replace("{appeal_cmd}", appeal_code)
        .replace("{chat_commands}", chat_cmds)
        .replace("{faq_link}", faq_a)
    )


def render_rich_text(s: str, is_rtl: bool) -> str:
    dir_attr = ' dir="ltr"' if is_rtl else ""
    contact_a = f'<a href="https://t.me/ParlaConBlalia"{dir_attr}>@ParlaConBlalia</a>'
    admin_code = f'<code class="inline-code"{dir_attr}>@admin</code>'
    return (
        esc_text(s)
        .replace("{strong_open}", "<strong>")
        .replace("{strong_close}", "</strong>")
        .replace("{em_open}", "<em>")
        .replace("{em_close}", "</em>")
        .replace("{contact_link}", contact_a)
        .replace("{admin_tag}", admin_code)
    )


def render_source_link(s: str, href: str) -> str:
    return (
        esc_text(s)
        .replace("{strong_open}", "<strong>")
        .replace("{strong_close}", "</strong>")
        .replace("{link_open}", f'<a href="{esc_attr(href)}" rel="noopener">')
        .replace("{link_close}", "</a>")
    )


def render_source_two_links(s: str, href1: str, href2: str) -> str:
    return (
        esc_text(s)
        .replace("{strong_open}", "<strong>")
        .replace("{strong_close}", "</strong>")
        .replace("{link1_open}", f'<a href="{esc_attr(href1)}" rel="noopener">')
        .replace("{link1_close}", "</a>")
        .replace("{link2_open}", f'<a href="{esc_attr(href2)}" rel="noopener">')
        .replace("{link2_close}", "</a>")
    )


def render_inclusion_ai_note(inc: dict[str, str], is_italian: bool, is_rtl: bool) -> str:
    if is_italian:
        body = render_rich_text(inc["ai_note_it"], is_rtl)
    else:
        body = (
            esc_text(inc["ai_note_translated"])
            .replace("{link_open}", '<a href="../../inclusione/" hreflang="it">')
            .replace("{link_close}", "</a>")
        )
    return f'      <aside class="ai-note">\n        <p>{body}</p>\n      </aside>'


def render_privacy_link(s: str) -> str:
    return (
        esc_text(s)
        .replace("{privacy_link_open}", '<a href="tg://settings/privacy">')
        .replace("{privacy_link_close}", "</a>")
    )


def render_footer_links(s: str, is_rtl: bool) -> str:
    dir_attr = ' dir="ltr"' if is_rtl else ""
    contacts_a = f'<a href="https://t.me/ParlaConBlalia"{dir_attr}>@ParlaConBlalia</a>'
    return esc_text(s).replace("{contacts_link}", contacts_a)


def render_rtl_token(s: str, token: str, is_rtl: bool) -> str:
    escaped = esc_text(s)
    if is_rtl:
        return escaped.replace(token, f'<bdi dir="ltr">{token}</bdi>', 1)
    return escaped


def build_hreflang_block(page_slug: str = "") -> str:
    lines = [f'  <link rel="alternate" hreflang="it" href="{BASE_URL}/{page_slug}">']
    for lang in LANGUAGES:
        lines.append(
            f'  <link rel="alternate" hreflang="{lang["bcp47"]}" href="{BASE_URL}/{lang["iso3"]}/{page_slug}">'
        )
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{BASE_URL}/{page_slug}">')
    return "\n".join(lines)


def load_locale(iso3: str) -> dict:
    filename = "ita.json" if not iso3 else f"{iso3}.json"
    return json.loads((LOCALES_DIR / filename).read_text(encoding="utf-8"))


def build_lang_js(locales: dict[str, dict]) -> str:
    it_ui = locales[""]["ui"]
    entries = [
        ["", "it", "Italiano", "ltr", it_ui["lang_label"], it_ui["banner_cta"], it_ui["banner_close"]]
    ]
    for lang in LANGUAGES:
        ui = locales[lang["iso3"]]["ui"]
        entries.append([
            lang["iso3"],
            lang["bcp47"],
            lang["native"],
            lang["dir"],
            ui["lang_label"],
            ui["banner_cta"],
            ui["banner_close"],
        ])

    entries_json = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    return f"""(function () {{
  "use strict";

  var LANGS = {entries_json};
  var STORAGE_KEY = "blalia_lang_chosen";
  var docEl = document.documentElement;
  var currentLang = (docEl.lang || "it").toLowerCase();
  var rootPrefix = docEl.getAttribute("data-root");
  if (rootPrefix === null) rootPrefix = currentLang === "it" ? "" : "../";
  var pageSlug = docEl.getAttribute("data-page") || "";
  var isFile = location.protocol === "file:";

  var byBcp = Object.create(null);
  for (var i = 0; i < LANGS.length; i++) {{
    byBcp[LANGS[i][1].toLowerCase()] = LANGS[i];
  }}

  function urlFor(iso) {{
    var path = rootPrefix + (iso ? iso + "/" : "") + pageSlug;
    if (!path) path = "./";
    return isFile ? path + "index.html" : path;
  }}

  function markChosen() {{
    try {{ sessionStorage.setItem(STORAGE_KEY, "1"); }} catch (e) {{}}
  }}

  function wasChosen() {{
    try {{ return sessionStorage.getItem(STORAGE_KEY) === "1"; }} catch (e) {{ return false; }}
  }}

  function cameFromSameSite() {{
    if (!document.referrer) return false;
    try {{
      var ref = new URL(document.referrer);
      return ref.origin === location.origin && ref.pathname !== location.pathname;
    }} catch (e) {{
      return false;
    }}
  }}

  function matchLang(raw) {{
    if (!raw) return null;
    var tag = raw.toLowerCase().replace(/_/g, "-");
    if (byBcp[tag]) return byBcp[tag];
    if (tag === "nb" || tag.indexOf("nb-") === 0) return byBcp["no"];
    if (tag === "nn" || tag.indexOf("nn-") === 0) return byBcp["nn"];
    if (tag === "pt-br" || tag.indexOf("pt-br-") === 0) return byBcp["pt-br"];
    if (tag === "pt" || tag.indexOf("pt-") === 0) return byBcp["pt-pt"];
    if (tag === "yue" || tag.indexOf("yue-") === 0 || tag === "zh-yue") return byBcp["yue"];
    if (tag.indexOf("zh-hant") === 0 || tag === "zh-tw" || tag === "zh-hk" || tag === "zh-mo") return byBcp["zh-hant"];
    if (tag === "zh" || tag.indexOf("zh-") === 0) return byBcp["zh-hans"];
    if (tag === "sr" || tag.indexOf("sr-") === 0) return byBcp["sr-latn"];
    if (tag === "cnr" || tag.indexOf("cnr-") === 0) return byBcp["cnr-latn"];
    if (tag === "kk" || tag.indexOf("kk-") === 0) return byBcp["kk-latn"];
    if (tag === "tl" || tag.indexOf("tl-") === 0) return byBcp["fil"];
    if (tag === "iw" || tag.indexOf("iw-") === 0) return byBcp["he"];
    if (tag === "in" || tag.indexOf("in-") === 0) return byBcp["id"];
    if (tag === "mo" || tag.indexOf("mo-") === 0) return byBcp["ro"];
    var base = tag.split("-")[0];
    return byBcp[base] || null;
  }}

  // 1. Populate language selector in the topbar
  var select = document.getElementById("lang-select");
  if (select) {{
    var frag = document.createDocumentFragment();
    for (var j = 0; j < LANGS.length; j++) {{
      var item = LANGS[j];
      var opt = document.createElement("option");
      opt.value = item[0];
      opt.textContent = item[2];
      if (item[1].toLowerCase() === currentLang) opt.selected = true;
      frag.appendChild(opt);
    }}
    select.textContent = "";
    select.appendChild(frag);
    select.addEventListener("change", function () {{
      markChosen();
      location.href = urlFor(select.value);
    }});
  }}

  // 2. Respect explicit clicks on the AI-note link to the Italian original
  var aiLink = document.querySelector(".ai-note a");
  if (aiLink) {{
    aiLink.addEventListener("click", markChosen);
  }}

  // 3. Discreet language suggestion banner based on navigator.languages
  var banner = document.getElementById("lang-banner");
  if (!banner || wasChosen() || cameFromSameSite()) return;

  var prefs = navigator.languages && navigator.languages.length
    ? navigator.languages
    : (navigator.language ? [navigator.language] : []);

  var suggested = null;
  for (var k = 0; k < prefs.length; k++) {{
    var m = matchLang(prefs[k]);
    if (m) {{
      suggested = m;
      break;
    }}
  }}

  if (!suggested || suggested[1].toLowerCase() === currentLang) return;

  banner.lang = suggested[1];
  banner.dir = suggested[3];
  banner.setAttribute("aria-label", suggested[4]);

  var inner = document.createElement("div");
  inner.className = "lang-banner__inner";

  var link = document.createElement("a");
  link.className = "lang-banner__link";
  link.href = urlFor(suggested[0]);
  link.hreflang = suggested[1];
  link.addEventListener("click", markChosen);

  var text = document.createElement("span");
  text.textContent = suggested[5];
  var arrow = document.createElement("span");
  arrow.setAttribute("aria-hidden", "true");
  arrow.textContent = suggested[3] === "rtl" ? "\\u2190" : "\\u2192";
  link.appendChild(text);
  link.appendChild(arrow);

  var closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.className = "lang-banner__close";
  closeBtn.setAttribute("aria-label", suggested[6]);
  closeBtn.textContent = "\\u00d7";
  closeBtn.addEventListener("click", function () {{
    markChosen();
    banner.hidden = true;
  }});

  inner.appendChild(link);
  inner.appendChild(closeBtn);
  banner.textContent = "";
  banner.appendChild(inner);
  banner.hidden = false;
}})();
"""


def render_common_partials(lang: dict, loc: dict, active_page: str, root_prefix: str, hreflang_block: str):
    is_rtl = lang["dir"] == "rtl"
    home = loc["home"]
    groups = loc["groups"]
    rules = loc["rules"]
    inc = loc["inclusione"]
    ui = loc["ui"]

    if active_page == "home":
        title = home["title"]
        meta_desc = home["meta_description"]
        og_desc = home["og_description"]
        og_type = "article"
        extra_scripts = ""
        home_href, groups_href, rules_href, inclusion_href = "./", "gruppi/", "regole/", "inclusione/"
        cta_href = "gruppi/"
    elif active_page == "groups":
        title = groups["groups_title"]
        meta_desc = groups["groups_meta_description"]
        og_desc = groups["groups_og_description"]
        og_type = "website"
        extra_scripts = f'\n<script src="{root_prefix}groups.js" defer></script>'
        home_href, groups_href, rules_href, inclusion_href = "../", "./", "../regole/", "../inclusione/"
        cta_href = "https://t.me/Gruppi"
    elif active_page == "rules":
        title = rules["rules_title"]
        meta_desc = rules["rules_meta_description"]
        og_desc = rules["rules_og_description"]
        og_type = "article"
        extra_scripts = f'\n<script src="{root_prefix}rules.js" defer></script>'
        home_href, groups_href, rules_href, inclusion_href = "../", "../gruppi/", "./", "../inclusione/"
        cta_href = "../gruppi/"
    else:
        title = inc["inc_title"]
        meta_desc = inc["inc_meta_description"]
        og_desc = inc["inc_og_description"]
        og_type = "article"
        extra_scripts = f'\n<script src="{root_prefix}inclusione.js" defer></script>'
        home_href, groups_href, rules_href, inclusion_href = "../", "../gruppi/", "../regole/", "./"
        cta_href = "../gruppi/"

    is_italian = bool(lang.get("is_italian"))
    lang_prefix = "" if is_italian else f"{lang['iso3']}/"
    page_rel = (
        ""
        if active_page == "home"
        else ("gruppi/" if active_page == "groups" else ("regole/" if active_page == "rules" else "inclusione/"))
    )
    canonical_url = f"{BASE_URL}/{lang_prefix}{page_rel}"
    crumb_label = (
        groups["nav_groups"]
        if active_page == "groups"
        else (rules["nav_rules"] if active_page == "rules" else inc["nav_inclusion"])
    )
    needs_cjk = lang["bcp47"].split("-")[0].lower() in ("zh", "yue", "ja", "ko")
    head_html = render_template(TPL_HEAD, {
        "title": esc_text(title),
        "meta_description": esc_attr(meta_desc),
        "canonical_url": esc_attr(canonical_url),
        "og_title": esc_attr(title),
        "og_description": esc_attr(og_desc),
        "og_type": og_type,
        "hreflang_block": hreflang_block,
        "root_prefix": root_prefix,
        "intl_css_link": f'\n  <link rel="stylesheet" href="{root_prefix}noto-intl.min.css">' if not is_italian else "",
        "cjk_css_link": f'\n  <link rel="stylesheet" href="{root_prefix}noto-cjk.min.css">' if needs_cjk else "",
        "json_ld": build_json_ld(lang, active_page, canonical_url, crumb_label, rules["nav_home"]),
    })

    topbar_html = render_template(TPL_TOPBAR, {
        "logo_href": root_prefix if root_prefix else "./",
        "root_prefix": root_prefix,
        "nav_label": esc_attr(groups["nav_label"]),
        "home_href": home_href,
        "home_current": ' aria-current="page"' if active_page == "home" else "",
        "nav_home": esc_text(rules["nav_home"]),
        "groups_href": groups_href,
        "groups_current": ' aria-current="page"' if active_page == "groups" else "",
        "nav_groups": esc_text(groups["nav_groups"]),
        "rules_href": rules_href,
        "rules_current": ' aria-current="page"' if active_page == "rules" else "",
        "nav_rules": esc_text(rules["nav_rules"]),
        "inclusion_href": inclusion_href,
        "inclusion_current": ' aria-current="page"' if active_page == "inclusione" else "",
        "nav_inclusion": esc_text(inc["nav_inclusion"]),
        "lang_label": esc_attr(ui["lang_label"]),
        "iso_value": esc_attr(lang["iso3"]),
        "native_name": esc_text(lang["native"]),
        "cta_href": cta_href,
        "cta_text": esc_text(home["topbar_cta"]),
    })

    footer_html = render_template(TPL_FOOTER, {
        "nav_label": esc_attr(groups["nav_label"]),
        "home_href": home_href,
        "nav_home": esc_text(rules["nav_home"]),
        "groups_href": groups_href,
        "nav_groups": esc_text(groups["nav_groups"]),
        "rules_href": rules_href,
        "nav_rules": esc_text(rules["nav_rules"]),
        "inclusion_href": inclusion_href,
        "nav_inclusion": esc_text(inc["nav_inclusion"]),
        "footer_links": render_footer_links(home["footer_links"], is_rtl),
        "footer_since": esc_text(home["footer_since"]),
        "root_prefix": root_prefix,
        "extra_scripts": extra_scripts,
    })

    return head_html, topbar_html, footer_html


def render_home_page(lang: dict, loc: dict, hreflang_block: str) -> str:
    is_italian = bool(lang.get("is_italian"))
    is_rtl = lang["dir"] == "rtl"
    root_prefix = "" if is_italian else "../"
    home = loc["home"]

    head_html, topbar_html, footer_html = render_common_partials(
        lang, loc, "home", root_prefix, hreflang_block
    )

    return render_template(TPL_HOME, {
        "bcp47": lang["bcp47"],
        "dir": lang["dir"],
        "root_prefix": root_prefix,
        "head": head_html,
        "topbar": topbar_html,
        "footer": footer_html,
        "h1": esc_text(home["h1"]),
        "subtitle": esc_text(home["subtitle"]),
        "ai_note_block": render_ai_note_block(home["ai_note"], "../", is_italian, include_comment=True),
        "p1": esc_text(home["p1"]),
        "p2": esc_text(home["p2"]),
        "p3": esc_text(home["p3"]),
        "h2_community": esc_text(home["h2_community"]),
        "p4": esc_text(home["p4"]),
        "p5": esc_text(home["p5"]),
        "li_the_club": render_inline_strong(home["li_the_club"]),
        "li_quasi_quasi": render_inline_strong(home["li_quasi_quasi"]),
        "li_italia": render_inline_strong(home["li_italia"]),
        "p6": esc_text(home["p6"]),
        "p7": esc_text(home["p7"]),
        "blockquote": esc_text(home["blockquote"]),
        "h2_group_chat": esc_text(home["h2_group_chat"]),
        "p8": esc_text(home["p8"]),
        "p9": esc_text(home["p9"]),
        "p10": esc_text(home["p10"]),
        "h2_learn_italian": esc_text(home["h2_learn_italian"]),
        "p11": esc_text(home["p11"]),
        "p12": render_inline_strong(home["p12"]),
        "h2_summary": esc_text(home["h2_summary"]),
        "dt_community": esc_text(home["dt_community"]),
        "dd_community": esc_text(home["dd_community"]),
        "dt_group_chat": esc_text(home["dt_group_chat"]),
        "dd_group_chat": esc_text(home["dd_group_chat"]),
        "dt_learn_italian": esc_text(home["dt_learn_italian"]),
        "dd_learn_italian": esc_text(home["dd_learn_italian"]),
        "h2_for_whom": esc_text(home["h2_for_whom"]),
        "p13": esc_text(home["p13"]),
        "h2_start": esc_text(home["h2_start"]),
        "p14": esc_text(home["p14"]),
        "btn_open_gruppi": render_rtl_token(home["btn_open_gruppi"], "@Gruppi", is_rtl),
        "link_visit_site": render_rtl_token(home["link_visit_site"], "blalia.net", is_rtl),
    })


def render_group_card(name: str, desc: str, url: str, is_rtl: bool, is_italian_geo: bool, is_page_italian: bool) -> str:
    arrow = "↖" if is_rtl else "↗"
    search_val = esc_attr(f"{name} {desc}")
    if is_italian_geo and not is_page_italian:
        name_html = f'<bdi lang="it">{esc_text(name)}</bdi>'
        desc_html = f'<bdi lang="it">{esc_text(desc)}</bdi>'
    elif is_rtl and name in ("The Club", "Quasi Quasi", "Italia"):
        name_html = f'<bdi dir="ltr">{esc_text(name)}</bdi>'
        desc_html = esc_text(desc)
    else:
        name_html = esc_text(name)
        desc_html = esc_text(desc)

    return (
        f'          <a class="group-card" href="{esc_attr(url)}" rel="noopener" data-search="{search_val}">\n'
        f'            <span class="group-card__top">\n'
        f'              <span class="group-card__name">{name_html}</span>\n'
        f'              <span class="group-card__arrow" aria-hidden="true">{arrow}</span>\n'
        f'            </span>\n'
        f'            <p class="group-card__desc">{desc_html}</p>\n'
        f'          </a>'
    )


def render_featured_learn_card(name: str, desc: str, url: str, badge: str, cta: str, is_rtl: bool) -> str:
    arrow = "↖" if is_rtl else "↗"
    search_val = esc_attr(f"{name} {desc} italiano")
    return (
        f'        <a class="featured-card" href="{esc_attr(url)}" rel="noopener" data-search="{search_val}">\n'
        f'          <span class="featured-card__body">\n'
        f'            <span class="featured-card__badge">{esc_text(badge)}</span>\n'
        f'            <span class="featured-card__name">{esc_text(name)}</span>\n'
        f'            <p class="featured-card__desc">{esc_text(desc)}</p>\n'
        f'          </span>\n'
        f'          <span class="featured-card__cta">{esc_text(cta)} <span aria-hidden="true">{arrow}</span></span>\n'
        f'        </a>'
    )


def render_groups_page(lang: dict, loc: dict, hreflang_block: str) -> str:
    is_italian = bool(lang.get("is_italian"))
    is_rtl = lang["dir"] == "rtl"
    root_prefix = "../" if is_italian else "../../"
    ai_href = "./" if is_italian else "../../gruppi/"
    home = loc["home"]
    groups = loc["groups"]

    head_html, topbar_html, footer_html = render_common_partials(
        lang, loc, "groups", root_prefix, hreflang_block
    )

    comm_general_cards = "\n".join(
        render_group_card(g["name"], groups[g["desc_key"]], g["url"], is_rtl, False, is_italian)
        for g in GROUPS_DATA["community_general"]
    )
    learn = GROUPS_DATA["community_learn"][0]
    comm_learn_card = render_featured_learn_card(
        home[learn["name_key"]],
        groups[learn["desc_key"]],
        learn["url"],
        groups["badge_learn"],
        groups["cta_open_telegram"],
        is_rtl,
    )
    comm_local_cards = "\n".join(
        render_group_card(r["name"], r["provinces"], r["comm_url"], is_rtl, True, is_italian)
        for r in GROUPS_DATA["regions"]
    )
    chat_general_cards = "\n".join(
        render_group_card(g["name"], groups[g["desc_key"]], g["url"], is_rtl, False, is_italian)
        for g in GROUPS_DATA["chat_general"]
    )
    chat_local_cards = "\n".join(
        render_group_card(r["name"], r["provinces"], r["chat_url"], is_rtl, True, is_italian)
        for r in GROUPS_DATA["regions"]
    )

    return render_template(TPL_GROUPS, {
        "bcp47": lang["bcp47"],
        "dir": lang["dir"],
        "root_prefix": root_prefix,
        "head": head_html,
        "topbar": topbar_html,
        "footer": footer_html,
        "groups_h1": esc_text(groups["groups_h1"]),
        "groups_subtitle": esc_text(groups["groups_subtitle"]),
        "groups_lang_note": esc_text(groups["groups_lang_note"]).replace(
            "{learn_link}",
            f'<a href="#impara" data-jump-learn>{esc_text(home["dt_learn_italian"])}</a>',
        ),
        "ai_note_block": render_ai_note_block(home["ai_note"], ai_href, is_italian, include_comment=False),
        "card_comm_tag": esc_text(groups["card_comm_tag"]),
        "dt_community": esc_text(home["dt_community"]),
        "card_comm_summary": esc_text(groups["card_comm_summary"]),
        "card_chat_tag": esc_text(groups["card_chat_tag"]),
        "dt_group_chat": esc_text(home["dt_group_chat"]),
        "card_chat_summary": esc_text(groups["card_chat_summary"]),
        "filter_label": esc_attr(groups["filter_label"]),
        "jump_community": esc_text(groups["jump_community"]),
        "jump_chat": esc_text(groups["jump_chat"]),
        "tab_all": esc_text(groups["tab_all"]),
        "search_placeholder": esc_attr(groups["search_placeholder"]),
        "search_label": esc_attr(groups["search_label"]),
        "search_clear": esc_attr(groups["search_clear"]),
        "search_empty": esc_text(groups["search_empty"]),
        "comm_h2": esc_text(groups["comm_h2"]),
        "comm_multi": esc_text(groups["comm_multi"]),
        "comm_sub_general": esc_text(groups["comm_sub_general"]),
        "comm_general_cards": comm_general_cards,
        "comm_sub_learn": esc_text(groups["comm_sub_learn"]),
        "comm_learn_card": comm_learn_card,
        "comm_sub_local": esc_text(groups["comm_sub_local"]),
        "comm_local_cards": comm_local_cards,
        "comm_rules": render_rules_page_link(groups["comm_rules"], "../regole/#community"),
        "switch_to_chat": esc_text(groups["switch_to_chat"]),
        "chat_h2": esc_text(groups["chat_h2"]),
        "chat_multi": esc_text(groups["chat_multi"]),
        "chat_sub_general": esc_text(groups["chat_sub_general"]),
        "chat_general_cards": chat_general_cards,
        "chat_sub_local": esc_text(groups["chat_sub_local"]),
        "chat_local_cards": chat_local_cards,
        "chat_rules": render_rules_page_link(groups["chat_rules"], "../regole/#chat"),
        "switch_to_comm": esc_text(groups["switch_to_comm"]),
        "dir_arrow": "←" if is_rtl else "→",
    })


def render_rules_page(lang: dict, loc: dict, hreflang_block: str) -> str:
    is_italian = bool(lang.get("is_italian"))
    is_rtl = lang["dir"] == "rtl"
    root_prefix = "../" if is_italian else "../../"
    ai_href = "./" if is_italian else "../../regole/"
    home = loc["home"]
    rules = loc["rules"]

    head_html, topbar_html, footer_html = render_common_partials(
        lang, loc, "rules", root_prefix, hreflang_block
    )

    return render_template(TPL_RULES, {
        "bcp47": lang["bcp47"],
        "dir": lang["dir"],
        "root_prefix": root_prefix,
        "head": head_html,
        "topbar": topbar_html,
        "footer": footer_html,
        "rules_h1": esc_text(rules["rules_h1"]),
        "rules_subtitle": esc_text(rules["rules_subtitle"]),
        "ai_note_block": render_ai_note_block(home["ai_note"], ai_href, is_italian, include_comment=False),
        "common_h2": esc_text(rules["common_h2"]),
        "common_account_title": esc_text(rules["common_account_title"]),
        "common_account_text": render_contact_and_admin(rules["common_account_text"], is_rtl),
        "common_respect_title": esc_text(rules["common_respect_title"]),
        "common_respect_text": render_rules_page_link(rules["common_respect_text"], "../inclusione/"),
        "common_spam_title": esc_text(rules["common_spam_title"]),
        "common_spam_text": esc_text(rules["common_spam_text"]),
        "common_staff_title": esc_text(rules["common_staff_title"]),
        "common_staff_text": render_contact_and_admin(rules["common_staff_text"], is_rtl),
        "common_staff_tools": render_contact_and_admin(rules["common_staff_tools"], is_rtl),
        "rules_filter_label": esc_attr(rules["rules_filter_label"]),
        "dt_community": esc_text(home["dt_community"]),
        "dt_group_chat": esc_text(home["dt_group_chat"]),
        "dt_learn_italian": esc_text(home["dt_learn_italian"]),
        "rules_tab_all": esc_text(rules["rules_tab_all"]),
        "r_comm_h2": esc_text(rules["r_comm_h2"]),
        "r_comm_lead": esc_text(rules["r_comm_lead"]),
        "r_comm_intro_title": esc_text(rules["r_comm_intro_title"]),
        "r_comm_intro_p": esc_text(rules["r_comm_intro_p"]),
        "r_comm_intro_b1": esc_text(rules["r_comm_intro_b1"]),
        "r_comm_intro_b2": esc_text(rules["r_comm_intro_b2"]),
        "r_comm_intro_b3": esc_text(rules["r_comm_intro_b3"]),
        "r_comm_intro_note": esc_text(rules["r_comm_intro_note"]),
        "r_comm_profile_title": esc_text(rules["r_comm_profile_title"]),
        "r_comm_profile_p": esc_text(rules["r_comm_profile_p"]),
        "r_comm_profile_b1": render_privacy_link(rules["r_comm_profile_b1"]),
        "r_comm_profile_b2": esc_text(rules["r_comm_profile_b2"]),
        "r_comm_profile_b3": esc_text(rules["r_comm_profile_b3"]),
        "r_comm_part_title": esc_text(rules["r_comm_part_title"]),
        "r_comm_part_b1": esc_text(rules["r_comm_part_b1"]),
        "r_comm_part_b2": esc_text(rules["r_comm_part_b2"]),
        "r_comm_part_b3": esc_text(rules["r_comm_part_b3"]),
        "r_comm_part_b4": esc_text(rules["r_comm_part_b4"]),
        "r_chat_h2": esc_text(rules["r_chat_h2"]),
        "r_chat_lead": esc_text(rules["r_chat_lead"]),
        "r_chat_scope_title": esc_text(rules["r_chat_scope_title"]),
        "r_chat_scope_p": esc_text(rules["r_chat_scope_p"]),
        "r_chat_part_title": esc_text(rules["r_chat_part_title"]),
        "r_chat_part_b1": esc_text(rules["r_chat_part_b1"]),
        "r_chat_part_b2": esc_text(rules["r_chat_part_b2"]),
        "r_chat_part_b3": esc_text(rules["r_chat_part_b3"]),
        "r_learn_h2": esc_text(rules["r_learn_h2"]),
        "r_learn_lead": esc_text(rules["r_learn_lead"]),
        "r_learn_core_title": esc_text(rules["r_learn_core_title"]),
        "r_learn_b1": esc_text(rules["r_learn_b1"]),
        "r_learn_b2": esc_text(rules["r_learn_b2"]),
        "r_learn_b3": esc_text(rules["r_learn_b3"]),
        "r_learn_b4": esc_text(rules["r_learn_b4"]),
        "r_learn_topics_title": esc_text(rules["r_learn_topics_title"]),
        "r_topic_intro_name": esc_text(rules["r_topic_intro_name"]),
        "r_topic_intro_desc": esc_text(rules["r_topic_intro_desc"]),
        "r_topic_a_name": esc_text(rules["r_topic_a_name"]),
        "r_topic_a_desc": esc_text(rules["r_topic_a_desc"]),
        "r_topic_b_name": esc_text(rules["r_topic_b_name"]),
        "r_topic_b_desc": esc_text(rules["r_topic_b_desc"]),
        "rules_cta_text": esc_text(rules["rules_cta_text"]),
        "rules_cta_btn": esc_text(rules["rules_cta_btn"]),
        "dir_arrow": "←" if is_rtl else "→",
    })


def render_inclusion_page(lang: dict, loc: dict, hreflang_block: str) -> str:
    is_italian = bool(lang.get("is_italian"))
    is_rtl = lang["dir"] == "rtl"
    root_prefix = "../" if is_italian else "../../"
    inc = loc["inclusione"]

    head_html, topbar_html, footer_html = render_common_partials(
        lang, loc, "inclusione", root_prefix, hreflang_block
    )

    rich_keys = [
        "g_dim_1", "g_dim_2", "g_dim_3", "g_dim_4", "g_dim_5", "g_dim_note", "g_dim_closing",
        "g_s1_b1", "g_s1_b2",
        "g_s2_cis", "g_s2_trans", "g_s2_nb", "g_s2_nb_agender", "g_s2_nb_fluid",
        "g_s2_nb_multi", "g_s2_nb_demi", "g_s2_nb_queer", "g_s2_cult",
        "g_s3_p", "g_s3_mfa", "g_s3_gnc", "g_s3_femboy", "g_s3_tomboy", "g_s3_bf", "g_s3_cd", "g_s3_drag",
        "g_s4_p1", "g_s4_social", "g_s4_med", "g_s4_legal", "g_s4_dysphoria", "g_s4_euphoria", "g_s4_tf_tm",
        "g_s5_p", "g_s5_etero", "g_s5_omo", "g_s5_flex", "g_s5_bi", "g_s5_pan", "g_s5_omni_poli",
        "g_s5_abro", "g_s5_andro_gine", "g_s5_sapio", "g_s5_allo", "g_s5_ace_head", "g_s5_ace",
        "g_s5_demi", "g_s5_gray_ace", "g_s5_allorom", "g_s5_aro_head", "g_s5_aro",
        "g_s5_demirom", "g_s5_gray_rom", "g_s5_aroace",
        "g_s6_estetica", "g_s6_sensuale", "g_s6_platonica", "g_s6_intellettuale", "g_s6_p2",
        "g_s7_mono", "g_s7_enm", "g_s7_poli", "g_s7_aperta", "g_s7_anarchia", "g_s7_qpr",
        "g_s8_lgbtqia", "g_s8_queer", "g_s8_questioning", "g_s8_ally",
        "g_faq_a1", "g_faq_a2", "g_faq_a3", "g_faq_a4", "g_faq_a5", "g_faq_a6", "g_faq_a7", "g_faq_a8",
        "g_lang_p", "g_lang_b1", "g_lang_b2", "g_lang_b3",
        "g_blalia_b1", "g_blalia_b2", "g_blalia_b3", "g_blalia_b4",
        "g_blalia_b5", "g_blalia_b6", "g_blalia_b7", "g_blalia_b8",
        "a_p2",
    ]
    plain_keys = [
        "inc_h1", "inc_subtitle", "inc_tab_gender", "inc_tab_access",
        "g_h2", "g_why_title", "g_why_p1", "g_why_p2", "g_method_title", "g_method_p",
        "g_dim_title", "g_dim_p1", "g_s1_title", "g_s2_title", "g_s2_p", "g_s3_title",
        "g_s4_title", "g_s4_p2", "g_s5_title", "g_s5_sex_h4", "g_s5_rom_h4",
        "g_s6_title", "g_s6_p1", "g_s7_title", "g_s7_p", "g_s8_title", "g_s8_p",
        "g_s8_other_title", "g_s8_other_p", "g_faq_title",
        "g_faq_q1", "g_faq_q2", "g_faq_q3", "g_faq_q4", "g_faq_q5", "g_faq_q6", "g_faq_q7", "g_faq_q8",
        "g_lang_title", "g_blalia_title", "g_blalia_p",
        "g_src_title", "g_src_p1", "g_src_note", "g_src_it_h4", "g_src_int_h4",
        "a_h2", "a_badge", "a_p1", "inc_cta_text", "inc_cta_btn",
    ]

    ctx = {
        "bcp47": lang["bcp47"],
        "dir": lang["dir"],
        "root_prefix": root_prefix,
        "head": head_html,
        "topbar": topbar_html,
        "footer": footer_html,
        "ai_note_block": render_inclusion_ai_note(inc, is_italian, is_rtl),
        "inc_filter_label": esc_attr(inc["inc_filter_label"]),
        "g_src_it_1": render_source_link(inc["g_src_it_1"], "https://www.infotrans.it/it-schede-8-glossario_transgender"),
        "g_src_it_2": render_source_link(inc["g_src_it_2"], "https://www.arcigay.it/wp-content/uploads/2023/10/Chi-Sono-io_Toolkit_Arcigay.pdf"),
        "g_src_it_3": render_source_link(inc["g_src_it_3"], "https://accademiadellacrusca.it/it/consulenza/un-asterisco-sul-genere/4018"),
        "g_src_int_1": render_source_link(inc["g_src_int_1"], "https://www.nationalacademies.org/read/26424/chapter/3"),
        "g_src_int_2": render_source_link(inc["g_src_int_2"], "https://www.psychiatry.org/patients-families/gender-dysphoria/what-is-gender-dysphoria"),
        "g_src_int_3": render_source_two_links(
            inc["g_src_int_3"],
            "https://www.aromanticism.org/it/termini-base",
            "https://www.aromanticism.org/en/attraction-relationship-terms",
        ),
        "g_src_int_4": render_source_link(inc["g_src_int_4"], "https://www.ihs.gov/lgbt/twospirit/"),
        "dir_arrow": "←" if is_rtl else "→",
    }
    for k in rich_keys:
        ctx[k] = render_rich_text(inc[k], is_rtl)
    for k in plain_keys:
        ctx[k] = esc_text(inc[k])

    return render_template(TPL_INCLUSION, ctx)


def main() -> None:
    locales: dict[str, dict] = {"": load_locale("")}
    for lang in LANGUAGES:
        locales[lang["iso3"]] = load_locale(lang["iso3"])

    for iso3, loc in locales.items():
        for section, mapping in loc.items():
            for k, v in mapping.items():
                assert "'" not in v, f"{iso3 or 'ita'}.{section}.{k}: apostrofo dritto (') non ammesso"

    home_hreflang = build_hreflang_block("")
    groups_hreflang = build_hreflang_block("gruppi/")
    rules_hreflang = build_hreflang_block("regole/")
    inclusion_hreflang = build_hreflang_block("inclusione/")

    lang_js = build_lang_js(locales)
    (SITE_DIR / "lang.js").write_text(lang_js, encoding="utf-8", newline="\n")

    # Italiano (root + /gruppi/ + /regole/ + /inclusione/)
    (SITE_DIR / "index.html").write_text(
        render_home_page(ITALIAN_LANG, locales[""], home_hreflang),
        encoding="utf-8",
        newline="\n",
    )
    for slug, fn, hl in [
        ("gruppi", render_groups_page, groups_hreflang),
        ("regole", render_rules_page, rules_hreflang),
        ("inclusione", render_inclusion_page, inclusion_hreflang),
    ]:
        d = SITE_DIR / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            fn(ITALIAN_LANG, locales[""], hl),
            encoding="utf-8",
            newline="\n",
        )

    # 102 traduzioni
    for lang in LANGUAGES:
        iso3 = lang["iso3"]
        loc = locales[iso3]

        lang_dir = SITE_DIR / iso3
        lang_dir.mkdir(parents=True, exist_ok=True)
        (lang_dir / "index.html").write_text(
            render_home_page(lang, loc, home_hreflang),
            encoding="utf-8",
            newline="\n",
        )

        for slug, fn, hl in [
            ("gruppi", render_groups_page, groups_hreflang),
            ("regole", render_rules_page, rules_hreflang),
            ("inclusione", render_inclusion_page, inclusion_hreflang),
        ]:
            d = lang_dir / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(
                fn(lang, loc, hl),
                encoding="utf-8",
                newline="\n",
            )

    css_stats = []
    for css_name in ("style.css", "noto-intl.css", "noto-cjk.css"):
        css_src = (SITE_DIR / css_name).read_text(encoding="utf-8")
        css_min = minify_css(css_src)
        min_name = css_name[:-4] + ".min.css"
        check_css_braces(css_min, min_name)
        if css_name == "style.css":
            assert '"Source Sans 3 Fallback"' in css_min, "style.min.css missing Source Sans 3 Fallback"
        (SITE_DIR / min_name).write_text(css_min, encoding="utf-8", newline="\n")
        css_stats.append(f"{min_name}={len(css_min.encode('utf-8'))}B")

    print(
        f"Build completata: CSS ({', '.join(css_stats)}) + lang.js ({len(lang_js.encode('utf-8'))} byte) + 412 pagine HTML (103 Home + 103 Gruppi + 103 Regole + 103 Inclusione)."
    )


if __name__ == "__main__":
    main()
