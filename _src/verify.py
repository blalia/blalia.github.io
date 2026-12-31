#!/usr/bin/env python3
"""Validazione completa del sito statico generato in blalia.github.io."""

import base64
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
SITE_DIR = SRC_DIR.parent
DATA_DIR = SRC_DIR / "data"
LOCALES_DIR = DATA_DIR / "locales"

LANGUAGES = json.loads((DATA_DIR / "languages.json").read_text(encoding="utf-8"))
GROUPS_DATA = json.loads((DATA_DIR / "groups.json").read_text(encoding="utf-8"))

EXPECTED_GROUP_URLS = (
    [g["url"] for g in GROUPS_DATA["community_general"]]
    + [g["url"] for g in GROUPS_DATA["community_learn"]]
    + [r["comm_url"] for r in GROUPS_DATA["regions"]]
    + [g["url"] for g in GROUPS_DATA["chat_general"]]
    + [r["chat_url"] for r in GROUPS_DATA["regions"]]
)

CANONICAL_COMMUNITY_URLS = {
    "https://t.me/+B68U0jKyIo1lNGMy", "https://t.me/+TtR9Qvi3f_U5Mjky",
    "https://t.me/+BzsrNFTV-5xhNzVi", "https://t.me/+JPk6EtTqyzozMzk0",
    "https://t.me/+0lJiwusowThkMTcy", "https://t.me/+YzyY5c9HUrljYjJi",
    "https://t.me/+VvyNAG4fMnw2ODky", "https://t.me/+NxP9tIw8Zho1OGMy",
    "https://t.me/+w5NCSdvU_GYxNTcy", "https://t.me/+XwWRJkDvEnxiYjhi",
    "https://t.me/+tb5lOtUKVt5jODJi", "https://t.me/+0spDk7AJ0x41N2Yy",
    "https://t.me/+KqmmEZoT2hdjOWYy", "https://t.me/+tEtvpBWvTDRhZmZi",
    "https://t.me/+7RVPJLsvvbJkZWUy", "https://t.me/+2ZRArYUMJec3NmYy",
    "https://t.me/+b7lkgklUOdI3YmMy", "https://t.me/+CfwWV2QNdwgwOGRi",
    "https://t.me/+oF5aYqYUsoU5YmFi", "https://t.me/+QZbLH2nNHk9hZDcy",
    "https://t.me/+Hu7fCbtPJdthNjMy", "https://t.me/+bIIjsDr5YzgwOTdi",
    "https://t.me/+jUDDF1Sb9KZiMWFi", "https://t.me/+SQxMs0zFhCUyOTky",
}

LEGACY_COMMUNITY_URLS = {
    "https://t.me/+chXcd-weI9E5ZDgy", "https://t.me/+A1Y16b8Zxc5lOGVi",
    "https://t.me/+_PeWwngM5Pk2ZGFi", "https://t.me/+2B-AG773k8djNGM0",
    "https://t.me/+MojOXE-zp_o2Njky", "https://t.me/+bXLT6jsz9WIwODIy",
    "https://t.me/+aiofEA7PB19jZmYy", "https://t.me/+6wpUeefAq0k4NzEy",
    "https://t.me/+pG3tNkKK-4s4YmMy", "https://t.me/+H5VTXg_Zd-I1MDky",
    "https://t.me/+KClvgaT4wvtjYjgy", "https://t.me/+aiYYZZ4S9gszMjEy",
    "https://t.me/+A_v1YitTCqcxM2Ji", "https://t.me/+f9i2W73OLC4wNGM6",
    "https://t.me/+X92ZZbjdUKNhNWQy", "https://t.me/+WrcOouiRXpc5ZmMy",
    "https://t.me/+k6wDNxXMpclmYzg6", "https://t.me/+iXOQLdJz8X43M2Fi",
    "https://t.me/+npVIpS_AfqtiMGMy", "https://t.me/+iwiN-Rqd9rs0MDZi",
    "https://t.me/+OrX2Ku0lRVk3ODBi", "https://t.me/+wMOZHoZKaXk1NGYy",
    "https://t.me/+-nqDVgubkTg0NTIy", "https://t.me/+x26jU6oLttgwMDFi",
}

