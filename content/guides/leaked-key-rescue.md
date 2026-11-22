---
slug: leaked-key-rescue
keyword: KEYS
title: The Leaked Key Rescue Kit
accent: Leaked Key
subtitle: Find, kill and prevent leaked API keys in your vibe-coded app, in about an hour.
tag: SECURITY
level: Beginner
minutes: 60
updated: 2026-11-21
tools:
  - name: Gitleaks
    url: https://github.com/gitleaks/gitleaks
    note: "Free, open-source secret scanner for repos and git history."
  - name: TruffleHog
    url: https://github.com/trufflesecurity/trufflehog
    note: "Open-source scanner that can check whether a found key still works."
  - name: git-filter-repo
    url: https://github.com/newren/git-filter-repo
    note: "The history-rewriting tool GitHub's own docs point to."
sources:
  - title: "GitHub Docs: Removing sensitive data from a repository"
    url: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
  - title: "GitHub Docs: About push protection"
    url: https://docs.github.com/en/code-security/concepts/secret-security/about-push-protection
  - title: "Next.js Docs: Environment variables"
    url: https://nextjs.org/docs/app/guides/environment-variables
  - title: "Vite Docs: Env variables and modes"
    url: https://vite.dev/guide/env-and-mode
  - title: "Supabase Docs: API keys"
    url: https://supabase.com/docs/guides/api/api-keys
---

^ THE PROBLEM
## Your key is probably not where you think it is

When an AI tool writes your app, it wants the app to *work*. The fastest way to make an API call work is to paste the key right next to the call. That's how keys end up in places strangers can read.

Keys leak in three places:

- **Git history.** You deleted the line, but the old commit still has it. Pushing to a public repo publishes every commit, not just the latest one.
- **The browser bundle.** Anything your frontend uses gets shipped to every visitor. Open DevTools, search the JS, and it's there.
- **Everything else.** Screenshots, screen recordings, error logs, support tickets, and prompts you pasted into a chatbot.

:::warn
Assume automated scanners find a public key within minutes. Treat "it was only public for a second" as "it's leaked."
:::

===

^ KNOW THE DIFFERENCE
## Public keys vs. secret keys

Some keys are *designed* to be public. Others hand over the keys to the kingdom. Learn which is which before you panic, or before you relax.

| Safe in the browser | Never in the browser |
|---|---|
| Supabase publishable / `anon` key | Supabase secret / `service_role` key |
| Stripe publishable key (`pk_...`) | Stripe secret key (`sk_...`) and webhook secret |
| Firebase web config object | OpenAI, Anthropic, Gemini and other AI keys |
| Map / analytics public IDs | Database connection strings, SMTP passwords |

:::tip
The rule of thumb: **if the browser can see it, it's public.** A "public" key is only safe because something else (Row Level Security, domain limits, server checks) is doing the protecting.
:::

Supabase's docs are blunt about it: the secret key skips every Row Level Security policy, so it must never leave a server you control.

===

^ THE PREFIX TRAP
## One prefix ships your secret to every visitor

Frameworks only send variables to the browser when you tell them to, and the way you tell them is a prefix. Put a secret behind one of these and it gets baked into your public JavaScript at build time.

| Framework | Prefix that goes to the browser |
|---|---|
| Next.js | `NEXT_PUBLIC_` |
| Vite (React, Vue, Svelte) | `VITE_` |
| Expo / React Native | `EXPO_PUBLIC_` |
| Create React App | `REACT_APP_` |

```bash
# .env  (Vite example)
VITE_SUPABASE_URL=https://xyz.supabase.co     # fine, public
VITE_OPENAI_KEY=sk-...                        # LEAKED on next build
OPENAI_KEY=sk-...                             # server only, good
```

:::warn
Renaming the variable isn't enough if a component still imports a server-only file. One `import` from a client component can pull your admin client into the bundle.
:::

===

^ STEP 1 · FIND
## Scan your repo and your build

Run these from your project folder. Both scanners are free and read your **whole git history**, not just today's files.

```bash
# Option A: Gitleaks (scans every commit)
gitleaks git -v .

# Option B: TruffleHog (flags keys that still work)
trufflehog git file://. --results=verified
```

Then check what you actually ship. Build the app and search the output:

```bash
npm run build
grep -rnE "sk_live|sk-[A-Za-z0-9]{20}|service_role|sb_secret_" \
  dist .next/static build 2>/dev/null
```

:::tip
No hits in the build and no hits in history? Great. Skip to Step 4 and lock the door so it stays that way.
:::

===

^ STEP 2 · ROTATE
## Found one? Rotate first. Clean up second.

Deleting the line does **not** un-leak the key. GitHub's own guidance says the first step for any exposed secret is to revoke or rotate it. Do it in this order:

1. **Revoke or roll the key** in the provider's dashboard (Stripe, OpenAI, Supabase, etc.). Create a new one.
2. **Put the new key in your host's environment settings** (Vercel, Netlify, Render, Supabase secrets). Not in code.
3. **Redeploy** so the app uses the new key.
4. **Check the provider's usage and logs** for charges or activity you didn't make.
5. **Only now** clean the old key out of git history (next page).

