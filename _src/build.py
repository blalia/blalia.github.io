#!/usr/bin/env python3
"""Generatore statico per blalia.github.io (zero dipendenze esterne).

Legge i template HTML in _src/templates/ e i dati in _src/data/, generando:
- style.min.css, noto-intl.min.css, noto-cjk-{sc,tc,hk,jp,kr}.min.css
- lang.js (selettore lingua + banner di suggerimento multipagina)
- robots.txt, sitemap.xml, manifest.webmanifest, 404.html
- 103 pagine Home (index.html + <iso3>/index.html)
- 103 pagine Gruppi (gruppi/index.html + <iso3>/gruppi/index.html)
- 103 pagine Regole (regole/index.html + <iso3>/regole/index.html)
- 103 pagine Inclusione (inclusione/index.html + <iso3>/inclusione/index.html)
"""

import base64
import hashlib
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

SPEC_RULES_JSON = '{"prefetch":[{"where":{"and":[{"href_matches":"/*"},{"not":{"selector_matches":"[rel~=noopener]"}}]},"eagerness":"moderate"}]}'
SPEC_RULES_HASH = base64.b64encode(hashlib.sha256(SPEC_RULES_JSON.encode("utf-8")).digest()).decode("ascii")

ITALIAN_LANG = {
    "native": "Italiano",
    "it": "Italiano",
    "iso3": "",
    "bcp47": "it",
    "dir": "ltr",
    "is_italian": True,
}

CJK_FILE_BY_BCP47 = {
    "zh-hans": "noto-cjk-sc.min.css",
    "zh-hant": "noto-cjk-tc.min.css",
    "yue": "noto-cjk-hk.min.css",
    "ja": "noto-cjk-jp.min.css",
    "ko": "noto-cjk-kr.min.css",
}

CJK_FAMILY_TO_FILE = {
    "Noto Sans SC": "noto-cjk-sc.min.css",
    "Noto Sans TC": "noto-cjk-tc.min.css",
    "Noto Sans HK": "noto-cjk-hk.min.css",
    "Noto Sans JP": "noto-cjk-jp.min.css",
    "Noto Sans KR": "noto-cjk-kr.min.css",
}

FONT_PRELOAD_BY_BCP47 = {
    "bg": "font/source-sans-3-cyrillic.woff2",
    "ru": "font/source-sans-3-cyrillic.woff2",
    "uk": "font/source-sans-3-cyrillic.woff2",
    "be": "font/source-sans-3-cyrillic.woff2",
    "mk": "font/source-sans-3-cyrillic.woff2",
    "ky": "font/source-sans-3-cyrillic.woff2",
    "tg": "font/source-sans-3-cyrillic.woff2",
    "mn": "font/source-sans-3-cyrillic.woff2",
    "el": "font/source-sans-3-greek.woff2",
    "ar": "font/noto/noto-sans-arabic.woff2",
    "fa": "font/noto/noto-sans-arabic.woff2",
    "ur": "font/noto/noto-sans-arabic.woff2",
    "ps": "font/noto/noto-sans-arabic.woff2",
    "sd": "font/noto/noto-sans-arabic.woff2",
    "he": "font/noto/noto-sans-hebrew.woff2",
    "hy": "font/noto/noto-sans-armenian.woff2",
    "ka": "font/noto/noto-sans-georgian.woff2",
    "am": "font/noto/noto-sans-ethiopic.woff2",
    "ti": "font/noto/noto-sans-ethiopic.woff2",
    "hi": "font/noto/noto-sans-devanagari.woff2",
    "mr": "font/noto/noto-sans-devanagari.woff2",
    "ne": "font/noto/noto-sans-devanagari.woff2",
    "bn": "font/noto/noto-sans-bengali.woff2",
    "pa": "font/noto/noto-sans-gurmukhi.woff2",
    "gu": "font/noto/noto-sans-gujarati.woff2",
    "ta": "font/noto/noto-sans-tamil.woff2",
    "te": "font/noto/noto-sans-telugu.woff2",
    "kn": "font/noto/noto-sans-kannada.woff2",
    "ml": "font/noto/noto-sans-malayalam.woff2",
    "si": "font/noto/noto-sans-sinhala.woff2",
    "th": "font/noto/noto-sans-thai.woff2",
    "lo": "font/noto/noto-sans-lao.woff2",
    "my": "font/noto/noto-sans-myanmar.woff2",
    "km": "font/noto/noto-sans-khmer.woff2",
    "ja": "font/noto/noto-sans-jp-kana.woff2",
    "ko": "font/noto/noto-sans-kr-jamo.woff2",
}

OG_LOCALE_MAP = {
    "it": "it_IT",
    "en": "en_US",
    "fr": "fr_FR",
    "de": "de_DE",
    "es": "es_ES",
    "pt-PT": "pt_PT",
    "pt-BR": "pt_BR",
    "zh-Hans": "zh_CN",
    "zh-Hant": "zh_TW",
    "yue": "zh_HK",
    "ja": "ja_JP",
    "ko": "ko_KR",
    "ru": "ru_RU",
    "uk": "uk_UA",
    "pl": "pl_PL",
    "ro": "ro_RO",
    "nl": "nl_NL",
    "el": "el_GR",
    "hu": "hu_HU",
    "cs": "cs_CZ",
    "sv": "sv_SE",
    "bg": "bg_BG",
    "da": "da_DK",
    "fi": "fi_FI",
    "sk": "sk_SK",
    "hr": "hr_HR",
    "lt": "lt_LT",
    "sl": "sl_SI",
    "lv": "lv_LV",
    "et": "et_EE",
    "mt": "mt_MT",
    "ga": "ga_IE",
    "tr": "tr_TR",
    "ar": "ar_AR",
    "he": "he_IL",
    "fa": "fa_IR",
    "hi": "hi_IN",
    "vi": "vi_VN",
    "th": "th_TH",
    "id": "id_ID",
    "ms": "ms_MY",
    "no": "nb_NO",
    "nn": "nn_NO",
    "is": "is_IS",
    "sq": "sq_AL",
    "sr-Latn": "sr_RS",
    "bs": "bs_BA",
    "be": "be_BY",
    "mk": "mk_MK",
    "ka": "ka_GE",
    "hy": "hy_AM",
    "ca": "ca_ES",
    "gl": "gl_ES",
    "eu": "eu_ES",
    "cy": "cy_GB",
    "af": "af_ZA",
}


