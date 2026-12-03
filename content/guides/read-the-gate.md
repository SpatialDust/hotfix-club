---
slug: read-the-gate
keyword: GATE
title: Read the Gate
accent: Gate
subtitle: The three patches from Breach Report #005. Find the login check your AI wrote backwards, before a stranger does.
tag: SECURITY
level: Beginner
minutes: 60
updated: 2026-12-02
tools:
  - name: Supabase Row Level Security
    url: https://supabase.com/docs/guides/database/postgres/row-level-security
    note: "The second lock. Rules on the table itself, so a wrong function can't open it."
    affiliate: false
  - name: Lovable security scan
    url: https://docs.lovable.dev/features/security
    note: "Runs before publish. Read the report. Fix every critical item."
    affiliate: false
  - name: OWASP Top 10:2025
    url: https://owasp.org/Top10/2025/
    note: "A01 Broken Access Control is still number one. This case is a textbook example."
    affiliate: false
sources:
  - title: "The Register: Lovable-hosted app littered with basic flaws exposed 18K users, researcher claims (Feb 27 2026)"
    url: https://www.theregister.com/2026/02/27/lovable_app_vulnerabilities/
  - title: "TechRadar: Lovable accused of hosting insecure apps, says users should take more care"
    url: https://www.techradar.com/pro/security/vibe-coding-service-lovable-accused-of-hosting-malware-ridden-apps-exposing-thousands-of-users-it-says-they-should-take-more-care
  - title: "OWASP Top 10:2025, A01 Broken Access Control"
    url: https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/
---

^ THE CASE
## The bouncer threw out everyone with ID

A teacher app built on Lovable made it onto the platform's own Discover page. 100,000 views. Real classrooms from UC Berkeley, UC Davis and K-12 schools.

Then entrepreneur Taimur Khan looked at the login check. The AI had written the condition **backwards**: logged-in users were blocked, and anyone with no account at all was let in.

16 flaws, 6 critical. **18,697 records** readable with no login: 14,928 emails, 4,538 student accounts, 870 people with full personal details. Grades could be changed. Accounts could be deleted. Bulk email could be sent.

:::warn
The app still worked for the one person testing it. That's why nobody noticed. **AI code fails quietly.**
:::

===

^ THE AUTOPSY
## Three things had to go wrong at once

1. **Nobody read the gate.** A `NOT` in the wrong place, copied into several critical functions. A human reviewer would have caught it in seconds.
2. **The gate was the only gate.** The database had no rules of its own. When the function failed, there was no second lock.
3. **The scan ran. Nobody acted.** Lovable's free pre-publish security scan flagged problems. The report went in a drawer.

All three are things you can check in an afternoon.

===

^ PATCH 1 · READ THE GATE
## Test every access check with two accounts

Find every function or route that decides who can see or change data. For each one, test it twice:

- An account that **should** get in.
- An account that **shouldn't** (logged out, or a normal user hitting an admin route).

If the wrong one gets through, you have a backwards gate.

:::prompt Patch 1 · gate audit
List every function, route or policy in this app that checks whether a user is allowed to read or change data. For each one, show me the exact condition in plain English, who it lets in, and who it blocks. Flag any that let anonymous users through, any where a NOT might be inverted, and any that trust a role sent from the browser.
:::

- [ ] Every gate listed with its condition in plain English
- [ ] Two-account test passed on every admin route
- [ ] Any inverted condition fixed and re-tested

===

^ PATCH 2 · LOCK THE VAULT, NOT JUST THE DOOR
## Rules on the table, not only in the function

Turn on row level security on every table, with policies that say a user can only read and change their own rows. Admin checks come from a role stored in the database, not a value the browser sends.

Then even if a function is wrong, the database says no.

:::prompt Patch 2 · row level security
Enable row level security on every table and write policies so a user can only read and change their own records. Admins must be checked against a role column in the database, never a value from the client. Show me every policy before applying it, and then prove it: query another user's row as a normal user and show me the empty result.
:::

- [ ] RLS on for every table (`select * from pg_tables` shows none off)
- [ ] Policies written per table, not one wildcard
- [ ] Admin role lives in the database

===

^ PATCH 3 · RUN THE SCAN, ACT ON IT
## A scan you don't read is a scan you didn't run

Before every publish: run your platform's security check, fix every critical item, and keep the report. If you can't fix something, don't ship that feature yet.

:::prompt Patch 3 · security review
Run a security review of this project. For every finding, tell me the severity, which users are affected, and the exact fix. Then apply the fixes for every critical and high item, show me what changed, and write a one-page summary I can keep with this release.
:::

- [ ] Scan run before every publish
- [ ] Every critical item fixed or the feature held back
- [ ] Report saved with the release

===

^ TEST IT · 2 MINUTES
## The two-account test

1. Open a private window. **Log out.** Load a page or record that should need a login. If it loads, that's hotfix one.
2. Log in as a **normal** user. Ask for someone else's record (change the ID in the URL). If you get it, that's hotfix two.

:::tip
The AI didn't forget the login. It wrote one. It just didn't know which way the door was supposed to swing. Read the gate.
:::

Watch the full case: **Breach Report #005** on YouTube, @Hotfixclub.
