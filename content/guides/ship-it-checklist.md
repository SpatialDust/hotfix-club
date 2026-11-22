---
slug: ship-it-checklist
keyword: SHIP
title: The Ship-It Checklist
accent: Ship-It
subtitle: 20 checks to run before real users touch your vibe-coded app.
tag: LAUNCH
level: Beginner
minutes: 120
updated: 2026-11-21
tools:
  - name: Gitleaks
    url: https://github.com/gitleaks/gitleaks
    note: "Free secret scanner for your repo history."
  - name: Sentry
    url: https://sentry.io
    note: "Error tracking with a free tier. See crashes before users report them."
  - name: UptimeRobot
    url: https://uptimerobot.com
    note: "Free uptime checks that email you when your site goes down."
  - name: Dependabot
    url: https://docs.github.com/en/code-security/dependabot
    note: "Free on GitHub. Opens PRs when a dependency has a known vulnerability."
sources:
  - title: "OWASP Top 10:2025"
    url: https://owasp.org/Top10/2025/
  - title: "Stripe Docs: Verify webhook signatures"
    url: https://docs.stripe.com/webhooks/signature
  - title: "Supabase Docs: Database backups"
    url: https://supabase.com/docs/guides/platform/backups
  - title: "Supabase Docs: Row Level Security"
    url: https://supabase.com/docs/guides/database/postgres/row-level-security
  - title: "GitHub Docs: About push protection"
    url: https://docs.github.com/en/code-security/concepts/secret-security/about-push-protection
  - title: "Vite Docs: Env variables and modes"
    url: https://vite.dev/guide/env-and-mode
---

^ HOW TO USE THIS
## 20 checks. 8 areas. One afternoon.

Your app works on your laptop. This checklist is about what happens when **strangers** use it: people who click weird things, share links, sign up twice, and occasionally try to break in.

Go area by area. Each check has a **how to check** line. Score yourself on the last page.

| Area | Checks |
|---|---|
| Secrets | 1–2 |
| Data access | 3–5 |
| Login | 6–8 |
| Payments | 9–10 |
| Abuse and cost | 11–13 |
| Backups and environments | 14–16 |
| Errors and uptime | 17–18 |
| Legal basics | 19–20 |

:::tip
Got a 🔴 on checks 1–5 or 9–10? Fix those before launch. The rest can follow in week one.
:::

===

^ SECRETS · 1–2
## Keep the keys out of sight

**1. No secret keys in the browser.**
Secret API keys (AI providers, Stripe `sk_`, Supabase secret / `service_role`, database URLs) must never be in frontend code or behind `NEXT_PUBLIC_`, `VITE_` or `EXPO_PUBLIC_` variables. Those get baked into your public JavaScript.

*How to check:* build the app, then search the output folder for `sk_`, `sk-`, `service_role` and `sb_secret_`.

**2. No secrets in your git history.**
Deleted lines live on in old commits.

*How to check:* run `gitleaks git -v .` in the repo. Rotate anything it finds **before** cleaning history. Keep GitHub push protection on.

:::tip
Deep dive: comment **KEYS** for the Leaked Key Rescue Kit.
:::

===

^ DATA ACCESS · 3–5
## Users only see their own stuff

**3. Every table and bucket has rules.**
Supabase: RLS on for every exposed table, policies for each action. Firebase: no `allow read, write: if true`.

*How to check:* Supabase **Security Advisor**; Firebase **Rules Playground**.

**4. User B can't read User A's data.**
The most common real-world leak is "change the ID in the URL and see someone else's order."

*How to check:* make two accounts. As User B, request User A's records by ID, and try to edit or delete them. All should fail.

**5. Users can't edit privileged fields.**
`role`, `is_admin`, `credits`, `plan`, `paid` should only change from server code.

*How to check:* as a normal user, send an update that sets `role` to `admin` on your own profile. It should be rejected.

:::tip
Deep dive: comment **LOCK** for Lock Down Your Database.
:::

===

^ LOGIN · 6–8
## Auth that holds up

