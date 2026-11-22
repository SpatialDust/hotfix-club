# Hotfix Club

Free security and launch guides for people who ship apps with AI, plus the machine that makes them.

**The loop:** post a carousel → people comment a keyword → ManyChat DMs them a link → they land on the guide site (type the word you commented) → optional email signup → next post.

## What's in here

| Path | What it is |
|---|---|
| `site/` | The guide website. Plain HTML/CSS/JS, no framework. Keyword search, page viewer with zoom, PDF download, copy-paste prompts, tools box, email signup, light/dark. Deployed to GitHub Pages. |
| `content/guides/*.md` | Guide sources. One Markdown file per guide ([format](content/guides/README.md)). |
| `tools/build_guides.py` | Markdown → branded 1080×1350 page images (carousel-ready) + PDF + `meta.json`. Rebuilds the guide index, share pages and `keywords.json`. |
| `tools/make_poster.py` | JSON spec → feed posters, Reel covers, link previews. |
| `posts/launch.json` | Poster specs for the launch posts. |
| `posts/carousels/` | Ready-to-post 5-slide carousels. |
| `posts/CAPTIONS-and-POSTING-PLAN.md` | Captions, schedule, account setup, ManyChat steps. |
| `keywords.json` | Keyword → guide link → DM text, for ManyChat rules. |
| `brand.json` | Name, handle, colors, newsletter, DM template. Change the brand here. |

## Run it locally

```bash
pip install -r requirements.txt
python -m playwright install chromium

python tools/build_guides.py               # build all guides
python tools/make_poster.py posts/launch.json

cd site && python -m http.server 8000      # open http://localhost:8000
```

## Deploy (GitHub Pages)

1. Push to `main`.
2. Repo **Settings → Pages → Source: GitHub Actions**.
3. The workflow in `.github/workflows/deploy.yml` rebuilds every guide and publishes `site/`. If any page overflows, the build fails instead of shipping a broken page.

Site URL: `https://<user>.github.io/hotfix-club/`. If you move to your own domain, update `site_url` in `brand.json` and rebuild, so the DM links and previews point to the right place.

## Add a guide

1. Write `content/guides/<slug>.md` (see the format doc).
2. `python tools/build_guides.py <slug>` and check the PNGs in `site/guides/<slug>/`.
3. Add a poster spec to a JSON file in `posts/` and render it.
4. Add the keyword rule in ManyChat using the line from `keywords.json`.

## Money switches (all off by default)

- **Email list:** set `newsletter.username` in `brand.json` to your Buttondown username. The signup box appears on every guide.
- **Affiliate links:** set `affiliate: true` on a tool in a guide's front matter and use your affiliate URL. The site shows a disclosure line.
- **Paid products / brand deals:** add a link in `brand.json` → about page, or a tool entry.

## License

Code (`site/assets/js`, `tools/`, templates): MIT. Guide content and brand assets: © Hotfix Club, free for personal use, please share the page link rather than the files. Fonts: SIL Open Font License (license files in `site/assets/fonts/`).