def og_locale_for(bcp47: str) -> str:
    return OG_LOCALE_MAP.get(bcp47, bcp47.replace("-", "_"))


def parse_unicode_ranges(css_text: str) -> list[tuple[int, int]]:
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


BASE_CODEPOINT_RANGES = parse_unicode_ranges((SITE_DIR / "style.css").read_text(encoding="utf-8"))


def _in_base_ranges(cp: int) -> bool:
    for a, b in BASE_CODEPOINT_RANGES:
        if a <= cp <= b:
            return True
    return False


def needs_intl_css(loc: dict) -> bool:
    for section in loc.values():
        for val in section.values():
            for ch in val:
                cp = ord(ch)
                if cp > 0x20 and not _in_base_ranges(cp):
                    return True
    return False


def cjk_css_file_for(bcp47: str) -> str:
    low = bcp47.lower()
    if low in CJK_FILE_BY_BCP47:
        return CJK_FILE_BY_BCP47[low]
    return ""


def font_preload_for(bcp47: str) -> str:
    low = bcp47.lower()
    if low in FONT_PRELOAD_BY_BCP47:
        return FONT_PRELOAD_BY_BCP47[low]
    base = low.split("-", 1)[0]
    return FONT_PRELOAD_BY_BCP47.get(base, "font/source-sans-3-latin.woff2")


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


def split_cjk_css(src: str) -> list[tuple[str, str]]:
    """Splits noto-cjk.css into per-script minified stylesheets."""
    blocks_by_file: dict[str, list[str]] = {v: [] for v in CJK_FAMILY_TO_FILE.values()}
    for block in re.findall(r"@font-face\s*\{[^}]+\}", src):
        m = re.search(r'font-family:\s*"([^"]+)"', block)
        if not m:
            raise ValueError(f"Missing font-family in noto-cjk.css block: {block[:80]}")
        fam = m.group(1)
        if fam not in CJK_FAMILY_TO_FILE:
            raise ValueError(f"Unexpected font-family in noto-cjk.css: {fam}")
        blocks_by_file[CJK_FAMILY_TO_FILE[fam]].append(block)
    outputs: list[tuple[str, str]] = []
    for out_name, blocks in blocks_by_file.items():
        if not blocks:
            raise ValueError(f"No @font-face blocks found for {out_name}")
        css_min = minify_css("\n\n".join(blocks))
        check_css_braces(css_min, out_name)
        outputs.append((out_name, css_min))
    return outputs


def strip_rich_tokens(s: str) -> str:
    return (
        s.replace("{strong_open}", "")
        .replace("{strong_close}", "")
        .replace("{em_open}", "")
        .replace("{em_close}", "")
        .replace("{learn_link_open}", "")
        .replace("{learn_link_close}", "")
        .replace("{rules_link_open}", "")
        .replace("{rules_link_close}", "")
        .replace("{contact_link}", "@ParlaConBlalia")
        .replace("{admin_tag}", "@admin")
    )