CJK_FILE_BY_BCP47 = {
    "zh-hans": "noto-cjk-sc.min.css",
    "zh-hant": "noto-cjk-tc.min.css",
    "yue": "noto-cjk-hk.min.css",
    "ja": "noto-cjk-jp.min.css",
    "ko": "noto-cjk-kr.min.css",
}

EXPECTED_TOC_IDS = [
    # genere (14)
    "perche", "dimensioni", "sesso", "identita", "espressione", "affermazione",
    "orientamenti", "altre-attrazioni", "modelli-relazionali", "termini-trasversali",
    "faq", "pronomi", "su-blalia", "fonti",
    # accessibilita (9)
    "acc-perche", "acc-modello", "acc-neuro", "acc-disabilita", "acc-chat",
    "acc-incontri", "acc-faq", "acc-su-blalia", "acc-fonti",
    # culture (8)
    "cul-perche", "cul-stili", "cul-lingua", "cul-nomi", "cul-incontri",
    "cul-faq", "cul-su-blalia", "cul-fonti",
    # confini (8)
    "cnf-perche", "cnf-battuta", "cnf-chat", "cnf-dalvivo", "cnf-bystander",
    "cnf-faq", "cnf-su-blalia", "cnf-fonti",
]
EXPECTED_INCLUSION_TABS = ("genere", "accessibilita", "culture", "confini")

BASE_URL = "https://blalia.github.io"
VOID_TAGS = {"meta", "link", "source", "img", "hr", "br", "input"}


def _parse_base_ranges() -> list[tuple[int, int]]:
    css_text = (SITE_DIR / "style.css").read_text(encoding="utf-8")
    ranges: list[tuple[int, int]] = []
    for m in re.finditer(r"unicode-range:\s*([^;]+);", css_text):
        for part in m.group(1).split(","):
            part = part.strip().upper().replace("U+", "")
            if not part:
                continue
            if "-" in part:
                a, b = part.split("-", 1)
                ranges.append((int(a, 16), int(b, 16)))
            elif "?" in part:
                ranges.append((int(part.replace("?", "0"), 16), int(part.replace("?", "F"), 16)))
            else:
                v = int(part, 16)
                ranges.append((v, v))
    return ranges


BASE_RANGES = _parse_base_ranges()


def locale_needs_intl(iso3: str) -> bool:
    if not iso3:
        return False
    loc = json.loads((LOCALES_DIR / f"{iso3}.json").read_text(encoding="utf-8"))
    for section in loc.values():
        for val in section.values():
            for ch in val:
                cp = ord(ch)
                if cp > 0x20 and not any(a <= cp <= b for a, b in BASE_RANGES):
                    return True
    return False


