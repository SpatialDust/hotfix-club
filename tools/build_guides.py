#!/usr/bin/env python3
"""Build branded guide decks from Markdown.

content/guides/<slug>.md  ->  site/guides/<slug>/
    p01.png ... pNN.png   (1080x1350, also usable as an Instagram carousel)
    <slug>.pdf            (selectable text)
    meta.json             (title, keyword, prompts, tools, sources, page text)
and refreshes site/guides/index.json, site/keywords.json and keywords.json.

Usage:
    python tools/build_guides.py            # build every guide
    python tools/build_guides.py ship-it-checklist   # build one

Markdown format: see content/guides/README.md
"""
import html, json, re, sys, shutil
from pathlib import Path

import yaml
from jinja2 import Template
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "guides"
SITE = ROOT / "site"
OUT = SITE / "guides"
import base64
def _data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
FONT_DIR = SITE / "assets" / "fonts"
FONT_URIS = {f.stem: _data_uri(f, "font/ttf") for f in FONT_DIR.glob("*.ttf")}
MASCOT = _data_uri(SITE / "assets" / "img" / "patch.svg", "image/svg+xml")
BRAND = json.loads((ROOT / "brand.json").read_text())

MAX_SCALE, MIN_SCALE, STEP = 1.30, 0.72, 0.03


# ---------- markdown ----------
def _highlight(code, lang, attrs):
    out = []
    for line in html.escape(code).rstrip("\n").split("\n"):
        m = re.search(r"(^|\s)(#|//|--)(\s.*|$)", line)
        if m and not line.lstrip().startswith(("#!",)):
            i = m.start(2)
            line = line[:i] + '<span class="cm">' + line[i:] + "</span>"
        out.append(line)
    return '<pre><code>' + "\n".join(out) + "</code></pre>"


MD = MarkdownIt("commonmark", {"html": False, "highlight": _highlight}).enable("table")
BLOCK_RE = re.compile(r"^:::(prompt|tip|warn)[ \t]*(.*?)\n(.*?)\n:::[ \t]*$", re.S | re.M)


def render_page(src):
    """Return (eyebrow, html, prompts, plain_text) for one page of markdown."""
    lines = src.strip("\n").split("\n")
    eyebrow = ""
    if lines and lines[0].startswith("^ "):
        eyebrow = lines.pop(0)[2:].strip()
    src = "\n".join(lines)

    blocks, prompts = [], []

    def stash(m):
        kind, title, inner = m.group(1), m.group(2).strip(), m.group(3).strip()
        if kind == "prompt":
            prompts.append({"title": title or "Prompt", "text": inner})
            body = "".join(f"<p>{html.escape(par)}</p>" for par in inner.split("\n\n"))
            h = (f'<div class="prompt"><div class="ph"><span class="tag">PROMPT</span>'
                 f'<span class="pt">{html.escape(title)}</span></div><div class="pb">{body}</div></div>')
        else:
            label = "PRO TIP" if kind == "tip" else "HEADS UP"
            h = f'<div class="call {kind}"><span class="lbl">{label}</span>{MD.render(inner)}</div>'
        blocks.append(h)
        return f"\n\n@@BLOCK{len(blocks) - 1}@@\n\n"

    src = BLOCK_RE.sub(stash, src)
    out = MD.render(src)
    for i, h in enumerate(blocks):
        out = out.replace(f"<p>@@BLOCK{i}@@</p>", h)
    out = re.sub(r"<li>(\s*<p>)?\[ \]\s*", lambda m: '<li class="task">' + (m.group(1) or ""), out)
    out = out.replace("<li>[x] ", '<li class="task done">')
    # long checklists flow into two columns
    def two_col(m):
        return ('<ul class="cols2">' if m.group(0).count('class="task') > 12 else "<ul>") + m.group(1) + "</ul>"
    out = re.sub(r"<ul>(.*?)</ul>", two_col, out, flags=re.S)
    plain = re.sub(r"<[^>]+>", " ", out)
    plain = re.sub(r"\s+", " ", html.unescape(plain)).strip()
    return eyebrow, out, prompts, plain


def highlight_title(title, accent):
    t = html.escape(title)
    if accent and accent in title:
        a = html.escape(accent)
        t = t.replace(a, f'<span class="hl">{a}</span>', 1)
    return t


# ---------- page templates ----------
SHELL = Template("""<!doctype html><html><head><meta charset="utf-8"><style>{{css}}</style></head>
<body>{{pages}}</body></html>""")

CONTENT_PAGE = Template("""<section class="page" style="--s: {{s}}">
  <div class="bar"><span class="brand"><img src="{{mascot}}" alt="">{{brand}}</span>
    <span>{{tag}} · {{keyword}}</span><span class="num">{{n}}/{{total}}</span></div>
  <div class="body"><div class="measure">
    {% if eyebrow %}<div class="eyebrow">{{eyebrow}}</div>{% endif %}
    {{html}}
  </div></div>
  <div class="foot"><span><b>{{short}}</b> · {{title}}</span><span>comment <span class="kw">{{keyword}}</span></span></div>
</section>""")

