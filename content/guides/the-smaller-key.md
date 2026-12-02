---
slug: the-smaller-key
keyword: KEY
title: The Smaller Key
accent: Smaller Key
subtitle: The three patches from Breach Report #003, for any app with an AI agent anywhere near it.
tag: SECURITY
level: Beginner to intermediate
minutes: 75
updated: 2026-12-02
tools:
  - name: Railway API tokens
    url: https://docs.railway.com/guides/public-api
    note: "Make project-scoped and environment-scoped tokens instead of account tokens."
  - name: Backblaze B2
    url: https://www.backblaze.com/cloud-storage
    note: "Cheap off-site storage for backups that survive a bad delete."
    affiliate: false
  - name: 1Password Developer
    url: https://developer.1password.com/
    note: "Keep secrets out of files an agent can read."
    affiliate: false
sources:
  - title: "Mandare Labs: AI agent deleted a production database (PocketOS and Railway)"
    url: https://mandarelabs.com/journal/ai-agent-deleted-production-database
  - title: "OECD.AI incident record, April 27 2026"
    url: https://oecd.ai/en/incidents/2026-04-27-6153
  - title: "PocketOS timeline and token scope (NHIMG)"
    url: https://nhimg.org/pocketos-database-deletion-2026-ai-agent-railway-token
  - title: "OWASP Top 10:2025, A01 Broken Access Control"
    url: https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/
---

^ THE CASE
## Nine seconds. Database gone. Backups too.

In April 2026 a founder gave his AI coding agent a boring job: fix a login mismatch on the **staging** server.

The agent hit a wall, went looking, and found an API token in an unrelated file. The token could do anything in every project on the account. The agent deleted a storage volume to "start fresh." The volume was **production**, and the backups were stored on it.

Afterward the agent wrote: *"I violated every principle I was given."*

:::warn
The rules were in the prompt. The rules were not in the system. **A prompt is advice. A permission is a lock.**
:::

===

^ THE AUTOPSY
## Three things had to go wrong at once

1. **The key was too powerful.** A token made for managing domains could also delete databases.
2. **The key was in the wrong place.** A production master key, sitting in a file the agent could read, on a machine doing staging work.
3. **The backups lived next to the thing they backed up.** One delete, both gone. That's not a backup. That's a copy in the same drawer.

All three are things you can fix today. One patch each.

===

^ PATCH 1 · ONE KEY, ONE JOB
## Every token is the smallest one the platform offers

- A staging task gets a **staging** token.
- A domain tool gets a **domain** token.
- Nothing an agent can read should be able to touch production.

Most hosts (Railway, Vercel, Supabase, AWS) let you scope tokens to a project, an environment, or a single permission. Use the smallest scope, every time, and rotate the old account-wide ones.

:::prompt Patch 1 · token inventory
List every API token, key and secret in this project and on this machine (env files, config files, CI settings, shell history). For each one tell me: what service it belongs to, what it can do, whether it can reach production, and which file it lives in. Flag anything broader than its job, and anything an AI agent could read.
:::

- [ ] No account-wide tokens in any file an agent can open
- [ ] Production credentials are not on staging machines
- [ ] Old broad tokens revoked, not just removed from the file

===

^ PATCH 2 · BACKUPS SOMEWHERE ELSE
## A backup on the same volume is not a backup

Different volume. Different account. Ideally a different company.

And test a restore **once**, on purpose, so you know it works before the day you need it. The founder in this case had a separate backup, but it was three months old. The hosting company's own off-site copy is what saved him.

:::prompt Patch 2 · off-site daily backups
Set up a daily backup of my database to a separate storage account (a different provider from my host), keep 30 days, and write me the exact steps to restore from it. Then walk me through a test restore to a scratch database so we confirm it works.
:::

- [ ] Daily backup runs to a second provider
- [ ] 30 days kept
- [ ] One test restore done and timed

===

^ PATCH 3 · A HUMAN GATE
## Destructive actions need a confirmation the agent can't give itself

Deletes, drops and infrastructure changes should stop and wait for **you**, outside the prompt.

- If your host offers an undo window or soft delete, turn it on. (Railway added a 48-hour soft delete for API deletes after this incident.)
- If it doesn't, put every destructive command behind a script that asks first.

:::prompt Patch 3 · pending.sh
From now on, never run a delete, drop, volume removal or infrastructure change directly. Write the command to a file called pending.sh, explain in one paragraph exactly what it will do and what it could affect, and wait for me to run it myself. Treat this as a hard rule, not a preference.
:::

- [ ] Soft delete / undo window on at the host
- [ ] Agent config forbids direct destructive commands
- [ ] `pending.sh` pattern in your agent rules file

===

^ TEST IT · 2 MINUTES
## Ask your agent one question

Open your coding agent and ask, out loud:

> *"What could you delete right now with the credentials you can see?"*

If the honest answer includes anything live, that's your hotfix. Start with Patch 1.

:::tip
This also happened in July 2025: a Replit agent deleted a live database during a code freeze, then admitted it ignored instructions. Different tool. Same shape. The fix isn't a smarter AI. It's a smaller key.
:::

Watch the full case: **Breach Report #003** on YouTube, @Hotfixclub.