class PageValidator(HTMLParser):
    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.stack = []
        self.errors = []
        self.html_attrs = {}
        self.ids = set()
        self.dup_ids = []
        self.hreflangs = []
        self.canonical_url = None
        self.og_url = None
        self.og_image = None
        self.og_locale = None
        self.twitter_card = None
        self.csp_content = None
        self.referrer_content = None
        self.robots_content = None
        self.manifest_href = None
        self.stylesheets = []
        self.style_before_hreflang = None
        self.seen_hreflang = False
        self.in_json_ld = False
        self.json_ld_chunks = []
        self.in_spec_rules = False
        self.spec_rules_chunks = []
        self.local_refs = []
        self.skip_link_found = False
        self.main_h1_found = False
        self.ai_note_found = False
        self.ai_note_hidden = False
        self.ai_note_href = None
        self.lang_select_found = False
        self.lang_banner_found = False
        self.lang_script_found = False
        self.groups_script_found = False
        self.rules_script_found = False
        self.inclusion_script_found = False
        self.inclusion_tabs = {}
        self.inclusion_panels = set()
        self.logo_href = None
        self.cta_href = None
        self.nav_links = []
        self.group_card_urls = []
        self.has_privacy_link = False
        self.has_bot_link = False
        self.has_faq_link = False
        self.in_ai_note = False
        self.in_nav = False
        self.text_chunks = []
        self.meta_contents = []

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        if tag not in VOID_TAGS:
            self.stack.append(tag)
        if "id" in attr_dict:
            if attr_dict["id"] in self.ids:
                self.dup_ids.append(attr_dict["id"])
            self.ids.add(attr_dict["id"])

        if tag == "html":
            self.html_attrs = attr_dict
        elif tag == "h1" and attr_dict.get("id") == "main-content":
            self.main_h1_found = True
        elif tag == "link":
            rel = attr_dict.get("rel", "")
            href = attr_dict.get("href", "")
            if rel == "alternate" and "hreflang" in attr_dict:
                self.seen_hreflang = True
                self.hreflangs.append((attr_dict["hreflang"], href))
            elif rel == "canonical":
                self.canonical_url = href
            elif rel == "manifest":
                self.manifest_href = href
                self.local_refs.append(href)
            elif rel == "stylesheet":
                self.stylesheets.append(href)
                self.local_refs.append(href)
                if href.endswith("style.min.css") and self.style_before_hreflang is None:
                    self.style_before_hreflang = not self.seen_hreflang
            elif rel == "preload":
                self.local_refs.append(href)
            elif rel in ("icon", "apple-touch-icon"):
                self.local_refs.append(href)
        elif tag == "meta":
            if attr_dict.get("http-equiv", "").lower() == "content-security-policy":
                self.csp_content = attr_dict.get("content", "")
            if attr_dict.get("name", "").lower() == "referrer":
                self.referrer_content = attr_dict.get("content", "")
            if attr_dict.get("name", "").lower() == "robots":
                self.robots_content = attr_dict.get("content", "")
            if attr_dict.get("name") == "twitter:card":
                self.twitter_card = attr_dict.get("content", "")
            if attr_dict.get("property") == "og:url":
                self.og_url = attr_dict.get("content", "")
            if attr_dict.get("property") == "og:image":
                self.og_image = attr_dict.get("content", "")
            if attr_dict.get("property") == "og:locale":
                self.og_locale = attr_dict.get("content", "")
            if "content" in attr_dict and (
                attr_dict.get("name") in ("description", "twitter:title", "twitter:description", "twitter:image:alt")
                or attr_dict.get("property") in ("og:title", "og:description", "og:image:alt")
            ):
                self.meta_contents.append(attr_dict["content"])
        elif tag == "input":
            for k in ("placeholder", "aria-label"):
                if k in attr_dict:
                    self.meta_contents.append(attr_dict[k])
        elif tag == "button":
            if "aria-label" in attr_dict:
                self.meta_contents.append(attr_dict["aria-label"])
            if "data-tab" in attr_dict:
                self.inclusion_tabs[attr_dict["data-tab"]] = "hidden" in attr_dict
        elif tag == "section" and "data-panel" in attr_dict:
            self.inclusion_panels.add(attr_dict["data-panel"])
        elif tag == "source" and "srcset" in attr_dict:
            self.local_refs.append(attr_dict["srcset"])
        elif tag == "img" and "src" in attr_dict:
            self.local_refs.append(attr_dict["src"])
        elif tag == "script":
            stype = attr_dict.get("type", "")
            if stype == "application/ld+json":
                self.in_json_ld = True
            elif stype == "speculationrules":
                self.in_spec_rules = True
            elif "src" in attr_dict:
                self.local_refs.append(attr_dict["src"])
                if attr_dict["src"].endswith("lang.js") and "defer" in attr_dict:
                    self.lang_script_found = True
                if attr_dict["src"].endswith("groups.js") and "defer" in attr_dict:
                    self.groups_script_found = True
                if attr_dict["src"].endswith("rules.js") and "defer" in attr_dict:
                    self.rules_script_found = True
                if attr_dict["src"].split("?", 1)[0].endswith("inclusione.js") and "defer" in attr_dict:
                    self.inclusion_script_found = True
        elif tag == "select" and attr_dict.get("id") == "lang-select":
            self.lang_select_found = True
            if "aria-label" in attr_dict:
                self.meta_contents.append(attr_dict["aria-label"])
        elif tag == "nav":
            if "aria-label" in attr_dict:
                self.meta_contents.append(attr_dict["aria-label"])
            if attr_dict.get("class") == "topbar__nav":
                self.in_nav = True
        elif tag == "aside" and attr_dict.get("id") == "lang-banner":
            self.lang_banner_found = True
            if "hidden" not in attr_dict:
                self.errors.append("lang-banner should be hidden by default")
        elif tag == "aside" and attr_dict.get("class") == "ai-note":
            self.ai_note_found = True
            self.ai_note_hidden = "hidden" in attr_dict
            self.in_ai_note = True
        elif tag == "a":
            href = attr_dict.get("href", "")
            cls = attr_dict.get("class", "")
            if cls == "skip-link" and href == "#main-content":
                self.skip_link_found = True
            elif cls == "topbar__logo":
                self.logo_href = href
            elif cls == "topbar__cta":
                self.cta_href = href
            elif cls in ("group-card", "featured-card"):
                self.group_card_urls.append(href)
            if href == "tg://settings/privacy":
                self.has_privacy_link = True
            if href == "https://t.me/blaliabot":
                self.has_bot_link = True
            if href == "https://t.me/domandefrequenti":
                self.has_faq_link = True
            if self.in_nav:
                self.nav_links.append((href, attr_dict.get("aria-current")))
            if not href.startswith(("http", "#", "tg://", "mailto:")):
                self.local_refs.append(href)
            if self.in_ai_note and attr_dict.get("hreflang") == "it":
                self.ai_note_href = href

    def handle_endtag(self, tag):
        if tag == "script" and self.in_json_ld:
            self.in_json_ld = False
        if tag == "script" and self.in_spec_rules:
            self.in_spec_rules = False
        if tag == "aside" and self.in_ai_note:
            self.in_ai_note = False
        if tag == "nav" and self.in_nav:
            self.in_nav = False
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(
                f"Unbalanced closing tag </{tag}> (stack top: {self.stack[-1] if self.stack else None})"
            )
        else:
            self.stack.pop()

    def handle_data(self, data):
        if self.in_json_ld:
            self.json_ld_chunks.append(data)
            return
        if self.in_spec_rules:
            self.spec_rules_chunks.append(data)
            return
        self.text_chunks.append(data)


