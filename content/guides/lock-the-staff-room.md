---
slug: lock-the-staff-room
keyword: ADMIN
title: Lock the Staff Room
accent: Staff Room
subtitle: The three patches from Breach Report #001, so nobody walks into your admin panel by typing /admin.
tag: SECURITY
level: Beginner
minutes: 60
updated: 2026-12-02
tools:
  - name: Supabase Security Advisor
    url: https://supabase.com/docs/guides/observability/advisors
    note: "Flags tables without RLS and risky views, right in the dashboard."
  - name: OWASP Cheat Sheet, Authorization
    url: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
    note: "The plain-language rules for who is allowed to do what."
sources:
  - title: "The Baudr case (Pasquale Pillitteri, Mar 2026)"
    url: https://pasqualepillitteri.it/en/news/428/baudr-case-vibe-coding-security
  - title: "Wiz Research: Hacking Moltbook"
    url: https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys
  - title: "OWASP Top 10:2025, A01 Broken Access Control"
    url: https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/
  - title: "Supabase Docs: Row Level Security"
    url: https://supabase.com/docs/guides/database/postgres/row-level-security
---

^ THE CASE
## A €40 social network, hacked in hours

In March 2026 an Italian streamer launched a social network he had built with AI for about €40. Within hours strangers were deleting accounts, including his.

Nobody picked a lock. According to the researchers who analyzed it, the admin page had **no login check on the server**. Anyone could type `/admin` after the address and walk in.

:::warn
The AI built exactly what it was asked for: an admin panel. Nobody asked it *who is allowed to use it*. That question is the whole guide.
:::

Three patches below. If you built anything with AI, do all three this week.

===

^ THE CLUB
## Front door, dance floor, staff room

Think of your app like a club.

- **Front door = login.** Show your ID, you get in.
- **Dance floor = what members can see.** Their own profile, their own messages.
- **Staff room = the admin panel.** See everyone, edit anything, delete anyone.

On the hacked app the front door had a bouncer. The staff room didn't.

:::tip
Hiding the admin *link* is not a lock. If the page exists, anyone who guesses the address gets the same page you do. Real security happens on the **server**, on **every** request.
:::

===

^ PATCH 1 · THE STAFF ROOM
## Every admin page checks on the server

Each admin page **and** each admin action (delete user, edit profile, export data) must check two things on the server, every time:

1. Is this person logged in?
2. Does this person have the **admin role**?

If either is no, return `403 Forbidden`. Don't redirect to the dashboard, don't show an empty page. A hard no.

:::prompt Patch 1 · lock every admin route
Find every admin page and every admin API route in this project. For each one, add a server-side check that the user is logged in AND has the admin role. Return 403 Forbidden otherwise. Do not rely on hiding links or on checks that run only in the browser. Show me the list of routes you changed and the check you added to each.
:::

- [ ] Admin pages return 403 when logged out
- [ ] Admin pages return 403 for a normal user
- [ ] Admin **actions** (not just pages) are checked too

===

^ PATCH 2 · EVERY REQUEST
## Check who is asking, every single time

The analysis of the hacked app found the data endpoints weren't checking who was asking either. Members could fetch other members' data.

Rule: when someone asks for a profile, a message or an order, the server checks that **this** user is allowed to see **that** row.

If you use Supabase, that means **row level security on, with a policy per table**. If you use your own API, it means a check inside every handler, not just in the login page.

:::prompt Patch 2 · every row, every request
Review every database table and every API route. Make sure a user can only read and change their own rows. If we use Supabase, enable row level security on every table and write policies that use auth.uid(). Show me each policy. If we use a custom API, add an ownership check inside each handler and show me the diff.
:::

- [ ] RLS is on for every table (including waitlists, logs, contact forms)
- [ ] No policy uses `USING (true)` on a table with personal data
- [ ] A logged-in test user cannot read another user's rows

===

^ PATCH 3 · SURVIVABLE
## Assume something goes wrong. Make it survivable.

The real damage on the hacked app wasn't one bad request. It was **thousands of accounts deleted in bulk** before anyone noticed.

Limit how fast anything can be deleted. Keep backups somewhere else. Log who did what.

:::prompt Patch 3 · rate limits, soft deletes, audit log
Add rate limits to every write and delete route. Change hard deletes to soft deletes (a deleted_at column) so records can be restored. Set up daily backups to a separate storage location and write me the restore steps. Add an audit log that records who performed every admin action and when.
:::

- [ ] Deletes are soft (restorable)
- [ ] Write/delete routes are rate limited
- [ ] Backups live somewhere else and you have restored one on purpose

===

^ TEST IT · 5 MINUTES
## Try to break in before someone else does

Do this on your own app, today.

1. Open a **private window** (logged out).
2. Type your app's address followed by `/admin`. Then try `/dashboard`, `/users`, `/api/admin`.
3. If **anything** loads, that's your hotfix. Do Patch 1 now.
4. Log in as a throwaway test user. Ask your app for **somebody else's** profile or order (change the id in the address, or watch the network tab).
5. If you get it, Patch 2 is your next job.

:::tip
Only ever test apps you own. Nothing here is a guide to attacking anyone else's app.
:::

===

^ WHY THIS KEEPS HAPPENING
## Works is not the same as safe

- AI code now compiles cleanly more than 95% of the time but passes security checks only around 55% of the time (Veracode testing, cited in Breach Report #001).
- A few weeks before Baudr, Wiz Research found Moltbook, another AI-built social network, with an open database: 1.5 million tokens and 35,000 email addresses.
- Different apps. Same missing question: *who is allowed in?*

Watch the full case: **Breach Report #001** on YouTube, @Hotfixclub.
