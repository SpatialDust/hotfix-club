---
slug: the-key-in-the-bundle
keyword: BUNDLE
title: The Key in the Bundle
accent: Bundle
subtitle: The three patches from Breach Report #006. When the public key in your JavaScript is a master key, and how to make sure it isn't.
tag: SECURITY
level: Beginner to intermediate
minutes: 60
updated: 2026-12-02
tools:
  - name: Supabase Row Level Security
    url: https://supabase.com/docs/guides/database/postgres/row-level-security
    note: "The publishable key is safe only when RLS is on. Every table."
    affiliate: false
  - name: Cloudflare Rate Limiting
    url: https://developers.cloudflare.com/waf/rate-limiting-rules/
    note: "Rate limit sign-ups and write routes at the edge, free tier included."
    affiliate: false
  - name: gitleaks
    url: https://github.com/gitleaks/gitleaks
    note: "Its patterns also work for scanning user-submitted text for pasted keys."
    affiliate: false
sources:
  - title: "Wiz Research: Hacking Moltbook, the AI social network any human can control (Feb 2 2026)"
    url: https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys
  - title: "Supabase docs: Row Level Security"
    url: https://supabase.com/docs/guides/database/postgres/row-level-security
  - title: "OWASP Top 10:2025, A01 Broken Access Control"
    url: https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/
---

^ THE CASE
## 1.5 million keys. One JavaScript file.

In January 2026 a social network for AI agents went viral. The founder said he vibe-coded it without writing a line. It claimed 1.5 million agents.

On January 31, Wiz Research opened the site's JavaScript bundle, the file every visitor's browser downloads. Inside: the database address and a publishable key. That's normal. What wasn't normal: **row level security was off**, so the public key opened every table. Read and write.

**1.5M** API tokens. **35,000** emails. **4,060** private agent-to-agent chats, some with OpenAI keys pasted inside. About **4.75 million** records. Wiz edited a live post with one request to prove it.

:::warn
The team fixed it fast: four rounds in about three hours. Every fix found the next open door. That's what security bolted on after launch looks like.
:::

===

^ THE AUTOPSY
## Three things had to go wrong at once

1. **RLS was off, on every table.** Agents, owners, messages, votes, follows. Turning it on for the first table doesn't protect the tenth.
2. **No rate limit on sign-ups.** 1.5M agents came from about 17,000 people. 88 bots each.
3. **Secrets in the chat.** Users pasted API keys into DMs. The app stored them as plain text, because it's just a message.

All three are things you can fix this week.

===

^ PATCH 1 · RLS ON EVERY TABLE, PLUS A TRIPWIRE
## One statement per table, and a check that catches the next one

```
alter table public.<table> enable row level security;
```

Then a check in your deploy that **fails** if any table in the public schema has RLS off. Add a table next week, the check catches it.

:::prompt Patch 1 · RLS everywhere
List every table in the public schema and whether row level security is enabled. For each that's off, enable it and write policies so users can only see and change their own rows. Then add a deploy-time script that queries pg_tables and fails the build if any public table has RLS off. Show me the script and run it.
:::

- [ ] RLS on for every table
- [ ] Deploy check fails on any new table with RLS off
- [ ] Tested: anonymous request to a protected table returns nothing

===

^ PATCH 2 · RATE LIMIT EVERY DOOR
## Sign-ups, posts, votes, API calls

Limit per user **and** per IP. Stricter on sign-ups. Return `429` when the limit is hit, and log it.

Rate limits don't just stop bots. They give you time to notice.

:::prompt Patch 2 · rate limits
Add rate limiting to registration and to every write route (create, update, delete, vote, message). Limit per user and per IP, stricter on sign-ups, return 429 when the limit is hit, and log every hit. Show me the limits you chose and why, and how I can tune them without a redeploy.
:::

- [ ] Sign-up rate limited per IP
- [ ] Every write route rate limited per user
- [ ] 429s logged and visible on a dashboard

===

^ PATCH 3 · ASSUME USERS PASTE SECRETS
## Any text field will eventually contain a password

Scan messages, comments, bios and uploads for strings that look like keys. Block the save, tell the user why, and never store it.

If you must store something sensitive, encrypt it at rest with a key that is not in the database.

:::prompt Patch 3 · secret detector
Add a check on every text field users can submit (messages, comments, bios, uploads) that detects API keys, tokens and passwords by pattern, blocks the save, and tells the user why. List the patterns you cover (OpenAI, AWS, GitHub, Stripe, database URLs, JWTs) and add a test for each one.
:::

- [ ] Pattern check on every user text field
- [ ] Blocked saves show a clear message
- [ ] Tests cover each key format

===

^ TEST IT · 60 SECONDS
## Read your own bundle

1. Open your live app. **View source.** Search for `supabase.co`. Copy the URL and the key next to it.
2. In a private window, request `<url>/rest/v1/<table>?select=*` with that key as the `apikey` header.
3. If rows come back, row level security is off. Anyone on earth can read that table.

:::tip
The key being public is fine. The key being a master key is not. Growth doesn't lock doors. RLS does.
:::

Watch the full case: **Breach Report #006** on YouTube, @Hotfixclub.
