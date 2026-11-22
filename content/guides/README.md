# Writing a guide

One Markdown file = one guide. Drop it in this folder, run `python tools/build_guides.py`, done.

## Front matter

```yaml
---
slug: my-guide            # URL: /#/g/my-guide  and share link /g/my-guide/
keyword: WORD             # the comment keyword (unique, one word, uppercase)
title: The Big Title
accent: Big               # words in the title to highlight in lime
subtitle: One sentence on what they'll get.
tag: SECURITY             # SECURITY, LAUNCH, SPEED, LEGAL...
level: Beginner
minutes: 45
updated: 2026-11-21
tools:                    # shows in the site's "Tools mentioned" box
  - name: Tool
    url: https://...
    note: "Why it's useful."
    affiliate: false      # true adds rel="sponsored" to the link
sources:                  # always cite where facts come from
  - title: "Docs: Page name"
    url: https://...
---
```

Quote any value that contains a colon (`"Docs: Page"`).

## Pages

- Split pages with a line containing only `===`.
- First line `^ STEP 1 · FIND` becomes the small black label.
- `## Heading` is the page title. Normal Markdown for the rest: lists, **bold**, `code`, tables, fenced code.
- `- [ ] item` becomes a checkbox. More than 12 checkboxes in a list flow into two columns.
- Callouts:

```
:::tip
Helpful note.
:::

:::warn
Warning.
:::

:::prompt Title of the prompt
The prompt text. It also appears on the site with a Copy button.
:::
```

The cover and the final "Tools and sources" page are generated for you.

Text auto-sizes to fit each 1080×1350 page. If a page still overflows, the build prints a warning (and fails in GitHub Actions). Split that page with `===`.
