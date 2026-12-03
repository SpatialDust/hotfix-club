---
slug: the-notebook
keyword: SCAN
title: Clean the Notebook
accent: Notebook
subtitle: The three patches from Breach Report #004. Find the secrets your AI coding tool wrote to disk, before someone else does.
tag: SECURITY
level: Beginner
minutes: 45
updated: 2026-12-02
tools:
  - name: gitleaks
    url: https://github.com/gitleaks/gitleaks
    note: "Free, open-source secret scanner. Catches about half. Run it anyway."
    affiliate: false
  - name: TruffleHog
    url: https://github.com/trufflesecurity/trufflehog
    note: "The other free scanner. Run both; they miss different things."
    affiliate: false
  - name: 1Password Developer
    url: https://developer.1password.com/
    note: "Keep secrets in a vault and inject them at run time, so there is nothing to leak."
    affiliate: false
sources:
  - title: "The Hacker News: Claude Code's \"Don't Ask Again\" file exposes passwords and keys (Apiiro research, Nov 7 2026)"
    url: https://thehackernews.com/2026/11/claude-codes-dont-ask-again-file.html
  - title: "GitHub issue #5544, opened Aug 11 2025, closed as not planned"
    url: https://github.com/anthropics/claude-code/issues/5544
  - title: "OWASP Top 10:2025, A02 Security Misconfiguration"
    url: https://owasp.org/Top10/2025/A02_2025-Security_Misconfiguration/
---

^ THE CASE
## 104,185 notebooks. 1,379 live secrets.

Every time you tell your AI coding tool **"Yes, and don't ask again,"** it writes the approved command to a small file in your project: `.claude/settings.local.json`.

The *whole* command. If the command had a database URL with the password in it, the password is now in the notebook.

In November 2026, security firm Apiiro searched public GitHub for that one file and found **104,185 copies**. 1,122 of them held a secret: 379 database passwords, 43 SSH logins, 42 GitHub/GitLab/npm tokens, 23 AWS keys.

:::warn
The bug was reported in **August 2025**. A bot closed the ticket as "not planned." Nothing changed for 217 days.
:::

===

^ THE AUTOPSY
## Three things had to go wrong at once

1. **The notebook saves the whole command.** Not "you approved psql." The exact line, password and all.
2. **Nobody put the file in `.gitignore`.** So `git push` shipped it. 211 forks of 74 repos carried the secrets further, and 734 more were sitting in old commits.
3. **The scanners missed half.** gitleaks caught 564 of 1,122. TruffleHog caught 643. 215 slipped past both.

All three are things you can fix tonight.

===

^ PATCH 1 · FIND AND ROTATE
## Search every repo you own for the notebook

Open each project and look for `.claude/settings.local.json`. Then search inside it for the three strings that mean trouble:

- `postgres://` or `mysql://` (database URLs with passwords)
- `sk-` (API keys)
- `AKIA` (AWS access keys)

Found one? **Rotate the secret first.** Deleting the file does not delete the history. The old password stays in git until you change it.

:::prompt Patch 1 · secret inventory
Scan this project for files that may contain secrets: connection strings, API keys, tokens and passwords, including .claude/settings.local.json, .env files and any other settings files. List each file and the line it's on, tell me which service each secret belongs to, and give me the exact steps to rotate every one.
:::

- [ ] Every repo searched for `.claude/settings.local.json`
- [ ] Every secret found has been rotated at the provider
- [ ] Old secret confirmed dead (try it once, expect "denied")

===

^ PATCH 2 · MAKE THE NOTEBOOK PRIVATE
## Remove it from git, keep it on disk

The file is useful locally. It just must never ship.

```
git rm --cached .claude/settings.local.json
echo ".claude/settings.local.json" >> .gitignore
git commit -m "untrack local agent settings"
```

If the secret is in old commits, rewrite history with `git filter-repo` (or BFG), then force-push. Rotating the secret matters more than scrubbing history, so do that first.

:::prompt Patch 2 · untrack and scrub
Add .claude/settings.local.json, .env and .env.* to .gitignore. Remove them from the git index without deleting them from disk. Then check whether any of them appear in past commits; if they do, show me the git filter-repo command to remove them and explain what force-pushing will do to collaborators before I run it.
:::

- [ ] `.claude/settings.local.json` in `.gitignore` on every project
- [ ] File untracked (`git ls-files` doesn't list it)
- [ ] History scrubbed if a secret was ever committed

===

^ PATCH 3 · NEVER PUT A SECRET IN A COMMAND
## The notebook can't leak what you never typed

Put secrets in environment variables or a vault, and reference them by name:

- `psql "$DATABASE_URL"` instead of `psql "postgres://user:pass@..."`
- `aws` with a profile, not with keys on the command line
- A `.env` file that is **already** in `.gitignore`

Then the notebook records `psql "$DATABASE_URL"`. Useless to anyone else.

:::prompt Patch 3 · secrets out of commands
Go through my shell history, scripts and agent settings for commands that contain a secret inline. For each one, rewrite it to read the secret from an environment variable or a .env file, and show me the before and after. Then add a pre-commit hook that blocks any commit containing a string that looks like a key or connection string.
:::

- [ ] No secret typed inline in any command
- [ ] Pre-commit secret check installed (gitleaks `protect` or similar)
- [ ] Team rule written down: secrets by name, never by value

===

^ TEST IT · 60 SECONDS
## Open the notebook

```
cat .claude/settings.local.json | grep -E "postgres://|mysql://|sk-|AKIA"
```

If anything prints, that's your hotfix. Start with Patch 1.

:::tip
Run **both** free scanners before every release. They catch different things, and together they still miss some. Treat a clean scan as "nothing obvious," not "nothing."
:::

Watch the full case: **Breach Report #004** on YouTube, @Hotfixclub.
