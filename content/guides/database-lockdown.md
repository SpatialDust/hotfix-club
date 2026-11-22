---
slug: database-lockdown
keyword: LOCK
title: Lock Down Your Database
accent: Lock Down
subtitle: The Supabase and Firebase rules that keep strangers out of your users' data.
tag: SECURITY
level: Beginner to intermediate
minutes: 90
updated: 2026-11-21
tools:
  - name: Supabase Security Advisor
    url: https://supabase.com/docs/guides/observability/advisors
    note: "Built into the dashboard. Flags tables without RLS and risky views."
  - name: Firebase Rules Playground
    url: https://firebase.google.com/docs/rules/simulator
    note: "Test Firestore and Storage rules in the console before you deploy."
sources:
  - title: "Supabase Docs: Row Level Security"
    url: https://supabase.com/docs/guides/database/postgres/row-level-security
  - title: "Supabase Docs: API keys"
    url: https://supabase.com/docs/guides/api/api-keys
  - title: "Supabase Docs: RLS performance and best practices"
    url: https://supabase.com/docs/guides/troubleshooting/rls-performance-and-best-practices-Z5Jjwv
  - title: "Firebase Docs: Avoid insecure rules"
    url: https://firebase.google.com/docs/rules/insecure-rules
  - title: "Firebase Docs: Basic security rules"
    url: https://firebase.google.com/docs/rules/basics
  - title: "OWASP Top 10:2025, A01 Broken Access Control"
    url: https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/
---

^ THE PROBLEM
## Your database is open to the internet. On purpose.

Supabase and Firebase let your frontend talk to the database directly. That's what makes them fast to build with. It also means **anyone** can send requests to your database using the same public key your app uses.

The only thing deciding what a stranger can read or change is your **rules**: Row Level Security (RLS) in Supabase, Security Rules in Firebase.

:::warn
Broken access control is #1 on the OWASP Top 10 for 2025, the same spot it held in 2021. It's the most common way real apps leak data, and AI-built apps are not an exception.
:::

This guide walks you through finding the gaps, closing them, and testing like an attacker would.

===

^ HOW SUPABASE DECIDES
## Keys, roles and policies in one picture

Every request carries a key, and every key maps to a Postgres role:

| Key you use | Role it becomes | Do policies apply? |
|---|---|---|
| Publishable / `anon` key, logged out | `anon` | Yes |
| Publishable key + logged-in user | `authenticated` | Yes |
| Secret / `service_role` key | `service_role` | **No, skips them all** |

Turning RLS on with **no** policies blocks everything through the API. Your app will look "broken" for a minute. That's the safe default. Then you add policies that allow exactly what each user should see.

:::tip
If your app only works with the secret key in the frontend, the app isn't working. It's wide open. Fix the policies instead.
:::

===

^ STEP 1 · FIND THE GAPS
## Which tables are unprotected?

Open the SQL editor and run:

```sql
select tablename, rowsecurity
from pg_tables
where schemaname = 'public'
order by rowsecurity, tablename;
```

Any row with `rowsecurity = false` is readable and writable by anyone with your public key (if the table has the default API grants).

Then open **Advisors → Security Advisor** in the dashboard. It flags tables with RLS disabled, views that expose data, and other common misses.

Also check for **views**:

```sql
select table_name from information_schema.views
where table_schema = 'public';
```

:::warn
Views skip RLS by default because they run as the user who created them. On Postgres 15+, fix each one with `alter view public.my_view set (security_invoker = on);`
:::

===

^ STEP 2 · LOCK IT
## Turn on RLS and add owner-only policies

This is the pattern for any table where each row belongs to one user:

```sql
alter table public.notes enable row level security;

create policy "read own notes" on public.notes
  for select to authenticated
  using ( (select auth.uid()) = user_id );

create policy "create own notes" on public.notes
  for insert to authenticated
  with check ( (select auth.uid()) = user_id );

create policy "edit own notes" on public.notes
  for update to authenticated
  using ( (select auth.uid()) = user_id )
  with check ( (select auth.uid()) = user_id );

create policy "delete own notes" on public.notes
  for delete to authenticated
  using ( (select auth.uid()) = user_id );

create index on public.notes (user_id);
```

Wrapping `auth.uid()` in `select` and indexing `user_id` are Supabase's own performance tips. They keep policies fast as the table grows.

===

^ COMMON MISTAKES
## Five policies that look safe but aren't

1. **`using (true)` on private data.** It means "everyone." Fine for a public blog post table, a disaster for messages or orders.
2. **"Any logged-in user."** `to authenticated using (true)` lets every user read every other user's rows. Signing up is free, so this is barely better than public.
3. **Update without `with check`.** `using` checks the row before the change. `with check` checks it after. Skip it and a user can move their row to someone else's account, or edit fields they shouldn't.
4. **Trusting user metadata.** Users can edit their own `user_metadata`. Never base "is admin" or "has paid" on it. Keep roles in a table the user can't write to.
5. **Forgetting views and functions.** A view without `security_invoker`, or a `security definer` function anyone can call, can hand out data your policies hide.

===

^ STEP 3 · STORAGE
## Lock your file buckets too