:::warn
If it was a Supabase secret / `service_role` key, assume someone could have read or changed any row. Check recent data changes and new users after you rotate.
:::

===

^ STEP 3 · SCRUB
## Remove it from git history

After rotating, scrub the old secret so it stops showing up in your repo and in scanner results. GitHub's docs use `git-filter-repo` (version 2.47 or newer has the flag below).

```bash
pip install git-filter-repo        # or: brew install git-filter-repo

# Back up first. Then, from a fresh clone:
git filter-repo --sensitive-data-removal --invert-paths --path .env

# Or replace a specific string everywhere:
#   passwords.txt contains:  sk-oldkey123==>REMOVED
git filter-repo --sensitive-data-removal --replace-text ../passwords.txt

git push --force --mirror origin
```

:::warn
Rewriting history can't reach forks or other people's clones. That's exactly why rotating comes first: once the key is dead, a stale copy is harmless.
:::

===

^ STEP 4 · MOVE IT
## Put the key behind your own server

If the browser needs to call a paid API, it should call **your** endpoint, and your endpoint calls the API with the key. The key never leaves the server.

```ts
// app/api/chat/route.ts  (Next.js route handler, runs on the server)
export async function POST(req: Request) {
  const { message } = await req.json();
  // 1) check the user is logged in here
  // 2) check rate limits here
  const r = await fetch("https://api.openai.com/v1/responses", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${process.env.OPENAI_KEY}`, // server only
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ model: "gpt-5-mini", input: message }),
  });
  return Response.json(await r.json());
}
```

Same idea works with Supabase Edge Functions, Netlify or Vercel functions, Cloudflare Workers, or a tiny Express server.

===

^ STEP 5 · LOCK THE DOOR
## Stop the next leak before it happens

- [ ] Add `.env*` to `.gitignore`, and commit a `.env.example` with fake values so teammates and AI tools know the variable names.
- [ ] Keep GitHub **push protection** on. For your own pushes to public repos it's on by default and blocks commits that contain known secret formats.
- [ ] Add a pre-commit scan so leaks get caught on your machine (then run `pre-commit install`):

```bash
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.30.1   # run `pre-commit autoupdate` for the latest
    hooks:
      - id: gitleaks
```

- [ ] Tell your AI tool the rule up front (prompt on page 11). It will follow it most of the time. Scan anyway.

===

^ LIMIT THE BLAST RADIUS
## When a key does leak, make it hurt less

You can't guarantee a key never leaks. You can make sure a leaked key can't empty your bank account.

- **Set spend limits and budget alerts** on every AI and cloud provider you use. A stolen AI key can run up a big bill overnight.
- **Use restricted or scoped keys** where the provider offers them. Stripe lets you create restricted keys that can only touch the resources you pick.
- **One key per environment.** Separate keys for local, preview and production, so a dev leak doesn't touch real users.
- **One key per app.** If a side project leaks, you rotate one key, not your whole life.
- **Write down where each key lives** (a simple list is fine) so rotating takes minutes, not an afternoon of hunting.

===

^ COPY-PASTE PROMPTS
## Make your AI do the boring part

:::prompt Audit my repo for exposed secrets
Act as a security reviewer. Search this entire codebase for hardcoded secrets: API keys, tokens, passwords, connection strings, private keys, webhook secrets. Also flag any environment variable with a browser prefix (NEXT_PUBLIC_, VITE_, EXPO_PUBLIC_, REACT_APP_) that holds something secret, and any client component that imports a file that reads a server-only secret. List each finding with file, line, what it is, and whether it ships to the browser. Do not print the secret values; mask all but the last 4 characters.
:::

:::prompt Move my API calls server-side
For every place my frontend calls a paid third-party API directly with a key, create a server-side endpoint (route handler / edge function) that makes the call instead, reads the key from a server-only environment variable, checks the user is logged in, and returns only the fields the UI needs. Update the frontend to call the new endpoint. Show me the list of env variables I need to set in my host.
:::

:::prompt Set a standing rule
From now on in this project: never write a secret value into code, never put a secret in a variable with a browser prefix, read secrets only from server-side environment variables, and keep .env files out of git. If a feature seems to need a secret in the browser, stop and tell me instead of doing it.
:::

===

^ CHECKLIST
## The 10-minute leak check

- [ ] Ran a history scan (Gitleaks or TruffleHog) and got zero live findings
- [ ] Searched the production build for secret patterns, nothing found
- [ ] No secrets behind `NEXT_PUBLIC_`, `VITE_`, `EXPO_PUBLIC_` or `REACT_APP_`
- [ ] Every leaked key was rotated, then the new one set in the host, then redeployed
- [ ] Provider usage and logs checked for activity you didn't do
- [ ] Old secrets scrubbed from git history
- [ ] Paid API calls go through your own server endpoint
- [ ] `.env*` ignored, `.env.example` committed
- [ ] Push protection on, pre-commit scanner installed
- [ ] Spend limits and budget alerts set on every paid API