def build_json_ld(
    lang: dict,
    loc: dict,
    active_page: str,
    canonical_url: str,
    page_name: str,
    meta_desc: str,
    page_title: str,
) -> str:
    lang_prefix = "" if lang.get("is_italian") else f"{lang['iso3']}/"
    home_url = f"{BASE_URL}/{lang_prefix}"
    home_label = loc["rules"]["nav_home"]
    org_id = f"{BASE_URL}/#organization"
    site_id = f"{home_url}#website"

    breadcrumb_node = {
        "@type": "BreadcrumbList",
        "@id": f"{canonical_url}#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": home_label, "item": home_url},
            {"@type": "ListItem", "position": 2, "name": page_name, "item": canonical_url},
        ],
    }

    if active_page == "home":
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Organization",
                    "@id": org_id,
                    "name": "Blalia",
                    "url": f"{BASE_URL}/",
                    "foundingDate": "2016",
                    "description": loc["home"]["meta_description"],
                    "logo": {
                        "@type": "ImageObject",
                        "@id": f"{BASE_URL}/#logo",
                        "url": f"{BASE_URL}/512.png",
                        "contentUrl": f"{BASE_URL}/512.png",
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
                    "@id": site_id,
                    "url": home_url,
                    "name": "Blalia",
                    "inLanguage": lang["bcp47"],
                    "publisher": {"@id": org_id},
                },
                {
                    "@type": "WebPage",
                    "@id": f"{canonical_url}#webpage",
                    "url": canonical_url,
                    "name": page_title,
                    "description": meta_desc,
                    "inLanguage": lang["bcp47"],
                    "isPartOf": {"@id": site_id},
                    "primaryImageOfPage": {
                        "@type": "ImageObject",
                        "url": f"{BASE_URL}/og-image.jpg",
                        "width": 1200,
                        "height": 630,
                    },
                },
            ],
        }
    elif active_page == "groups":
        all_groups = (
            [(g["name"], g["url"]) for g in GROUPS_DATA["community_general"]]
            + [(loc["home"][GROUPS_DATA["community_learn"][0]["name_key"]], GROUPS_DATA["community_learn"][0]["url"])]
            + [(r["name"], r["comm_url"]) for r in GROUPS_DATA["regions"]]
            + [(g["name"], g["url"]) for g in GROUPS_DATA["chat_general"]]
            + [(r["name"], r["chat_url"]) for r in GROUPS_DATA["regions"]]
        )
        items = [
            {"@type": "ListItem", "position": idx + 1, "name": g_name, "url": g_url}
            for idx, (g_name, g_url) in enumerate(all_groups)
        ]
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "@id": f"{canonical_url}#collection",
                    "url": canonical_url,
                    "name": page_title,
                    "description": meta_desc,
                    "inLanguage": lang["bcp47"],
                    "breadcrumb": {"@id": f"{canonical_url}#breadcrumb"},
                    "mainEntity": {
                        "@type": "ItemList",
                        "numberOfItems": len(items),
                        "itemListElement": items,
                    },
                },
                breadcrumb_node,
            ],
        }
    elif active_page == "rules":
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebPage",
                    "@id": f"{canonical_url}#webpage",
                    "url": canonical_url,
                    "name": page_title,
                    "description": meta_desc,
                    "inLanguage": lang["bcp47"],
                    "isPartOf": {"@id": site_id},
                    "breadcrumb": {"@id": f"{canonical_url}#breadcrumb"},
                },
                breadcrumb_node,
            ],
        }
    else:
        inc = loc["inclusione"]
        faq_pairs = (
            [(f"g_faq_q{n}", f"g_faq_a{n}") for n in range(1, 9)]
            + [(f"a_faq_q{n}", f"a_faq_a{n}") for n in range(1, 5)]
            + [(f"c_faq_q{n}", f"c_faq_a{n}") for n in range(1, 5)]
            + [(f"b_faq_q{n}", f"b_faq_a{n}") for n in range(1, 5)]
        )
        faq_entities = [
            {
                "@type": "Question",
                "name": inc[qk],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": strip_rich_tokens(inc[ak]),
                },
            }
            for qk, ak in faq_pairs
        ]
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "@id": f"{canonical_url}#article",
                    "headline": inc["inc_h1"],
                    "name": page_title,
                    "description": meta_desc,
                    "inLanguage": lang["bcp47"],
                    "url": canonical_url,
                    "mainEntityOfPage": canonical_url,
                    "publisher": {"@id": org_id},
                    "breadcrumb": {"@id": f"{canonical_url}#breadcrumb"},
                },
                {
                    "@type": "FAQPage",
                    "@id": f"{canonical_url}#faq",
                    "url": canonical_url,
                    "inLanguage": lang["bcp47"],
                    "mainEntity": faq_entities,
                },
                breadcrumb_node,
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
    contact_a = f'<a href="https://t.me/ParlaConBlalia" rel="noopener"{dir_attr}>@ParlaConBlalia</a>'
    admin_code = f'<code class="inline-code"{dir_attr}>@admin</code>'
    report_code = f'<code class="inline-code"{dir_attr}>/report</code>'
    bot_a = f'<a href="https://t.me/blaliabot" rel="noopener"{dir_attr}>@blaliabot</a>'
    appeal_code = f'<code class="inline-code"{dir_attr}>/ricorso</code>'
    chat_cmds = " · ".join(
        f'<code class="inline-code"{dir_attr}>{cmd}</code>'
        for cmd in ("#regole", "#gruppi", "#inclusione", "#aiuto")
    )
    faq_a = f'<a href="https://t.me/domandefrequenti" rel="noopener"{dir_attr}>@domandefrequenti</a>'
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
    contact_a = f'<a href="https://t.me/ParlaConBlalia" rel="noopener"{dir_attr}>@ParlaConBlalia</a>'
    admin_code = f'<code class="inline-code"{dir_attr}>@admin</code>'
    return (
        esc_text(s)
        .replace("{strong_open}", "<strong>")
        .replace("{strong_close}", "</strong>")
        .replace("{em_open}", "<em>")
        .replace("{em_close}", "</em>")
        .replace("{learn_link_open}", '<a href="../gruppi/#impara">')
        .replace("{learn_link_close}", "</a>")
        .replace("{rules_link_open}", '<a href="../regole/">')
        .replace("{rules_link_close}", "</a>")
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
    contacts_a = f'<a href="https://t.me/ParlaConBlalia" rel="noopener"{dir_attr}>@ParlaConBlalia</a>'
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

  function urlFor(iso, keepState) {{
    var path = rootPrefix + (iso ? iso + "/" : "") + pageSlug;
    if (!path) path = "./";
    var base = isFile ? path + "index.html" : path;
    if (keepState && rootPrefix !== "/") {{
      return base + (location.search || "") + (location.hash || "");
    }}
    return base;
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
      location.href = urlFor(select.value, true);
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
  link.href = urlFor(suggested[0], true);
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
        skip_label = home["h1"]
        extra_scripts = ""
        home_href, groups_href, rules_href, inclusion_href = "./", "gruppi/", "regole/", "inclusione/"
        cta_href = "gruppi/"
    elif active_page == "groups":
        title = groups["groups_title"]
        meta_desc = groups["groups_meta_description"]
        og_desc = groups["groups_og_description"]
        og_type = "website"
        skip_label = groups["groups_h1"]
        extra_scripts = f'\n<script src="{root_prefix}groups.js" defer></script>'
        home_href, groups_href, rules_href, inclusion_href = "../", "./", "../regole/", "../inclusione/"
        cta_href = "https://t.me/Gruppi"
    elif active_page == "rules":
        title = rules["rules_title"]
        meta_desc = rules["rules_meta_description"]
        og_desc = rules["rules_og_description"]
        og_type = "article"
        skip_label = rules["rules_h1"]
        extra_scripts = f'\n<script src="{root_prefix}rules.js" defer></script>'
        home_href, groups_href, rules_href, inclusion_href = "../", "../gruppi/", "./", "../inclusione/"
        cta_href = "../gruppi/"
    else:
        title = inc["inc_title"]
        meta_desc = inc["inc_meta_description"]
        og_desc = inc["inc_og_description"]
        og_type = "article"
        skip_label = inc["inc_h1"]
        extra_scripts = f'\n<script src="{root_prefix}inclusione.js?v=20261231" defer></script>'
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
    use_intl = not is_italian and needs_intl_css(loc)
    cjk_file = cjk_css_file_for(lang["bcp47"])

    head_html = render_template(TPL_HEAD, {
        "spec_rules_hash": SPEC_RULES_HASH,
        "spec_rules_json": SPEC_RULES_JSON,
        "title": esc_text(title),
        "meta_description": esc_attr(meta_desc),
        "canonical_url": esc_attr(canonical_url),
        "og_locale": og_locale_for(lang["bcp47"]),
        "og_title": esc_attr(title),
        "og_description": esc_attr(og_desc),
        "og_type": og_type,
        "hreflang_block": hreflang_block,
        "root_prefix": root_prefix,
        "font_preload": font_preload_for(lang["bcp47"]),
        "intl_css_link": f'\n  <link rel="stylesheet" href="{root_prefix}noto-intl.min.css">' if use_intl else "",
        "cjk_css_link": f'\n  <link rel="stylesheet" href="{root_prefix}{cjk_file}">' if cjk_file else "",
        "json_ld": build_json_ld(lang, loc, active_page, canonical_url, crumb_label, meta_desc, title),
    })

    topbar_html = render_template(TPL_TOPBAR, {
        "skip_label": esc_text(skip_label),
        "logo_href": home_href,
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
        "cta_rel": ' rel="noopener"' if cta_href.startswith("https://") else "",
        "cta_text": esc_text(home["topbar_cta"]),
    })

    footer_html = render_template(TPL_FOOTER, {
        "footer_nav_label": esc_attr(home["footer_since"]),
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


def render_group_card(
    name: str,
    desc: str,
    url: str,
    is_rtl: bool,
    is_italian_geo: bool,
    is_page_italian: bool,
    search_extra: str = "",
) -> str:
    arrow = "↖" if is_rtl else "↗"
    search_val = esc_attr(f"{name} {desc} {search_extra}".strip())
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


def render_featured_learn_card(
    name: str,
    desc: str,
    url: str,
    badge: str,
    cta: str,
    is_rtl: bool,
    search_extra: str = "",
) -> str:
    arrow = "↖" if is_rtl else "↗"
    search_val = esc_attr(f"{name} {desc} italiano {search_extra}".strip())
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

    comm_tag = f"community {home['dt_community']}"
    chat_tag = f"chat {home['dt_group_chat']}"

    comm_general_cards = "\n".join(
        render_group_card(g["name"], groups[g["desc_key"]], g["url"], is_rtl, False, is_italian, comm_tag)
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
        comm_tag,
    )
    comm_local_cards = "\n".join(
        render_group_card(r["name"], r["provinces"], r["comm_url"], is_rtl, True, is_italian, comm_tag)
        for r in GROUPS_DATA["regions"]
    )
    chat_general_cards = "\n".join(
        render_group_card(g["name"], groups[g["desc_key"]], g["url"], is_rtl, False, is_italian, chat_tag)
        for g in GROUPS_DATA["chat_general"]
    )
    chat_local_cards = "\n".join(
        render_group_card(r["name"], r["provinces"], r["chat_url"], is_rtl, True, is_italian, chat_tag)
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


def build_it_extra_inclusion() -> tuple[str, str]:
    """Schede aggiuntive in solo italiano su /inclusione/ finché non partono le traduzioni."""
    guides = [
        {
            "key": "corpi",
            "tab": "Corpi e aspetto fisico",
            "h2": "Corpi, aspetto fisico e rispetto",
            "sections": [
                (
                    "crp-perche",
                    "Perché evitare commenti sull’aspetto",
                    "Nelle Community partiamo dalla foto profilo pubblica e puntiamo agli incontri dal vivo. Trattare il corpo altrui come argomento di conversazione — anche con commenti che sembrano complimenti — crea disagio e allontana le persone.",
                    [
                        "<strong>Niente commenti non richiesti su peso o forma:</strong> un dimagrimento rapido o una variazione fisica possono essere legati a stress, lutto o cure. Evita sia battute sia elogi invadenti sul corpo.",
                        "<strong>Differenze visibili con naturalezza:</strong> davanti a cicatrici, segni sulla pelle, perdita di capelli o protesi, evita sguardi insistenti e domande («cosa ti è successo?»). Lascia sempre alla persona la scelta se raccontare.",
                        "<strong>Niente sorveglianza del piatto o domande intime:</strong> non commentare cosa mangia chi è a tavola ed evita domande su gravidanze o figli.",
                        "<strong>In privato se serve davvero:</strong> frasi pubbliche come «hai una brutta cera» mettono a disagio; se ti preoccupi davvero, chiedi «come va oggi?» con discrezione.",
                    ],
                ),
            ],
        },
        {
            "key": "disaccordo",
            "tab": "Disaccordo e confronto",
            "h2": "Disaccordo sulle idee, mai sulle persone",
            "sections": [
                (
                    "dis-confronto",
                    "Discutere bene nelle chat e nei gruppi",
                    "Un gruppo sano non è uno spazio dove si finge di pensarla allo stesso modo: è un posto in cui si può discutere con franchezza restando rispettosi.",
                    [
                        "<strong>Attacca il problema, non la persona:</strong> altro è dire «questo orario è scomodo per chi arriva da fuori», altro è dire «tu non pensi mai agli altri». Resta sui fatti concreti.",
                        "<strong>Osservazioni senza etichette:</strong> descrivi l’episodio preciso e l’effetto avuto, evitando giudizi globali. Se una frase ti colpisce, ascolta e prenditi un momento prima di rispondere a caldo.",
                        "<strong>Scuse che funzionano davvero:</strong> riconosci il fatto senza «ma» difensivi, riconosci l’impatto e di’ cosa cambierai da ora in poi.",
                        "<strong>Spazio equilibrato per tutte le persone:</strong> evita di monopolizzare la conversazione; lasciare spazio anche a chi interviene poco migliora il clima del gruppo.",
                    ],
                ),
            ],
        },
        {
            "key": "digitale",
            "tab": "Digitale e Telegram",
            "h2": "Dimestichezza diversa con Telegram e notifiche",
            "sections": [
                (
                    "dig-telegram",
                    "Usare Telegram con rispetto per tutti i ritmi",
                    "Non tutte le persone usano lo smartphone e le app allo stesso modo, e la dimestichezza digitale non dipende dall’età: dipende da abitudini, strumenti e tempo.",
                    [
                        "<strong>Nessuna ironia sulle domande tecniche:</strong> chiedere come si usa una funzione di Telegram (argomenti, sondaggi, privacy, risposta a un messaggio) è normalissimo.",
                        "<strong>Meno raffiche di notifiche:</strong> meglio un messaggio completo e chiaro che dieci frammenti inviati uno dopo l’altro.",
                        "<strong>Nessun obbligo di risposta immediata:</strong> un messaggio in chat non è automaticamente urgente. Rispetta tempi, pause e fasce di riposo altrui.",
                        "<strong>Occhio agli strumenti nuovi:</strong> se si introduce un bot, un modulo o un sondaggio, spiega in due righe a cosa serve e lascia spazio per chiedere aiuto in semplicità.",
                    ],
                ),
            ],
        },
        {
            "key": "budget",
            "tab": "Budget e pari opportunità",
            "h2": "Budget diversi, trasporti e percorsi di vita",
            "sections": [
                (
                    "bdg-uscite",
                    "Uscite e partecipazione alla portata di tutte le persone",
                    "Partecipare a un gruppo non dovrebbe mai dipendere dal portafoglio, dall’auto privata o dal titolo di studio.",
                    [
                        "<strong>Alterna uscite gratuite ed economiche:</strong> oltre a cene o locali, proponi passeggiate, mostre gratuite, caffè o picnic.",
                        "<strong>Attenzione a orari e trasporti:</strong> indica se il luogo è raggiungibile con i mezzi pubblici e non fare ironia né insistenze quando qualcuno salta un’uscita per costi o distanza.",
                        "<strong>Pari dignità per ogni lavoro e percorso:</strong> nessuna gerarchia tra chi ha studiato all’università e chi no, o tra lavori d’ufficio e lavori manuali e operativi.",
                        "<strong>Niente cerchie chiuse:</strong> le proposte aperte pubblicate in Community evitano che le occasioni restino solo nel passaparola di pochi.",
                    ],
                ),
            ],
        },
        {
            "key": "eta",
            "tab": "Età e generazioni",
            "h2": "Oltre gli stereotipi d’età",
            "sections": [
                (
                    "eta-generazioni",
                    "A vent’anni come a settanta",
                    "Nelle Community e nelle Chat di Gruppo convivono persone adulte di generazioni diverse: contano il rispetto e la voglia di partecipare, non l’anno di nascita.",
                    [
                        "<strong>Nessuna etichetta verso i più giovani:</strong> evita luoghi comuni come «poco affidabili» o «superficiali» verso chi è appena entrato nella vita adulta o in un nuovo gruppo.",
                        "<strong>Nessuna etichetta verso chi ha più anni:</strong> non dare per scontato che chi ha più età sia meno aperto, meno attivo o «non portato» per le tecnologie e gli incontri misti.",
                        "<strong>Stesso spazio per tutte le età:</strong> chiunque può proporre un’uscita, dire la propria in chat e fare domande senza sentirsi «fuori posto».",
                    ],
                ),
            ],
        },
    ]

    tab_parts = []
    panel_parts = []
    for g in guides:
        key = g["key"]
        tab_parts.append(
            f'\n        <button type="button" class="dir-tab" data-tab="{key}" aria-pressed="false">{esc_text(g["tab"])}</button>'
        )
        toc_items = []
        cards = []
        for sec_id, sec_title, sec_p, bullets in g["sections"]:
            toc_items.append(f'            <li><a href="#{sec_id}">{esc_text(sec_title)}</a></li>')
            li_html = "\n".join(f"              <li>{b}</li>" for b in bullets)
            cards.append(
                f'          <section class="rule-card" id="{sec_id}" tabindex="-1">\n'
                f"            <h3>{esc_text(sec_title)}</h3>\n"
                f"            <p>{esc_text(sec_p)}</p>\n"
                f"            <ul>\n{li_html}\n            </ul>\n"
                f"          </section>"
            )
        panel_parts.append(
            f'\n\n    <section class="dir-panel" data-panel="{key}" aria-labelledby="{key}" hidden="until-found">\n'
            f'      <div class="dir-panel__head">\n'
            f'        <h2 id="{key}">{esc_text(g["h2"])}</h2>\n'
            f"      </div>\n"
            f'      <div class="guide-layout">\n'
            f'        <nav class="page-toc" aria-label="{esc_attr(g["h2"])}">\n'
            f'          <ol class="page-toc__list">\n'
            + "\n".join(toc_items)
            + "\n          </ol>\n"
            f"        </nav>\n\n"
            f'        <div class="rules-stack">\n'
            + "\n".join(cards)
            + "\n        </div>\n"
            f"      </div>\n"
            f"    </section>"
        )
    return "".join(tab_parts), "".join(panel_parts)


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
        # Tab 2: accessibilita
        "a_s1_b1", "a_s1_b2", "a_s1_b3", "a_s1_b4",
        "a_s2_b1", "a_s2_b2", "a_s2_b3", "a_s2_b4", "a_s2_b5",
        "a_s3_b1", "a_s3_b2", "a_s3_b3", "a_s3_b4",
        "a_s4_b1", "a_s4_b2", "a_s4_b3", "a_s4_b4", "a_s4_b5",
        "a_s5_b1", "a_s5_b2", "a_s5_b3", "a_s5_b4", "a_s5_b5",
        "a_faq_a1", "a_faq_a2", "a_faq_a3", "a_faq_a4",
        "a_blalia_b1", "a_blalia_b2", "a_blalia_b3", "a_blalia_b4", "a_blalia_b5", "a_blalia_b6",
        # Tab 3: culture
        "c_s1_b1", "c_s1_b2", "c_s1_b3", "c_s1_b4",
        "c_s2_b1", "c_s2_b2", "c_s2_b3", "c_s2_b4",
        "c_s3_b1", "c_s3_b2", "c_s3_b3", "c_s3_b4",
        "c_s4_b1", "c_s4_b2", "c_s4_b3", "c_s4_b4",
        "c_faq_a1", "c_faq_a2", "c_faq_a3", "c_faq_a4",
        "c_blalia_b1", "c_blalia_b2", "c_blalia_b3", "c_blalia_b4", "c_blalia_b5", "c_blalia_b6",
        # Tab 4: confini
        "b_s1_b1", "b_s1_b2", "b_s1_b3", "b_s1_b4",
        "b_s2_b1", "b_s2_b2", "b_s2_b3", "b_s2_b4",
        "b_s3_b1", "b_s3_b2", "b_s3_b3", "b_s3_b4",
        "b_s4_b1", "b_s4_b2", "b_s4_b3", "b_s4_b4",
        "b_faq_a1", "b_faq_a2", "b_faq_a3", "b_faq_a4",
        "b_blalia_b1", "b_blalia_b2", "b_blalia_b3", "b_blalia_b4", "b_blalia_b5", "b_blalia_b6",
    ]
    plain_keys = [
        "inc_h1", "inc_subtitle", "inc_tab_gender", "inc_tab_access", "inc_tab_culture", "inc_tab_boundaries",
        "g_h2", "g_why_title", "g_why_p1", "g_why_p2", "g_method_title", "g_method_p",
        "g_dim_title", "g_dim_p1", "g_s1_title", "g_s2_title", "g_s2_p", "g_s3_title",
        "g_s4_title", "g_s4_p2", "g_s5_title", "g_s5_sex_h4", "g_s5_rom_h4",
        "g_s6_title", "g_s6_p1", "g_s7_title", "g_s7_p", "g_s8_title", "g_s8_p",
        "g_s8_other_title", "g_s8_other_p", "g_faq_title",
        "g_faq_q1", "g_faq_q2", "g_faq_q3", "g_faq_q4", "g_faq_q5", "g_faq_q6", "g_faq_q7", "g_faq_q8",
        "g_lang_title", "g_blalia_title", "g_blalia_p",
        "g_src_title", "g_src_p1", "g_src_note", "g_src_it_h4", "g_src_int_h4",
        # Tab 2: accessibilita
        "a_h2", "a_why_title", "a_why_p1", "a_why_p2", "a_method_title", "a_method_p",
        "a_s1_title", "a_s1_p", "a_s2_title", "a_s2_p", "a_s3_title", "a_s3_p",
        "a_s4_title", "a_s4_p", "a_s5_title", "a_s5_p", "a_faq_title",
        "a_faq_q1", "a_faq_q2", "a_faq_q3", "a_faq_q4",
        "a_blalia_title", "a_blalia_p", "a_src_title", "a_src_p1", "a_src_note",
        # Tab 3: culture
        "c_h2", "c_why_title", "c_why_p1", "c_why_p2", "c_method_title", "c_method_p",
        "c_s1_title", "c_s1_p", "c_s2_title", "c_s2_p", "c_s3_title", "c_s3_p",
        "c_s4_title", "c_s4_p", "c_faq_title",
        "c_faq_q1", "c_faq_q2", "c_faq_q3", "c_faq_q4",
        "c_blalia_title", "c_blalia_p", "c_src_title", "c_src_p1", "c_src_note",
        # Tab 4: confini
        "b_h2", "b_why_title", "b_why_p1", "b_why_p2", "b_method_title", "b_method_p",
        "b_s1_title", "b_s1_p", "b_s2_title", "b_s2_p", "b_s3_title", "b_s3_p",
        "b_s4_title", "b_s4_p", "b_faq_title",
        "b_faq_q1", "b_faq_q2", "b_faq_q3", "b_faq_q4",
        "b_blalia_title", "b_blalia_p", "b_src_title", "b_src_p1", "b_src_note",
        "inc_cta_text", "inc_cta_btn",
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
        "a_src_1": render_source_two_links(
            inc["a_src_1"],
            "https://www.who.int/publications/i/item/9789240063624",
            "https://www.who.int/news-room/fact-sheets/detail/autism",
        ),
        "a_src_2": render_source_link(inc["a_src_2"], "https://www.who.int/publications/i/item/9789240049338"),
        "a_src_3": render_source_two_links(
            inc["a_src_3"],
            "https://doi.org/10.1093/bmb/ldaa021",
            "https://doi.org/10.1080/09687599.2012.710008",
        ),
        "a_src_4": render_source_two_links(
            inc["a_src_4"],
            "https://doi.org/10.1016/j.neubiorev.2021.01.022",
            "https://doi.org/10.1145/2513383.2513447",
        ),
        "a_src_5": render_source_link(inc["a_src_5"], "https://www.w3.org/TR/WCAG22/"),
        "c_src_1": render_source_two_links(
            inc["c_src_1"],
            "https://fra.europa.eu/en/publication/2023/being-black-eu",
            "https://fra.europa.eu/en/publication/2024/being-muslim-eu",
        ),
        "c_src_2": render_source_link(inc["c_src_2"], "https://doi.org/10.1057/jibs.2014.26"),
        "c_src_3": render_source_link(inc["c_src_3"], "https://doi.org/10.1016/j.jesp.2010.05.025"),
        "c_src_4": render_source_link(inc["c_src_4"], "https://doi.org/10.1057/jibs.2009.85"),
        "b_src_1": render_source_link(
            inc["b_src_1"],
            "https://www.ilo.org/publication/joint-reports/experiences-violence-and-harassment-work-global-first-survey",
        ),
        "b_src_2": render_source_link(inc["b_src_2"], "https://doi.org/10.1037/1076-8998.6.1.64"),
        "b_src_3": render_source_link(inc["b_src_3"], "https://doi.org/10.1016/j.chb.2016.12.055"),
        "b_src_4": render_source_two_links(
            inc["b_src_4"],
            "https://doi.org/10.5465/amr.2005.16387886",
            "https://doi.org/10.1080/09585192.2015.1023331",
        ),
        "dir_arrow": "←" if is_rtl else "→",
    }
    extra_it_tabs, extra_it_panels = build_it_extra_inclusion() if is_italian else ("", "")
    ctx["extra_it_tabs"] = extra_it_tabs
    ctx["extra_it_panels"] = extra_it_panels
    for k in rich_keys:
        ctx[k] = render_rich_text(inc[k], is_rtl)
    for k in plain_keys:
        ctx[k] = esc_text(inc[k])

    return render_template(TPL_INCLUSION, ctx)


def build_robots_txt() -> str:
    return f"User-agent: *\nAllow: /\nDisallow: /_src/\n\nSitemap: {BASE_URL}/sitemap.xml\n"


def build_sitemap_xml() -> str:
    urls = [
        f"{BASE_URL}/",
        f"{BASE_URL}/gruppi/",
        f"{BASE_URL}/regole/",
        f"{BASE_URL}/inclusione/",
    ]
    for lang in LANGUAGES:
        iso = lang["iso3"]
        urls.extend([
            f"{BASE_URL}/{iso}/",
            f"{BASE_URL}/{iso}/gruppi/",
            f"{BASE_URL}/{iso}/regole/",
            f"{BASE_URL}/{iso}/inclusione/",
        ])
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        lines.append(f"  <url><loc>{html.escape(u, quote=False)}</loc></url>")
    lines.append("</urlset>\n")
    return "\n".join(lines)


def build_manifest(it_loc: dict) -> str:
    manifest = {
        "id": "/",
        "name": "Blalia",
        "short_name": "Blalia",
        "description": it_loc["home"]["og_description"],
        "lang": "it",
        "dir": "ltr",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "theme_color": "#2e47c4",
        "background_color": "#ffffff",
        "icons": [
            {
                "src": "/192.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": "/512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any",
            },
        ],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def build_404_html(it_loc: dict) -> str:
    home = it_loc["home"]
    groups = it_loc["groups"]
    rules = it_loc["rules"]
    inc = it_loc["inclusione"]
    ui = it_loc["ui"]
    topbar_html = render_template(TPL_TOPBAR, {
        "skip_label": "404 — Pagina non trovata",
        "logo_href": "/",
        "root_prefix": "/",
        "nav_label": esc_attr(groups["nav_label"]),
        "home_href": "/",
        "home_current": "",
        "nav_home": esc_text(rules["nav_home"]),
        "groups_href": "/gruppi/",
        "groups_current": "",
        "nav_groups": esc_text(groups["nav_groups"]),
        "rules_href": "/regole/",
        "rules_current": "",
        "nav_rules": esc_text(rules["nav_rules"]),
        "inclusion_href": "/inclusione/",
        "inclusion_current": "",
        "nav_inclusion": esc_text(inc["nav_inclusion"]),
        "lang_label": esc_attr(ui["lang_label"]),
        "iso_value": "",
        "native_name": "Italiano",
        "cta_href": "/gruppi/",
        "cta_rel": "",
        "cta_text": esc_text(home["topbar_cta"]),
    })
    footer_html = render_template(TPL_FOOTER, {
        "footer_nav_label": esc_attr(home["footer_since"]),
        "home_href": "/",
        "nav_home": esc_text(rules["nav_home"]),
        "groups_href": "/gruppi/",
        "nav_groups": esc_text(groups["nav_groups"]),
        "rules_href": "/regole/",
        "nav_rules": esc_text(rules["nav_rules"]),
        "inclusion_href": "/inclusione/",
        "nav_inclusion": esc_text(inc["nav_inclusion"]),
        "footer_links": render_footer_links(home["footer_links"], False),
        "footer_since": esc_text(home["footer_since"]),
        "root_prefix": "/",
        "extra_scripts": '\n<script src="/404.js" defer></script>',
    })
    return f"""<!doctype html>
<html lang="it" dir="ltr" data-root="/" data-page="">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; require-trusted-types-for 'script'; trusted-types 'none'">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="robots" content="noindex, nofollow">
  <title>Pagina non trovata — Blalia</title>
  <meta name="description" content="L’indirizzo che hai cercato non esiste o è stato spostato. Da qui puoi tornare alle pagine principali di Blalia.">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#1f2022" media="(prefers-color-scheme: dark)">
  <link rel="preload" href="/font/source-sans-3-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/style.min.css">
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/48.png" type="image/png" sizes="48x48">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
</head>
<body>

{topbar_html}

<main>
  <div class="directory not-found">
    <header class="directory__head">
      <p class="not-found__code" aria-hidden="true">404</p>
      <h1 id="main-content" tabindex="-1">Pagina non trovata</h1>
      <p class="subtitle">L’indirizzo che hai aperto non esiste o è stato spostato. Scegli da dove ripartire qui sotto.</p>
    </header>

    <div class="bento-grid bento-grid--general not-found__grid">
      <a class="group-card" href="/" data-recover-slug="">
        <span class="group-card__top">
          <span class="group-card__name">{esc_text(rules["nav_home"])}</span>
          <span class="group-card__arrow" aria-hidden="true">↗</span>
        </span>
        <p class="group-card__desc">{esc_text(home["h1"])}</p>
      </a>
      <a class="group-card" href="/gruppi/" data-recover-slug="gruppi/">
        <span class="group-card__top">
          <span class="group-card__name">{esc_text(groups["nav_groups"])}</span>
          <span class="group-card__arrow" aria-hidden="true">↗</span>
        </span>
        <p class="group-card__desc">{esc_text(groups["groups_h1"])}</p>
      </a>
      <a class="group-card" href="/regole/" data-recover-slug="regole/">
        <span class="group-card__top">
          <span class="group-card__name">{esc_text(rules["nav_rules"])}</span>
          <span class="group-card__arrow" aria-hidden="true">↗</span>
        </span>
        <p class="group-card__desc">{esc_text(rules["rules_h1"])}</p>
      </a>
      <a class="group-card" href="/inclusione/" data-recover-slug="inclusione/">
        <span class="group-card__top">
          <span class="group-card__name">{esc_text(inc["nav_inclusion"])}</span>
          <span class="group-card__arrow" aria-hidden="true">↗</span>
        </span>
        <p class="group-card__desc">{esc_text(inc["inc_h1"])}</p>
      </a>
      <a class="group-card" href="https://t.me/Gruppi" rel="noopener">
        <span class="group-card__top">
          <span class="group-card__name">@Gruppi</span>
          <span class="group-card__arrow" aria-hidden="true">↗</span>
        </span>
        <p class="group-card__desc">{esc_text(home["btn_open_gruppi"])}</p>
      </a>
      <a class="group-card" href="https://blalia.net" rel="noopener">
        <span class="group-card__top">
          <span class="group-card__name">blalia.net</span>
          <span class="group-card__arrow" aria-hidden="true">↗</span>
        </span>
        <p class="group-card__desc">{esc_text(home["link_visit_site"])}</p>
      </a>
    </div>
  </div>
</main>

{footer_html}
</body>
</html>
"""


def main() -> None:
    locales: dict[str, dict] = {"": load_locale("")}
    for lang in LANGUAGES:
        locales[lang["iso3"]] = load_locale(lang["iso3"])

    for iso3, loc in locales.items():
        for section, mapping in loc.items():
            for k, v in mapping.items():
                assert "'" not in v, f"{iso3 or 'ita'}.{section}.{k}: apostrofo dritto (') non ammesso"

    # Build CSS artifacts first (and split noto-cjk.css per script)
    css_stats = []
    for css_name in ("style.css", "noto-intl.css"):
        css_src = (SITE_DIR / css_name).read_text(encoding="utf-8")
        css_min = minify_css(css_src)
        min_name = css_name[:-4] + ".min.css"
        check_css_braces(css_min, min_name)
        if css_name == "style.css":
            assert '"Source Sans 3 Fallback"' in css_min, "style.min.css missing Source Sans 3 Fallback"
        (SITE_DIR / min_name).write_text(css_min, encoding="utf-8", newline="\n")
        css_stats.append(f"{min_name}={len(css_min.encode('utf-8'))}B")

    cjk_src = (SITE_DIR / "noto-cjk.css").read_text(encoding="utf-8")
    for out_name, css_min in split_cjk_css(cjk_src):
        (SITE_DIR / out_name).write_text(css_min, encoding="utf-8", newline="\n")
        css_stats.append(f"{out_name}={len(css_min.encode('utf-8'))}B")

    legacy_cjk_min = SITE_DIR / "noto-cjk.min.css"
    if legacy_cjk_min.exists():
        legacy_cjk_min.unlink()

    home_hreflang = build_hreflang_block("")
    groups_hreflang = build_hreflang_block("gruppi/")
    rules_hreflang = build_hreflang_block("regole/")
    inclusion_hreflang = build_hreflang_block("inclusione/")

    lang_js = build_lang_js(locales)
    (SITE_DIR / "lang.js").write_text(lang_js, encoding="utf-8", newline="\n")

    # Static SEO, PWA & 404 files
    (SITE_DIR / "robots.txt").write_text(build_robots_txt(), encoding="utf-8", newline="\n")
    (SITE_DIR / "sitemap.xml").write_text(build_sitemap_xml(), encoding="utf-8", newline="\n")
    (SITE_DIR / "manifest.webmanifest").write_text(build_manifest(locales[""]), encoding="utf-8", newline="\n")
    (SITE_DIR / "404.html").write_text(build_404_html(locales[""]), encoding="utf-8", newline="\n")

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
    intl_count = 0
    for lang in LANGUAGES:
        iso3 = lang["iso3"]
        loc = locales[iso3]
        if needs_intl_css(loc):
            intl_count += 1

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

    print(
        f"Build completata: CSS ({', '.join(css_stats)}) | noto-intl attivo su {intl_count}/102 lingue | "
        f"lang.js ({len(lang_js.encode('utf-8'))}B) | robots.txt, sitemap.xml, manifest.webmanifest, 404.html | "
        f"412 pagine HTML."
    )


if __name__ == "__main__":
    main()