**6. Sensible sign-up settings.**
Email confirmation on (or a clear reason it's off), a minimum password length, and no test accounts with easy passwords left in production.

*How to check:* sign up with a throwaway email and see what's enforced.

**7. Every protected endpoint checks the session on the server.**
Hiding a button is not security. If an API route does something for a user, it must verify who's calling, on the server, every time.

*How to check:* call a protected API route with no login (curl or the browser's network tab, with cookies cleared). It should return 401.

**8. Redirect URLs are locked to your domains.**
Password reset and OAuth sign-in should only send users back to URLs you control, not to any URL in the request.

*How to check:* review the redirect allow list in your auth provider settings. Remove `localhost` and wildcard entries from production.

===

^ PAYMENTS · 9–10
## Get paid without getting played

**9. Webhooks verify the signature.**
Anyone can POST fake "payment succeeded" events to your webhook URL. Stripe signs every event; your handler must check it using the **raw** request body, the `Stripe-Signature` header and your endpoint secret.

```js
const event = stripe.webhooks.constructEvent(
  rawBody, req.headers["stripe-signature"], process.env.STRIPE_WEBHOOK_SECRET
);
```

*How to check:* send a request to your webhook without a valid signature. It must be rejected (400).

**10. Access is granted by the webhook, not the success page.**
The "thanks for paying" page can be visited by typing the URL. Unlock features only when the verified webhook arrives, and skip events you've already processed so retries don't double-credit.

*How to check:* visit your success URL directly without paying. Nothing should unlock.

===

^ ABUSE AND COST · 11–13
## Don't let one person run up your bill

**11. Rate limits on login and AI endpoints.**
Without limits, bots can guess passwords or burn through your AI credits in minutes.

*How to check:* hit the endpoint 50 times quickly. You should start getting 429 responses.

**12. Spend caps and alerts on every paid API.**
Set monthly limits and email alerts with your AI, email, SMS and cloud providers.

*How to check:* open each provider's billing page and confirm a limit and an alert exist.

**13. Inputs are validated on the server.**
Limit text length, check types, and restrict uploads by file type and size. Client-side checks are for convenience only.

*How to check:* send a 5 MB string or a `.exe` renamed to `.png`. It should be refused.

===

^ BACKUPS AND ENVIRONMENTS · 14–16
## Be able to undo a bad day

**14. Backups exist, and you've tested a restore.**
Supabase Pro keeps daily backups; on the free plan, Supabase recommends exporting regularly with `supabase db dump` and keeping copies off-site. Uploaded files in Storage are not part of database backups.

*How to check:* restore last night's backup into a spare project once. If you've never restored, you don't really have a backup.

**15. Development and production are separate.**
Separate projects, databases and keys. Testing a migration on real user data is how data disappears.

*How to check:* your local `.env` should point at a dev project, not production.

**16. Dependencies are checked for known holes.**
Software supply chain failures are #3 on the OWASP Top 10 for 2025.

*How to check:* run `npm audit`, and turn on Dependabot alerts in your GitHub repo settings.

===

^ ERRORS AND UPTIME · 17–18
## Know before your users do

**17. Errors are tracked, and users see friendly messages.**
Users should never see stack traces, SQL errors or file paths. You should see all of them, in an error tracker.

*How to check:* trigger an error on purpose. The user sees a plain message; your tracker gets the details.

**18. Something tells you when the site is down.**
A free uptime monitor that checks your homepage and one key API route every few minutes, and emails you on failure.

*How to check:* pause the monitor's target (or point it at a bad URL) and confirm the alert arrives.

===

^ LEGAL BASICS · 19–20
## The paperwork that saves you later

**19. A privacy policy that matches reality.**
List what you collect, why, and who you share it with, including analytics tools, email providers and the AI APIs that see user content.

*How to check:* compare your policy with the third-party services in your code and `.env`. Every one should be mentioned.

**20. Terms, contact and a way to delete data.**
Basic terms of service, a working contact email, and a way for users to delete their account and data on request.

*How to check:* ask yourself, "If a user emailed today asking to delete everything, how long would it take?"

:::warn
This page is a starting point, not legal advice. Rules depend on where you and your users are. If you handle health, money or kids' data, talk to a lawyer.
:::

===

^ COPY-PASTE PROMPTS
## Make your AI run the audit

:::prompt Pre-launch security review
Act as a senior security reviewer doing a pre-launch review of this app. Check: secrets in code or browser-prefixed env vars, database access rules on every table and bucket, server-side session checks on every API route, privileged fields users could edit, webhook signature verification using the raw body, rate limiting on auth and AI routes, server-side input validation, and error messages that leak internals. For each issue give severity (critical/high/medium/low), file and line, and the exact fix. Don't change code yet.
:::

:::prompt Add rate limiting
Add rate limiting to my login, sign-up, password reset and AI endpoints. Use a store that works on my hosting setup, limit by user ID when logged in and by IP when not, return 429 with a Retry-After header, and make the limits easy to change in one config file.
:::

:::prompt Write my privacy policy draft
List every third-party service this codebase sends user data to (analytics, auth, database, email, payments, AI APIs, error tracking), what data each receives, and why. Then draft a plain-English privacy policy based only on that list, with placeholders where I need to fill in company details. Mark anything a lawyer should review.
:::

===

^ SCORECARD
## Your launch score

Give each check 🟢 (done), 🟡 (partly) or 🔴 (not yet).

- [ ] 1 No secrets in the browser bundle
- [ ] 2 Clean git history, push protection on
- [ ] 3 Rules on every table and bucket
- [ ] 4 Two-account test passes
- [ ] 5 Privileged fields locked
- [ ] 6 Sensible sign-up settings
- [ ] 7 Server checks session on every protected route
- [ ] 8 Redirect URLs locked down
- [ ] 9 Webhook signatures verified
- [ ] 10 Access granted by webhook, not success page
- [ ] 11 Rate limits on auth and AI
- [ ] 12 Spend caps and alerts
- [ ] 13 Server-side input validation
- [ ] 14 Backups plus a tested restore
- [ ] 15 Separate dev and prod
- [ ] 16 Dependency alerts on
- [ ] 17 Error tracking, friendly errors
- [ ] 18 Uptime alerts
- [ ] 19 Accurate privacy policy
- [ ] 20 Terms, contact, data deletion

**18–20 green:** ship it. **14–17:** ship, fix the rest this week. **Under 14, or any red on 1–5 / 9–10:** fix first.