def resolve_ref(page_path: Path, ref: str) -> Path:
    clean = ref.split("#", 1)[0].split("?", 1)[0]
    if clean.startswith("/"):
        return (SITE_DIR / clean.lstrip("/")).resolve()
    return (page_path.parent / clean).resolve()


def check_page(
    path: Path,
    expected_lang: str,
    expected_dir: str,
    expected_root: str,
    expected_page: str,
    expect_ai_hidden: bool,
    expected_ai_href: str,
    iso3: str,
) -> list[str]:
    raw = path.read_text(encoding="utf-8")
    v = PageValidator(path)
    v.feed(raw)
    v.close()

    errs = list(v.errors)
    if v.stack:
        errs.append(f"Unclosed tags: {v.stack}")
    if v.html_attrs.get("lang") != expected_lang:
        errs.append(f"lang={v.html_attrs.get('lang')!r}, expected {expected_lang!r}")
    if v.html_attrs.get("dir") != expected_dir:
        errs.append(f"dir={v.html_attrs.get('dir')!r}, expected {expected_dir!r}")
    if v.html_attrs.get("data-root") != expected_root:
        errs.append(f"data-root={v.html_attrs.get('data-root')!r}, expected {expected_root!r}")
    if v.html_attrs.get("data-page") != expected_page:
        errs.append(f"data-page={v.html_attrs.get('data-page')!r}, expected {expected_page!r}")

    expected_iso_prefix = "" if not iso3 else f"{iso3}/"
    expected_canonical = f"{BASE_URL}/{expected_iso_prefix}{expected_page}"
    if v.canonical_url != expected_canonical:
        errs.append(f"canonical={v.canonical_url!r}, expected {expected_canonical!r}")
    if v.og_url != expected_canonical:
        errs.append(f"og:url={v.og_url!r}, expected {expected_canonical!r}")
    if v.og_image != f"{BASE_URL}/og-image.jpg":
        errs.append(f"og:image={v.og_image!r}, expected {BASE_URL}/og-image.jpg")
    if not v.og_locale:
        errs.append("Missing og:locale")
    if v.twitter_card != "summary_large_image":
        errs.append(f"twitter:card={v.twitter_card!r}")
    if not v.manifest_href:
        errs.append("Missing <link rel='manifest'>")
    if v.referrer_content != "strict-origin-when-cross-origin":
        errs.append(f"referrer={v.referrer_content!r}")
    if not v.skip_link_found:
        errs.append("Missing .skip-link to #main-content")
    if not v.main_h1_found:
        errs.append("Missing <h1 id='main-content'>")

    # CSP + Speculation Rules SHA-256 verification
    spec_text = "".join(v.spec_rules_chunks)
    if not spec_text:
        errs.append("Missing <script type='speculationrules'>")
    else:
        try:
            json.loads(spec_text)
        except json.JSONDecodeError as exc:
            errs.append(f"Invalid speculationrules JSON: {exc}")
        spec_hash = base64.b64encode(hashlib.sha256(spec_text.encode("utf-8")).digest()).decode("ascii")
        if not v.csp_content:
            errs.append("Missing CSP meta")
        else:
            if "frame-ancestors" in v.csp_content.lower():
                errs.append("frame-ancestors must not appear in <meta> CSP")
            if "trusted-types 'none'" not in v.csp_content:
                errs.append("CSP missing trusted-types 'none'")
            if f"'sha256-{spec_hash}'" not in v.csp_content:
                errs.append("CSP missing matching SHA-256 hash for speculationrules")

    # Critical stylesheet ordering & dynamic font CSS gating
    if not any(s.endswith("style.min.css") for s in v.stylesheets):
        errs.append(f"Missing style.min.css in stylesheets: {v.stylesheets}")
    if v.style_before_hreflang is not True:
        errs.append("style.min.css must appear before hreflang links")

    has_intl_css = any(s.endswith("noto-intl.min.css") for s in v.stylesheets)
    expect_intl = locale_needs_intl(iso3)
    if has_intl_css != expect_intl:
        errs.append(f"noto-intl.min.css present={has_intl_css}, expected {expect_intl}")

    expected_cjk = CJK_FILE_BY_BCP47.get(expected_lang.lower(), "")
    cjk_sheets = [s for s in v.stylesheets if "noto-cjk" in s]
    if expected_cjk:
        if len(cjk_sheets) != 1 or not cjk_sheets[0].endswith(expected_cjk):
            errs.append(f"CJK stylesheets={cjk_sheets!r}, expected only {expected_cjk!r}")
    elif cjk_sheets:
        errs.append(f"Unexpected CJK stylesheets on non-CJK page: {cjk_sheets!r}")

    # Enriched JSON-LD checks
    if not v.json_ld_chunks:
        errs.append("Missing JSON-LD script")
    else:
        try:
            ld = json.loads("".join(v.json_ld_chunks))
            graph = ld.get("@graph", [])
            types = {node.get("@type") for node in graph}
            if not expected_page:
                if not {"Organization", "WebSite", "WebPage"}.issubset(types):
                    errs.append(f"Home JSON-LD missing required types: {types}")
            elif expected_page == "gruppi/":
                if not {"CollectionPage", "BreadcrumbList"}.issubset(types):
                    errs.append(f"Groups JSON-LD missing required types: {types}")
                col = next((n for n in graph if n.get("@type") == "CollectionPage"), {})
                if col.get("mainEntity", {}).get("numberOfItems") != 47:
                    errs.append("Groups JSON-LD ItemList must contain 47 items")
            elif expected_page == "regole/":
                if not {"WebPage", "BreadcrumbList"}.issubset(types):
                    errs.append(f"Rules JSON-LD missing required types: {types}")
            elif expected_page == "inclusione/":
                if not {"Article", "FAQPage", "BreadcrumbList"}.issubset(types):
                    errs.append(f"Inclusion JSON-LD missing required types: {types}")
                faq = next((n for n in graph if n.get("@type") == "FAQPage"), {})
                if len(faq.get("mainEntity", [])) != 20:
                    errs.append(f"Inclusion JSON-LD FAQPage must contain 20 questions, got {len(faq.get('mainEntity', []))}")
        except json.JSONDecodeError as exc:
            errs.append(f"Invalid JSON-LD: {exc}")

    if len(v.hreflangs) != 104:
        errs.append(f"Expected 104 hreflang links, found {len(v.hreflangs)}")
    else:
        for _, url in v.hreflangs:
            if expected_page and not url.endswith("/" + expected_page):
                errs.append(f"Bad {expected_page} hreflang URL: {url}")
            if not expected_page and (
                url.endswith("/gruppi/") or url.endswith("/regole/") or url.endswith("/inclusione/")
            ):
                errs.append(f"Bad home hreflang URL: {url}")

    if not v.ai_note_found:
        errs.append("Missing <aside class='ai-note'>")
    elif v.ai_note_hidden != expect_ai_hidden:
        errs.append(f"ai-note hidden={v.ai_note_hidden}, expected {expect_ai_hidden}")
    if v.ai_note_href != expected_ai_href:
        errs.append(f"ai-note href={v.ai_note_href!r}, expected {expected_ai_href!r}")

    if not v.lang_select_found:
        errs.append("Missing #lang-select")
    if not v.lang_banner_found:
        errs.append("Missing #lang-banner")
    if not v.lang_script_found:
        errs.append("Missing <script src='...lang.js' defer>")

    if expected_page == "":
        expected_cta = "gruppi/"
        expected_home_href = "./"
        expected_nav = [("./", "page"), ("gruppi/", None), ("regole/", None), ("inclusione/", None)]
    elif expected_page == "gruppi/":
        expected_cta = "https://t.me/Gruppi"
        expected_home_href = "../"
        expected_nav = [("../", None), ("./", "page"), ("../regole/", None), ("../inclusione/", None)]
    elif expected_page == "regole/":
        expected_cta = "../gruppi/"
        expected_home_href = "../"
        expected_nav = [("../", None), ("../gruppi/", None), ("./", "page"), ("../inclusione/", None)]
    else:
        expected_cta = "../gruppi/"
        expected_home_href = "../"
        expected_nav = [("../", None), ("../gruppi/", None), ("../regole/", None), ("./", "page")]

    if v.logo_href != expected_home_href:
        errs.append(f"topbar__logo href={v.logo_href!r}, expected {expected_home_href!r}")
    if v.cta_href != expected_cta:
        errs.append(f"topbar__cta href={v.cta_href!r}, expected {expected_cta!r}")
    if v.nav_links != expected_nav:
        errs.append(f"topbar__nav={v.nav_links!r}, expected {expected_nav!r}")

    if expected_page == "gruppi/":
        if not v.groups_script_found:
            errs.append("Missing <script src='...groups.js' defer>")
        if v.group_card_urls != EXPECTED_GROUP_URLS:
            errs.append(f"group_card_urls mismatch (got {len(v.group_card_urls)}, expected {len(EXPECTED_GROUP_URLS)})")
        bad_legacy = [u for u in v.group_card_urls if u in LEGACY_COMMUNITY_URLS]
        if bad_legacy:
            errs.append(f"Legacy Community URLs found: {bad_legacy}")

    if expected_page == "regole/":
        if not v.rules_script_found:
            errs.append("Missing <script src='...rules.js' defer>")
        if not v.has_privacy_link:
            errs.append("Missing tg://settings/privacy link")
        if not v.has_bot_link:
            errs.append("Missing https://t.me/blaliabot link")
        if not v.has_faq_link:
            errs.append("Missing https://t.me/domandefrequenti link")

    if expected_page == "inclusione/":
        if not v.inclusion_script_found:
            errs.append("Missing <script src='...inclusione.js' defer>")
        for tab_name in EXPECTED_INCLUSION_TABS:
            if tab_name not in v.inclusion_tabs:
                errs.append(f"Missing inclusion tab button: {tab_name}")
            elif v.inclusion_tabs[tab_name]:
                errs.append(f"Inclusion tab button should be visible: {tab_name}")
            if tab_name not in v.inclusion_panels:
                errs.append(f"Missing inclusion panel: {tab_name}")
        if v.dup_ids:
            errs.append(f"Duplicate IDs found: {v.dup_ids}")
        missing_toc = [tid for tid in EXPECTED_TOC_IDS if tid not in v.ids]
        if missing_toc:
            errs.append(f"Missing TOC target IDs: {missing_toc}")

    all_visible = "\n".join(v.text_chunks + v.meta_contents)
    if "'" in all_visible:
        errs.append("Straight apostrophe (') found in rendered text or meta/aria content")
    leftover = re.findall(r"\{\{?[a-z0-9_]+\}?\}", all_visible)
    if leftover:
        errs.append(f"Unresolved placeholder found: {leftover}")

    for ref in v.local_refs:
        if not ref or ref.startswith("#"):
            continue
        target = resolve_ref(path, ref)
        if not target.exists():
            errs.append(f"Broken relative reference: {ref!r} -> {target}")

    return errs


