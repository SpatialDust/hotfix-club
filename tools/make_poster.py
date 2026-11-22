#!/usr/bin/env python3
"""Render branded posters (feed post, Reel cover, square, link preview) from a JSON spec.

    python tools/make_poster.py posts/launch.json          # every poster in the file
    python tools/make_poster.py posts/launch.json keys-01  # one poster by id

Spec fields (per poster):
  id        file name (required)
  format    post (1080x1350) | reel (1080x1920) | square (1080x1080) | og (1200x630)
  badge     small pill above the headline, e.g. "REAL RISK"
  headline  the big line. accent = the words to highlight in lime
  sub       one supporting sentence (optional)
  terminal  list of lines for the terminal card. Prefix: "$ " command, "! " bad, "+ " good, "# " dim
  hero      path to an image (e.g. Higgsfield art) to use instead of the terminal card (optional)
  keyword   comment keyword for the CTA bar
  cta       text after the keyword, e.g. "for the free 13-page fix kit"
  mascot    true/false (default true)
Outputs go to posts/out/<id>.png
"""
import base64, html, json, sys
from pathlib import Path
from jinja2 import Template
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BRAND = json.loads((ROOT / "brand.json").read_text())
C = BRAND["colors"]
SIZES = {"post": (1080, 1350), "reel": (1080, 1920), "square": (1080, 1080), "og": (1200, 630)}


def uri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(p).read_bytes()).decode()


FONTS = {f.stem: uri(f, "font/ttf") for f in (ROOT / "site/assets/fonts").glob("*.ttf")}
MASCOT = uri(ROOT / "site/assets/img/patch.svg", "image/svg+xml")

