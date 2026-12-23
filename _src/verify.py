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

BASE_URL = "https://blalia.github.io"

VOID_TAGS = {"meta", "link", "source", "img", "hr", "br", "input"}


class PageValidator(HTMLParser):
    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.stack = []
        self.errors = []
        self.html_attrs = {}
        self.hreflangs = []
        self.canonical_url = None
        self.og_url = None
        self.og_image = None
        self.csp_content = None
        self.robots_content = None
        self.stylesheets = []
        self.in_json_ld = False
        self.json_ld_chunks = []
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
            rel = attr_dict.get("rel", "")
            if rel == "alternate" and "hreflang" in attr_dict:
                self.hreflangs.append((attr_dict["hreflang"], attr_dict.get("href", "")))
            elif rel == "canonical":
                self.canonical_url = attr_dict.get("href", "")
            elif rel == "stylesheet":
                href = attr_dict.get("href", "")
                self.stylesheets.append(href)
                self.local_refs.append(href)
            elif rel in ("icon", "apple-touch-icon"):
                self.local_refs.append(attr_dict.get("href", ""))
        elif tag == "meta":
            if attr_dict.get("http-equiv", "").lower() == "content-security-policy":
                self.csp_content = attr_dict.get("content", "")
            if attr_dict.get("name", "").lower() == "robots":
                self.robots_content = attr_dict.get("content", "")
            if attr_dict.get("property") == "og:url":
                self.og_url = attr_dict.get("content", "")
            if attr_dict.get("property") == "og:image":
                self.og_image = attr_dict.get("content", "")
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
        elif tag == "script":
            if attr_dict.get("type") == "application/ld+json":
                self.in_json_ld = True
            elif "src" in attr_dict:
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
            if not href.startswith("http") and not href.startswith("#") and not href.startswith("tg://") and not href.startswith("mailto:"):
                self.local_refs.append(href)
            if self.in_ai_note and attr_dict.get("hreflang") == "it":
                self.ai_note_href = href

    def handle_endtag(self, tag):
        if tag == "script" and self.in_json_ld:
            self.in_json_ld = False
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

    expected_iso_prefix = "" if expected_lang == "it" else f"{path.relative_to(SITE_DIR).parts[0]}/"
    expected_canonical = f"{BASE_URL}/{expected_iso_prefix}{expected_page}"
    if v.canonical_url != expected_canonical:
        errs.append(f"canonical={v.canonical_url!r}, expected {expected_canonical!r}")
    if v.og_url != expected_canonical:
        errs.append(f"og:url={v.og_url!r}, expected {expected_canonical!r}")
    if v.og_image != f"{BASE_URL}/og-image.jpg":
        errs.append(f"og:image={v.og_image!r}, expected {BASE_URL}/og-image.jpg")
    if not v.csp_content:
        errs.append("Missing <meta http-equiv='Content-Security-Policy'>")
    elif "frame-ancestors" in v.csp_content.lower():
        errs.append("frame-ancestors must not appear in <meta> CSP")
    if not any(s.endswith("style.min.css") for s in v.stylesheets):
        errs.append(f"Missing style.min.css in stylesheets: {v.stylesheets}")
    has_intl_css = any(s.endswith("noto-intl.min.css") for s in v.stylesheets)
    if expected_lang == "it" and has_intl_css:
        errs.append("Italian page must not load noto-intl.min.css")
    if expected_lang != "it" and not has_intl_css:
        errs.append("Non-Italian page must load noto-intl.min.css")
    needs_cjk = expected_lang.split("-")[0].lower() in ("zh", "yue", "ja", "ko")
    has_cjk_css = any(s.endswith("noto-cjk.min.css") for s in v.stylesheets)
    if needs_cjk and not has_cjk_css:
        errs.append("CJK page must load noto-cjk.min.css")
    if not needs_cjk and has_cjk_css:
        errs.append("Non-CJK page must not load noto-cjk.min.css")
    if not v.json_ld_chunks:
        errs.append("Missing JSON-LD script")
    else:
        try:
            ld = json.loads("".join(v.json_ld_chunks))
            if not expected_page:
                if "@graph" not in ld:
                    errs.append("Home JSON-LD missing @graph")
            elif ld.get("@type") != "BreadcrumbList":
                errs.append(f"Subpage JSON-LD expected BreadcrumbList, got {ld.get('@type')!r}")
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
        if not v.access_tab_hidden:
            errs.append("Tab accessibilita should be hidden")
        if not v.access_panel_hidden:
            errs.append("Panel accessibilita should be hidden")

    all_visible = "\n".join(v.text_chunks + v.meta_contents)
    if "'" in all_visible:
        errs.append("Straight apostrophe (') found in rendered text or meta/aria content")
    leftover = re.findall(r"\{\{?[a-z0-9_]+\}?\}", all_visible)
    if leftover:
        errs.append(f"Unresolved placeholder found: {leftover}")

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

    # Canonical Community URL checks on groups.json
    groups_raw = (DATA_DIR / "groups.json").read_text(encoding="utf-8")
    for old_url in LEGACY_COMMUNITY_URLS:
        assert old_url not in groups_raw, f"Legacy URL still in groups.json: {old_url}"
    for new_url in CANONICAL_COMMUNITY_URLS:
        assert new_url in groups_raw, f"Canonical URL missing from groups.json: {new_url}"

    # Minified CSS checks
    for min_name in ("style.min.css", "noto-intl.min.css", "noto-cjk.min.css"):
        p = SITE_DIR / min_name
        assert p.exists(), f"{min_name} missing"
        css_txt = p.read_text(encoding="utf-8")
        assert css_txt.count("{") == css_txt.count("}"), f"Unbalanced braces in {min_name}"
        if min_name == "style.min.css":
            assert '"Source Sans 3 Fallback"' in css_txt, "style.min.css missing Source Sans 3 Fallback"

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
    if not priv_v.csp_content or "frame-ancestors" in priv_v.csp_content.lower():
        priv_errs.append("privacy CSP meta missing or contains frame-ancestors")
    if "'" in "\n".join(priv_v.text_chunks + priv_v.meta_contents):
        priv_errs.append("Straight apostrophe in privacy/index.html")
    for ref in priv_v.local_refs:
        target = (priv_path.parent / ref.split("#", 1)[0]).resolve()
        if not target.exists():
            priv_errs.append(f"Broken ref in privacy/index.html: {ref!r}")
    if priv_errs:
        all_errors["privacy/index.html"] = priv_errs

    print(f"Verificati 412 file HTML (103 Home + 103 Gruppi + 103 Regole + 103 Inclusione) + privacy/index.html + CSS minificati + lang.js + groups.js + rules.js + inclusione.js.")
    print(f"Cartelle root: {len(actual_dirs)} (mancanti: {len(missing_dirs)}, impreviste: {len(extra_dirs)})")
    print(f"File con errori: {len(all_errors)}")
    for k, v in all_errors.items():
        print(f"  {k}: {v}")

    assert not all_errors and not missing_dirs and not extra_dirs, "Verifica fallita!"
    print("TUTTI I CONTROLLI SUPERATI AL 100%!")


if __name__ == "__main__":
    main()