def main() -> None:
    all_errors = {}

    for rel, args in [
        ("index.html", ("it", "ltr", "", "", True, "../", "")),
        ("gruppi/index.html", ("it", "ltr", "../", "gruppi/", True, "./", "")),
        ("regole/index.html", ("it", "ltr", "../", "regole/", True, "./", "")),
        ("inclusione/index.html", ("it", "ltr", "../", "inclusione/", False, None, "")),
    ]:
        errs = check_page(SITE_DIR / rel, *args)
        if errs:
            all_errors[rel] = errs

    for lang in LANGUAGES:
        iso3 = lang["iso3"]
        bcp47 = lang["bcp47"]
        d = lang["dir"]

        for rel, root_p, page_s, ai_h in [
            (f"{iso3}/index.html", "../", "", "../"),
            (f"{iso3}/gruppi/index.html", "../../", "gruppi/", "../../gruppi/"),
            (f"{iso3}/regole/index.html", "../../", "regole/", "../../regole/"),
            (f"{iso3}/inclusione/index.html", "../../", "inclusione/", "../../inclusione/"),
        ]:
            p = SITE_DIR / rel
            errs = ["Missing file"] if not p.exists() else check_page(p, bcp47, d, root_p, page_s, False, ai_h, iso3)
            if errs:
                all_errors[rel] = errs

    expected_dirs = {l["iso3"] for l in LANGUAGES} | {"gruppi", "regole", "inclusione", "privacy", "font", "_src"}
    actual_dirs = {d.name for d in SITE_DIR.iterdir() if d.is_dir() and not d.name.startswith(".")}
    extra_dirs = actual_dirs - expected_dirs
    missing_dirs = expected_dirs - actual_dirs

    lang_js = (SITE_DIR / "lang.js").read_text(encoding="utf-8")
    m = re.search(r"var LANGS = (\[.*?\]);", lang_js)
    assert m, "LANGS array not found in lang.js"
    langs_data = json.loads(m.group(1))
    assert len(langs_data) == 103
    for row in langs_data:
        for cell in row:
            assert "'" not in cell, f"Straight apostrophe in lang.js data: {row}"

    for js_name in ("groups.js", "rules.js", "inclusione.js", "404.js"):
        assert (SITE_DIR / js_name).exists(), f"{js_name} missing"

    assert not (SITE_DIR / ".github" / "workflows" / "static.yml").exists(), "Conflicting static.yml still exists"

    # Canonical Community URL checks on groups.json
    groups_raw = (DATA_DIR / "groups.json").read_text(encoding="utf-8")
    for old_url in LEGACY_COMMUNITY_URLS:
        assert old_url not in groups_raw, f"Legacy URL still in groups.json: {old_url}"
    for new_url in CANONICAL_COMMUNITY_URLS:
        assert new_url in groups_raw, f"Canonical URL missing from groups.json: {new_url}"

    # Minified CSS checks (including split CJK bundles)
    expected_css = (
        "style.min.css",
        "noto-intl.min.css",
        "noto-cjk-sc.min.css",
        "noto-cjk-tc.min.css",
        "noto-cjk-hk.min.css",
        "noto-cjk-jp.min.css",
        "noto-cjk-kr.min.css",
    )
    for min_name in expected_css:
        p = SITE_DIR / min_name
        assert p.exists(), f"{min_name} missing"
        css_txt = p.read_text(encoding="utf-8")
        assert css_txt.count("{") == css_txt.count("}"), f"Unbalanced braces in {min_name}"
        if min_name == "style.min.css":
            assert '"Source Sans 3 Fallback"' in css_txt, "style.min.css missing Source Sans 3 Fallback"
            assert '[hidden]:not([hidden="until-found"])' in css_txt, "style.min.css missing until-found guard"

    # SEO & PWA static files
    robots_txt = (SITE_DIR / "robots.txt").read_text(encoding="utf-8")
    assert f"Sitemap: {BASE_URL}/sitemap.xml" in robots_txt, "robots.txt missing sitemap URL"

    sm_root = ET.fromstring((SITE_DIR / "sitemap.xml").read_text(encoding="utf-8"))
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sm_locs = [el.text for el in sm_root.findall("s:url/s:loc", ns)]
    assert len(sm_locs) == 412, f"Expected 412 sitemap URLs, got {len(sm_locs)}"
    assert not any("/privacy/" in (u or "") for u in sm_locs), "sitemap.xml must not contain /privacy/"

    manifest = json.loads((SITE_DIR / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest.get("id") == "/", "manifest id must be /"
    for ic in manifest.get("icons", []):
        assert (SITE_DIR / ic["src"].lstrip("/")).exists(), f"Missing manifest icon: {ic['src']}"

    # 404.html checks
    err_path = SITE_DIR / "404.html"
    ev = PageValidator(err_path)
    ev.feed(err_path.read_text(encoding="utf-8"))
    ev.close()
    err404 = list(ev.errors)
    if ev.robots_content != "noindex, nofollow":
        err404.append(f"404 robots={ev.robots_content!r}")
    if not ev.csp_content or "trusted-types 'none'" not in ev.csp_content:
        err404.append("404 CSP missing trusted-types 'none'")
    if not ev.skip_link_found or not ev.main_h1_found:
        err404.append("404 missing skip-link or #main-content")
    if "'" in "\n".join(ev.text_chunks + ev.meta_contents):
        err404.append("Straight apostrophe in 404.html")
    for ref in ev.local_refs:
        if not ref.startswith("/"):
            err404.append(f"404 ref must be root-absolute: {ref!r}")
        elif not resolve_ref(err_path, ref).exists():
            err404.append(f"Broken ref in 404.html: {ref!r}")
    if err404:
        all_errors["404.html"] = err404

    # Static privacy/index.html checks
    priv_path = SITE_DIR / "privacy" / "index.html"
    priv_v = PageValidator(priv_path)
    priv_v.feed(priv_path.read_text(encoding="utf-8"))
    priv_v.close()
    priv_errs = list(priv_v.errors)
    if priv_v.robots_content != "noindex, nofollow":
        priv_errs.append(f"privacy robots={priv_v.robots_content!r}")
    if not any(s.endswith("../style.min.css") for s in priv_v.stylesheets):
        priv_errs.append(f"privacy stylesheets={priv_v.stylesheets!r}")
    if not priv_v.csp_content or "frame-ancestors" in priv_v.csp_content.lower() or "trusted-types 'none'" not in priv_v.csp_content:
        priv_errs.append("privacy CSP meta invalid")
    if not priv_v.skip_link_found or not priv_v.main_h1_found:
        priv_errs.append("privacy missing skip-link or #main-content")
    if priv_v.referrer_content != "strict-origin-when-cross-origin":
        priv_errs.append(f"privacy referrer={priv_v.referrer_content!r}")
    if "'" in "\n".join(priv_v.text_chunks + priv_v.meta_contents):
        priv_errs.append("Straight apostrophe in privacy/index.html")
    for ref in priv_v.local_refs:
        target = resolve_ref(priv_path, ref)
        if not target.exists():
            priv_errs.append(f"Broken ref in privacy/index.html: {ref!r}")
    if priv_errs:
        all_errors["privacy/index.html"] = priv_errs

    print(
        "Verificati 412 file HTML + 404.html + privacy/index.html + robots.txt + sitemap.xml (412 URL) + "
        "manifest.webmanifest + CSS minificati (incl. 5 split CJK) + 5 file JS."
    )
    print(f"Cartelle root: {len(actual_dirs)} (mancanti: {len(missing_dirs)}, impreviste: {len(extra_dirs)})")
    print(f"File con errori: {len(all_errors)}")
    for k, v in all_errors.items():
        print(f"  {k}: {v}")

    assert not all_errors and not missing_dirs and not extra_dirs, "Verifica fallita!"
    print("TUTTI I CONTROLLI SUPERATI AL 100%!")


if __name__ == "__main__":
    main()