TPL = Template(r"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:SG;src:url({{F.SpaceGrotesk}});font-weight:300 700}
@font-face{font-family:IN;src:url({{F.Inter}});font-weight:100 900}
@font-face{font-family:JB;src:url({{F.JetBrainsMono}});font-weight:100 800}
*{box-sizing:border-box;margin:0;padding:0;font-variant-ligatures:none}
body{width:{{W}}px;height:{{H}}px;overflow:hidden;background:{{C.ink}};color:{{C.paper}};font-family:IN}
.grid{position:absolute;inset:0;opacity:.08;background-image:linear-gradient({{C.lime}} 1.5px,transparent 1.5px),linear-gradient(90deg,{{C.lime}} 1.5px,transparent 1.5px);background-size:54px 54px}
.glow{position:absolute;width:900px;height:900px;border-radius:50%;right:-380px;top:{{ 'calc(50% - 450px)' }};background:radial-gradient({{C.lime}}22,transparent 65%)}
.frame{position:absolute;inset:0;padding:{{pad_t}}px 72px {{pad_b}}px;display:flex;flex-direction:column}
.bar{display:flex;justify-content:space-between;align-items:center;font:700 22px JB;letter-spacing:.06em;text-transform:uppercase;color:#9BA197;margin-bottom:{{gap}}px}
.bar .b{display:flex;align-items:center;gap:12px;color:{{C.paper}}}.bar img{width:44px;height:44px}
.badge{align-self:flex-start;font:800 24px JB;letter-spacing:.1em;background:{{C.coral}};color:{{C.paper}};padding:9px 16px;border-radius:7px;margin-bottom:26px}
h1{font:700 {{hsize}}px/1.07 SG;letter-spacing:-.035em}
h1 .hl{background:{{C.lime}};color:{{C.ink}};padding:0 .1em;border-radius:12px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.sub{font:400 {{ssize}}px/1.35 IN;color:#C9CEC4;margin-top:24px;max-width:920px;text-wrap:balance}
.vis{flex:1;position:relative;margin:{{gap}}px 0;min-height:0}
.term{position:absolute;left:0;right:{{ 120 if mascot else 0 }}px;top:0;bottom:0;background:{{C.ink2}};border:3px solid #333832;border-radius:22px;overflow:hidden;display:flex;flex-direction:column}
.term .tb{display:flex;gap:10px;padding:16px 20px;border-bottom:2px solid #2B2F2A}.term .tb i{width:16px;height:16px;border-radius:50%;background:#3B403A}
.term .tb i:first-child{background:{{C.coral}}}.term .tb span{margin-left:auto;font:600 17px JB;color:#6D716B}
.term pre{padding:22px 26px;font:500 {{tsize}}px/1.55 JB;color:#E7E9E2;white-space:pre-wrap;word-break:break-word}
.term .cmd{color:{{C.lime}}}.term .bad{color:{{C.coral}}}.term .ok{color:#7EE787}.term .dim{color:#7A8076}
.hero{position:absolute;inset:0;border-radius:22px;overflow:hidden;border:3px solid #333832}.hero img{width:100%;height:100%;object-fit:cover}
.mascot{position:absolute;right:-40px;bottom:-30px;width:{{msize}}px;height:{{msize}}px;filter:drop-shadow(0 18px 30px rgba(0,0,0,.45))}
.cta{display:flex;align-items:center;gap:20px;background:{{C.lime}};color:{{C.ink}};border-radius:20px;padding:22px 28px}
.cta .k{font:800 22px JB;letter-spacing:.08em;background:{{C.ink}};color:{{C.lime}};padding:8px 14px;border-radius:8px;white-space:nowrap}
.cta .t{font:700 {{csize}}px/1.15 SG;letter-spacing:-.01em}
.cta .arrow{margin-left:auto;font:700 44px SG}
.handle{margin-top:18px;display:flex;justify-content:space-between;font:600 20px JB;color:#7A8076}
</style></head><body>
<div class="grid"></div><div class="glow"></div>
<div class="frame">
  <div class="bar"><span class="b"><img src="{{M}}">{{brand}}</span><span>{{right}}</span></div>
  {% if badge %}<div class="badge">{{badge}}</div>{% endif %}
  <h1 id="h">{{headline}}</h1>
  {% if sub %}<div class="sub">{{sub}}</div>{% endif %}
  <div class="vis">
    {% if hero %}<div class="hero"><img src="{{hero}}"></div>
    {% elif term %}<div class="term"><div class="tb"><i></i><i></i><i></i><span>{{term_title}}</span></div><pre id="t">{{term}}</pre></div>{% endif %}
    {% if mascot %}<img class="mascot" src="{{M}}">{% endif %}
  </div>
  {% if keyword %}<div class="cta"><span class="k">COMMENT</span><span class="t">“{{keyword}}” {{cta}}</span><span class="arrow">↓</span></div>{% endif %}
  <div class="handle"><span>{{handle}}</span><span>{{short}}</span></div>
</div></body></html>""")


def term_html(lines):
    out = []
    for ln in lines:
        cls, txt = "", ln
        for pre, c in (("$ ", "cmd"), ("! ", "bad"), ("+ ", "ok"), ("# ", "dim")):
            if ln.startswith(pre):
                cls, txt = c, (ln if pre == "$ " else ln[2:])
                break
        t = html.escape(txt)
        out.append(f'<span class="{cls}">{t}</span>' if cls else t)
    return "\n".join(out)


def headline_html(h, accent):
    t = html.escape(h)
    if accent and accent in h:
        t = t.replace(html.escape(accent), f'<span class="hl">{html.escape(accent)}</span>', 1)
    return t


def render(spec, browser, outdir):
    fmt = spec.get("format", "post")
    W, H = SIZES[fmt]
    tall = fmt == "reel"
    base = dict(F=FONTS, C=C, M=MASCOT, W=W, H=H, brand=BRAND["name"], handle=BRAND["handle"], short=BRAND["short"],
                right=spec.get("right", "FREE GUIDE"), badge=spec.get("badge", ""),
                headline=headline_html(spec["headline"], spec.get("accent")), sub=spec.get("sub", ""),
                term=term_html(spec.get("terminal", [])), term_title=spec.get("terminal_title", "zsh"),
                hero=uri(ROOT / spec["hero"], "image/png") if spec.get("hero") else "",
                keyword=spec.get("keyword", ""), cta=spec.get("cta", ""), mascot=spec.get("mascot", True),
                pad_t=250 if tall else 56, pad_b=250 if tall else 46, gap=36 if fmt != "og" else 18,
                ssize=34, tsize=27 if fmt != "og" else 20, csize=38, msize=330 if fmt != "og" else 200)
    page = browser.new_page(viewport={"width": W, "height": H})
    hsize = {"post": 98, "reel": 104, "square": 88, "og": 64}[fmt]
    while True:
        page.set_content(TPL.render(hsize=hsize, **base), wait_until="load")
        page.evaluate("document.fonts.ready")
        ok = page.evaluate("""() => { const v=document.querySelector('.vis'), h=document.getElementById('h');
            const lines = Math.round(h.getBoundingClientRect().height / parseFloat(getComputedStyle(h).lineHeight));
            return v.getBoundingClientRect().height >= %d && lines <= %d }""" % (300 if fmt != "og" else 120, 4 if fmt != "og" else 3))
        if ok or hsize <= 56:
            break
        hsize -= 4
    # shrink terminal text if it overflows its card
    # shrink terminal text until it fits its card and clears the mascot
    page.evaluate("""() => { const t=document.getElementById('t'); if(!t) return; const card=t.parentElement;
        const m=document.querySelector('.mascot');
        const textRect=()=>{const r=document.createRange(); r.selectNodeContents(t); return r.getBoundingClientRect();};
        const clash=()=>{ if(!m) return false; const a=textRect(), b=m.getBoundingClientRect();
            return a.bottom > b.top + 40 && a.right > b.left + 40; };
        let s=parseFloat(getComputedStyle(t).fontSize);
        let ms = m ? m.getBoundingClientRect().width : 0;
        while (clash() && ms > 230) { ms -= 15; m.style.width = ms+'px'; m.style.height = ms+'px'; }
        while ((t.offsetTop + t.scrollHeight > card.clientHeight || clash()) && s > 18) { s-=1; t.style.fontSize=s+'px'; } }""")
    out = outdir / f"{spec['id']}.png"
    page.screenshot(path=str(out))
    page.close()
    return out, hsize


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    specs = json.loads(Path(sys.argv[1]).read_text())
    only = set(sys.argv[2:])
    outdir = ROOT / "posts" / "out"; outdir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for s in specs:
            if only and s["id"] not in only:
                continue
            out, hs = render(s, b, outdir)
            print(f"✓ {out.relative_to(ROOT)}  (headline {hs}px)")
        b.close()


if __name__ == "__main__":
    main()