Uploaded files (avatars, receipts, IDs) live in Storage, and they need their own rules.

- **Public bucket** = anyone with the URL can download the file. Only use it for things that are truly public, like product images.
- **Private bucket** + policies on `storage.objects` for everything else.

A common pattern: store each user's files in a folder named after their user ID.

```sql
create policy "users manage own folder"
on storage.objects for all to authenticated
using (
  bucket_id = 'uploads'
  and (storage.foldername(name))[1] = (select auth.uid())::text
)
with check (
  bucket_id = 'uploads'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);
```

Then upload to `uploads/<user-id>/file.png` from your app.

===

^ STEP 4 · TEST LIKE AN ATTACKER
## Try to break in with your own public key

Your publishable key is in your frontend, so assume attackers have it. Use it yourself:

```bash
# Logged out: should return [] or only truly public rows
curl "https://YOUR-REF.supabase.co/rest/v1/notes?select=*" \
  -H "apikey: YOUR_PUBLISHABLE_KEY"
```

Then do the **two-account test**:

1. Sign up as User A and create some data.
2. Sign up as User B in a private window.
3. As User B, try to load User A's records by ID (change the ID in the URL or the request).
4. Try to update or delete one of User A's records.

Every one of those should fail. If any succeed, your policies are leaking. This "change the ID" bug has a name, IDOR, and it's one of the most common real-world leaks.

===

^ FIREBASE
## Firestore: get out of test mode

When you create a Firestore database, Firebase asks for **Locked mode** (deny all) or **Test mode** (allow all, for a limited time). Many vibe-coded apps ship on test mode, or on a rule like this:

```js
// DANGER: anyone can read and overwrite everything
match /{document=**} {
  allow read, write: if true;
}
```

Replace it with rules scoped to the owner:

```js
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /users/{userId}/{document=**} {
      allow read, write: if request.auth != null
                         && request.auth.uid == userId;
    }
  }
}
```

:::warn
`if request.auth != null` alone is the "any logged-in user" mistake. Always compare against the owner.
:::

===

^ FIREBASE
## Storage rules and testing

Same idea for Cloud Storage. Keep each user's files under their own path:

```js
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /user/{userId}/{fileName} {
      allow read: if request.auth != null && request.auth.uid == userId;
      allow write: if request.auth != null && request.auth.uid == userId
                   && request.resource.size < 5 * 1024 * 1024;
    }
  }
}
```

Before you deploy, open **Rules → Rules Playground** in the Firebase console and simulate a read as a different user. It should be denied.

:::tip
Edit rules in one place only (console **or** your `firestore.rules` file). Mixing both is how a safe rule gets overwritten by an old one on the next deploy.
:::

===

^ STEP 5 · PRIVILEGED ACTIONS
## Some things the browser should never decide

Users should never be able to set their own `role`, `is_admin`, `credits`, `plan` or `paid` fields, even on their own row.

- Keep those fields in a **separate table** with no insert/update policy for users, or allow updates only on safe columns:

```sql
-- take away update on the whole table, then give back only safe columns
revoke update on public.profiles from authenticated;
grant update (display_name, avatar_url) on public.profiles to authenticated;
```

(Revoking just one column does nothing while the table-wide grant still exists. That's why it's revoke-all, then grant back.)

- Change them only from **server code** (Edge Function, Cloud Function, webhook handler) that uses the secret key **after** checking who is asking and why.
- Payments especially: grant access from the payment provider's webhook, never from a "success" page the user can visit by typing the URL.

===

^ COPY-PASTE PROMPTS
## Make your AI do the boring part

:::prompt Audit my Supabase access rules
Review my Supabase schema and migrations. For every table, view, function and storage bucket in exposed schemas, tell me: is RLS enabled, what policies exist, and who can select/insert/update/delete. Flag: tables without RLS, policies using (true) on private data, "any authenticated user" policies, update policies without with check, policies that read user_metadata, views without security_invoker, and security definer functions callable by anon. Output a table, then the SQL to fix each issue.
:::

:::prompt Write owner-only policies
For each table that stores per-user data, write RLS policies so users can only select, insert, update and delete their own rows, using (select auth.uid()) = user_id with separate policies per action, with check on insert and update, and an index on user_id. Make sure no user can change role, credits, plan or similar privileged columns.
:::

:::prompt Write a two-account test
Write a script that signs in as two different test users with my Supabase publishable key and checks that user B cannot read, update or delete user A's rows in every table, and that a logged-out request returns no private rows. Print PASS or FAIL per table.
:::

===

^ CHECKLIST
## The lockdown checklist

- [ ] RLS enabled on every table in `public` (and any other exposed schema)
- [ ] Security Advisor shows no RLS or exposed-view warnings
- [ ] Every private table has owner-only policies per action
- [ ] Update policies have both `using` and `with check`
- [ ] No authorization decisions based on `user_metadata`
- [ ] Views use `security_invoker = on`, or aren't exposed
- [ ] Private Storage buckets with per-user folder policies
- [ ] Logged-out curl with the public key returns no private rows
- [ ] Two-account test passes on every table
- [ ] Firebase: no `if true` rules, owner checks on Firestore and Storage
- [ ] Privileged fields can only change from server code