COVER = Template("""<section class="page cover">
  <div class="grid"></div>
  <div class="bar"><span class="brand"><img src="{{mascot}}" alt="">{{brand}}</span>
    <span>FREE GUIDE</span><span class="num">01/{{total}}</span></div>
  <div class="cwrap">
    <div class="c-tag">{{tag}} · KEYWORD: {{keyword}}</div>
    <h1>{{title_html}}</h1>
    <div class="sub">{{subtitle}}</div>
  </div>
  <div class="meta"><span>{{level}}</span><span>~{{minutes}} min</span><span>{{total}} pages</span><span>Updated {{updated}}</span></div>
  <img class="mascot" src="{{mascot}}" alt="">
  <div class="foot"><span><b>{{short}}</b> · free for personal use, share the link</span><span>{{handle}}</span></div>
</section>""")

END_MD = """^ KEEP GOING
## Tools mentioned and sources

### Tools mentioned
{tools}

### Sources
{sources}
"""


def end_page_md(meta):
    tools = "\n".join(f"- **{t['name']}**: {t.get('note','')}" for t in meta.get("tools", [])) or "- None"
    sources = "\n".join(f"- {s['title']}" for s in meta.get("sources", []))
    return END_MD.format(tools=tools, sources=sources)


def end_cta_html(meta):
    return (f'<div class="end-cta"><img src="{MASCOT}" alt=""><div><div class="t">Want the next fix?</div>'
            f'<div class="d">Follow {BRAND["handle"]} and comment the keyword on any post. '
            f'Every guide lives at the link in our bio. Found a mistake? Tell us and we\'ll fix it.</div></div></div>')


# ---------- build ----------
def parse(md_path):
    raw = md_path.read_text()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"{md_path.name}: missing YAML front matter")
    meta = yaml.safe_load(m.group(1))
    for k in ("slug", "keyword", "title"):
        if k not in meta:
            raise SystemExit(f"{md_path.name}: front matter needs '{k}'")
    meta["keyword"] = str(meta["keyword"]).upper()
    meta["updated"] = str(meta.get("updated", ""))
    pages = [p for p in re.split(r"^===\s*$", m.group(2), flags=re.M) if p.strip()]
    return meta, pages


