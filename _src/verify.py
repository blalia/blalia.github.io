#!/usr/bin/env python3
"""Validazione completa del sito statico generato in blalia.github.io."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
SITE_DIR = SRC_DIR.parent
DATA_DIR = SRC_DIR / "data"

LANGUAGES = json.loads((DATA_DIR / "languages.json").read_text(encoding="utf-8"))
GROUPS_DATA = json.loads((DATA_DIR / "groups.json").read_text(encoding="utf-8"))

EXPECTED_GROUP_URLS = (
    [g["url"] for g in GROUPS_DATA["community_general"]]
    + [g["url"] for g in GROUPS_DATA["community_learn"]]
    + [r["comm_url"] for r in GROUPS_DATA["regions"]]
    + [g["url"] for g in GROUPS_DATA["chat_general"]]
    + [r["chat_url"] for r in GROUPS_DATA["regions"]]
)

VOID_TAGS = {"meta", "link", "source", "img", "hr", "br", "input"}


class PageValidator(HTMLParser):
    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.stack = []
        self.errors = []
        self.html_attrs = {}
        self.hreflangs = []
        self.local_refs = []
        self.ai_note_found = False
        self.ai_note_hidden = False
        self.ai_note_href = None
        self.lang_select_found = False
        self.lang_banner_found = False
        self.lang_script_found = False
        self.groups_script_found = False
        self.rules_script_found = False
        self.inclusion_script_found = False
        self.access_tab_hidden = False
        self.access_panel_hidden = False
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

        if tag == "html":
            self.html_attrs = attr_dict
        elif tag == "link":
            if attr_dict.get("rel") == "alternate" and "hreflang" in attr_dict:
                self.hreflangs.append((attr_dict["hreflang"], attr_dict.get("href", "")))
            elif attr_dict.get("rel") == "stylesheet":
                self.local_refs.append(attr_dict.get("href", ""))
        elif tag == "meta":
            if "content" in attr_dict and (
                attr_dict.get("name") in ("description",)
                or attr_dict.get("property") in ("og:title", "og:description")
            ):
                self.meta_contents.append(attr_dict["content"])
        elif tag == "input":
            for k in ("placeholder", "aria-label"):
                if k in attr_dict:
                    self.meta_contents.append(attr_dict[k])
        elif tag == "button":
            if "aria-label" in attr_dict:
                self.meta_contents.append(attr_dict["aria-label"])
            if attr_dict.get("data-tab") == "accessibilita":
                self.access_tab_hidden = "hidden" in attr_dict
        elif tag == "section" and attr_dict.get("data-panel") == "accessibilita":
            self.access_panel_hidden = "hidden" in attr_dict
        elif tag == "source" and "srcset" in attr_dict:
            self.local_refs.append(attr_dict["srcset"])
        elif tag == "img" and "src" in attr_dict:
            self.local_refs.append(attr_dict["src"])
        elif tag == "script" and "src" in attr_dict:
            self.local_refs.append(attr_dict["src"])
            if attr_dict["src"].endswith("lang.js") and "defer" in attr_dict:
                self.lang_script_found = True
            if attr_dict["src"].endswith("groups.js") and "defer" in attr_dict:
                self.groups_script_found = True
            if attr_dict["src"].endswith("rules.js") and "defer" in attr_dict:
                self.rules_script_found = True
            if attr_dict["src"].endswith("inclusione.js") and "defer" in attr_dict:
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
            if cls == "topbar__logo":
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
            if not href.startswith("http") and not href.startswith("#") and not href.startswith("tg://"):
                self.local_refs.append(href)
            if self.in_ai_note and attr_dict.get("hreflang") == "it":
                self.ai_note_href = href

    def handle_endtag(self, tag):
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
        self.text_chunks.append(data)


def check_page(
    path: Path,
    expected_lang: str,
    expected_dir: str,
    expected_root: str,
    expected_page: str,
    expect_ai_hidden: bool,
    expected_ai_href: str,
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

    expected_logo_href = expected_root if expected_root else "./"
    if v.logo_href != expected_logo_href:
        errs.append(f"topbar__logo href={v.logo_href!r}, expected {expected_logo_href!r}")

    if expected_page == "":
        expected_cta = "gruppi/"
        expected_nav = [("./", "page"), ("gruppi/", None), ("regole/", None), ("inclusione/", None)]
    elif expected_page == "gruppi/":
        expected_cta = "https://t.me/Gruppi"
        expected_nav = [("../", None), ("./", "page"), ("../regole/", None), ("../inclusione/", None)]
    elif expected_page == "regole/":
        expected_cta = "../gruppi/"
        expected_nav = [("../", None), ("../gruppi/", None), ("./", "page"), ("../inclusione/", None)]
    else:
        expected_cta = "../gruppi/"
        expected_nav = [("../", None), ("../gruppi/", None), ("../regole/", None), ("./", "page")]

    if v.cta_href != expected_cta:
        errs.append(f"topbar__cta href={v.cta_href!r}, expected {expected_cta!r}")
    if v.nav_links != expected_nav:
        errs.append(f"topbar__nav={v.nav_links!r}, expected {expected_nav!r}")

    if expected_page == "gruppi/":
        if not v.groups_script_found:
            errs.append("Missing <script src='...groups.js' defer>")
        if v.group_card_urls != EXPECTED_GROUP_URLS:
            errs.append(f"group_card_urls mismatch (got {len(v.group_card_urls)}, expected {len(EXPECTED_GROUP_URLS)})")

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
        if not v.access_tab_hidden:
            errs.append("Tab accessibilita should be hidden")
        if not v.access_panel_hidden:
            errs.append("Panel accessibilita should be hidden")

    all_visible = "\n".join(v.text_chunks + v.meta_contents)
    if "'" in all_visible:
        errs.append("Straight apostrophe (') found in rendered text or meta/aria content")
    if re.search(r"\{\{?[a-z0-9_]+\}?\}", all_visible):
        errs.append(f"Unresolved placeholder found: {re.findall(r'\{\{?[a-z0-9_]+\}?\}', all_visible)}")

    for ref in v.local_refs:
        clean_ref = ref.split("#", 1)[0]
        if not clean_ref:
            continue
        target = (path.parent / clean_ref).resolve()
        if not target.exists():
            errs.append(f"Broken relative reference: {ref!r} -> {target}")

    return errs


def main() -> None:
    all_errors = {}

    for rel, args in [
        ("index.html", ("it", "ltr", "", "", True, "../")),
        ("gruppi/index.html", ("it", "ltr", "../", "gruppi/", True, "./")),
        ("regole/index.html", ("it", "ltr", "../", "regole/", True, "./")),
        ("inclusione/index.html", ("it", "ltr", "../", "inclusione/", False, None)),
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
            errs = ["Missing file"] if not p.exists() else check_page(p, bcp47, d, root_p, page_s, False, ai_h)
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

    assert (SITE_DIR / "groups.js").exists(), "groups.js missing"
    assert (SITE_DIR / "rules.js").exists(), "rules.js missing"
    assert (SITE_DIR / "inclusione.js").exists(), "inclusione.js missing"

    print(f"Verificati 412 file HTML (103 Home + 103 Gruppi + 103 Regole + 103 Inclusione) + lang.js + groups.js + rules.js + inclusione.js.")
    print(f"Cartelle root: {len(actual_dirs)} (mancanti: {len(missing_dirs)}, impreviste: {len(extra_dirs)})")
    print(f"File con errori: {len(all_errors)}")
    for k, v in all_errors.items():
        print(f"  {k}: {v}")

    assert not all_errors and not missing_dirs and not extra_dirs, "Verifica fallita!"
    print("TUTTI I CONTROLLI SUPERATI AL 100%!")


if __name__ == "__main__":
    main()