def build(md_path, browser, css_tpl):
    meta, page_srcs = parse(md_path)
    slug = meta["slug"]
    dest = OUT / slug
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)

    rendered, all_prompts, texts = [], [], []
    for src in page_srcs:
        eb, h, pr, plain = render_page(src)
        rendered.append((eb, h)); all_prompts += pr; texts.append(plain)
    eb, h, _, plain = render_page(end_page_md(meta))
    rendered.append((eb, h + end_cta_html(meta))); texts.append(plain)

    total = len(rendered) + 1
    common = dict(mascot=MASCOT, brand=BRAND["name"], short=BRAND["short"], handle=BRAND["handle"],
                  keyword=meta["keyword"], tag=meta.get("tag", "GUIDE"), title=meta["title"], total=f"{total:02d}")
    css = css_tpl.render(f=FONT_URIS, c=BRAND["colors"])

    cover = COVER.render(title_html=highlight_title(meta["title"], meta.get("accent")),
                         subtitle=meta.get("subtitle", ""), level=meta.get("level", "All levels"),
                         minutes=meta.get("minutes", 30), updated=meta["updated"], **common)

    page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    html_pages, scales, warnings = [cover], [1.0], []

    def shot(section_html, idx):
        page.set_content(SHELL.render(css=css, pages=section_html), wait_until="load")
        page.evaluate("document.fonts.ready")
        page.locator(".page").first.screenshot(path=str(dest / f"p{idx:02d}.png"))

    shot(cover, 1)
    # cover overlap check: subtitle must end above the meta row / mascot
    over = page.evaluate("""() => { const w=document.querySelector('.cwrap').getBoundingClientRect();
        const m=document.querySelector('.meta').getBoundingClientRect(); return w.bottom > m.top - 20 }""")
    if over:
        warnings.append("cover: title/subtitle runs into the bottom row, shorten the title or subtitle")

    for i, (eb, h) in enumerate(rendered, start=2):
        s = MAX_SCALE
        while True:
            sec = CONTENT_PAGE.render(s=f"{s:.2f}", eyebrow=eb, html=h, n=f"{i:02d}", **common)
            page.set_content(SHELL.render(css=css, pages=sec), wait_until="load")
            page.evaluate("document.fonts.ready")
            fits = page.evaluate("""() => { const b=document.querySelector('.body'), m=document.querySelector('.measure');
                return m.scrollHeight <= b.clientHeight && m.scrollWidth <= b.clientWidth + 1 }""")
            if fits or s <= MIN_SCALE:
                break
            s = round(s - STEP, 2)
        if not fits:
            warnings.append(f"page {i}: still overflows at scale {s}, split it with ===")
        page.locator(".page").first.screenshot(path=str(dest / f"p{i:02d}.png"))
        html_pages.append(sec); scales.append(s)
    page.close()

    # PDF with selectable text
    pdf_page = browser.new_page()
    pdf_page.set_content(SHELL.render(css=css + "html,body{background:none}", pages="\n".join(html_pages)), wait_until="load")
    pdf_page.evaluate("document.fonts.ready")
    pdf_page.pdf(path=str(dest / f"{slug}.pdf"), width="1080px", height="1350px", print_background=True,
                 margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
    pdf_page.close()

    out_meta = {
        "slug": slug, "keyword": meta["keyword"], "title": meta["title"], "accent": meta.get("accent", ""),
        "subtitle": meta.get("subtitle", ""), "tag": meta.get("tag", "GUIDE"), "level": meta.get("level", ""),
        "minutes": meta.get("minutes", 30), "updated": meta["updated"], "pages": total,
        "images": [f"p{i:02d}.png" for i in range(1, total + 1)], "pdf": f"{slug}.pdf",
        "prompts": all_prompts, "tools": meta.get("tools", []), "sources": meta.get("sources", []),
        "text": [meta["title"] + ". " + meta.get("subtitle", "")] + texts, "scales": scales,
    }
    (dest / "meta.json").write_text(json.dumps(out_meta, indent=2, ensure_ascii=False))
    return out_meta, warnings


SHARE = Template("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title}} · {{brand}}</title>
<meta name="description" content="{{subtitle}}">
<meta property="og:type" content="article">
<meta property="og:title" content="{{title}}">
<meta property="og:description" content="{{subtitle}} Free guide, keyword {{keyword}}.">
<meta property="og:image" content="{{site}}guides/{{slug}}/p01.png">
<meta property="og:url" content="{{site}}g/{{slug}}/">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{{site}}g/{{slug}}/">
<meta http-equiv="refresh" content="0; url=../../#/g/{{slug}}">
<script>location.replace("../../#/g/{{slug}}")</script>
</head><body style="font-family:system-ui;background:#111311;color:#F3F0E6;padding:40px">
<p>Opening <a style="color:#C8FF2E" href="../../#/g/{{slug}}">{{title}}</a>…</p></body></html>""")


def write_share_pages(guides):
    """Static /g/<slug>/ pages so links get rich previews in DMs, then hop into the app."""
    base = SITE / "g"
    if base.exists():
        shutil.rmtree(base)
    site = BRAND["site_url"].rstrip("/") + "/"
    for g in guides:
        d = base / g["slug"]; d.mkdir(parents=True)
        (d / "index.html").write_text(SHARE.render(site=site, brand=BRAND["name"], **g))


def write_indexes():
    guides = []
    for d in sorted(OUT.iterdir()):
        f = d / "meta.json"
        if f.exists():
            m = json.loads(f.read_text())
            guides.append({k: m[k] for k in ("slug", "keyword", "title", "accent", "subtitle", "tag", "level",
                                              "minutes", "updated", "pages")} | {"cover": f"guides/{m['slug']}/p01.png"})
    guides.sort(key=lambda g: g["updated"], reverse=True)
    (OUT / "index.json").write_text(json.dumps(guides, indent=2, ensure_ascii=False))

    seen, kws = {}, []
    for g in guides:
        if g["keyword"] in seen:
            raise SystemExit(f"Keyword {g['keyword']} used twice: {seen[g['keyword']]} and {g['slug']}")
        seen[g["keyword"]] = g["slug"]
        url = BRAND["site_url"].rstrip("/") + f"/g/{g['slug']}/"
        kws.append({"keyword": g["keyword"], "slug": g["slug"], "title": g["title"], "url": url,
                    "dm_message": BRAND["dm_template"].format(url=url, keyword=g["keyword"], title=g["title"])})
    write_share_pages(guides)
    cfg = {k: BRAND.get(k) for k in ("name", "handle", "short", "tagline", "site_url", "contact_email", "newsletter", "disclosure")}
    (SITE / "config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False))
    txt = json.dumps(kws, indent=2, ensure_ascii=False)
    (SITE / "keywords.json").write_text(txt)
    (ROOT / "keywords.json").write_text(txt)
    return guides


def main():
    only = set(sys.argv[1:])
    css_tpl = Template((ROOT / "templates" / "guide.css").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    srcs = [p for p in sorted(CONTENT.glob("*.md")) if p.name != "README.md" and (not only or p.stem in only)]
    if not srcs:
        raise SystemExit("No guides found to build.")
    ok = True
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for p in srcs:
            meta, warns = build(p, browser, css_tpl)
            print(f"✓ {meta['keyword']:<6} {meta['slug']}: {meta['pages']} pages, {len(meta['prompts'])} prompts")
            for w in warns:
                ok = False
                print(f"  ⚠ {w}")
        browser.close()
    guides = write_indexes()
    print(f"index: {len(guides)} guides · keywords: {', '.join(g['keyword'] for g in guides)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
