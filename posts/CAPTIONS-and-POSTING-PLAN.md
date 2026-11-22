# Launch posts: captions, schedule, and DM automation

Three carousels, 5 slides each (4:5, 1080×1350), in `posts/carousels/`. Post them **from the Instagram app on your phone**, never from a browser bot.

## Account setup (do this before post #1)

1. Create the account in the Instagram app on your phone: **@hotfix.club** (backups: @nullpatch, @leakless.dev, @shipshield.dev). Use a fresh email, don't reuse one tied to the banned Pip accounts, and keep it to **one** account per phone.
2. Switch to a **Professional account → Creator**, category *Science & Technology* or *Education*.
3. Profile photo: `posts/out/profile-pic.png`
4. Name field (searchable): `Hotfix Club | App Security & AI Builds`
5. Bio:
   ```
   Security + launch fixes for apps you built with AI 🩹
   Free guides. Comment the keyword, get the link.
   👇 every guide in one place
   ```
6. Link: `https://spatialdust.github.io/hotfix-club/` (swap to your own domain later)
7. **Warm up for 5–7 days before posting:** use the account like a person. Follow 20–40 accounts in the lane (vibe-coding, Supabase, Cursor, Lovable, indie hackers), watch Reels, leave a few real comments a day. No posting, no links in DMs, no automation yet.

## Schedule (week 1 after warm-up)

| Day | Post | Time (PT) |
|---|---|---|
| Tue | 03-ship (broadest hook) | 9:30 am |
| Thu | 01-keys | 9:30 am |
| Sun | 02-lock | 11:00 am |

Then 3–4 posts a week. Reply to every comment in the first hour.

---

## 03-ship (post first)

```
Your app works on your laptop. That's not the same as ready for strangers. 🚀

20 checks I'd run before real users touch anything you built with AI: secrets, database rules, login, payments, rate limits, backups, error tracking, and the legal basics.

Each one has a 1-line "how to check" so you can do the whole thing in an afternoon. Score yourself at the end.

💬 Comment SHIP and I'll DM you the free 13-page checklist + copy-paste prompts for your AI.

#vibecoding #buildinpublic #indiehacker #appsecurity #supabase
```

## 01-keys

```
AI tools want your code to work, fast. The fastest way? Paste the API key right next to the call. 🔑

That's how keys end up in git history, in your public JavaScript, and in screenshots. Deleting the line doesn't fix it; the key still lives in old commits.

The fix, in order: find it → rotate it → scrub history → move it server-side → lock the door.

💬 Comment KEYS and I'll DM you the free Leaked Key Rescue Kit (13 pages, commands + prompts).

#vibecoding #cybersecurity #webdev #nextjs #indiehacker
```

## 02-lock

```
Supabase and Firebase let your frontend talk to your database directly. Great for speed. 🔓

It also means anyone with your app's public key can send requests too. The only thing standing between them and your users' data: your rules (Row Level Security / Security Rules).

Swipe for the 60-second check. If that curl returns real rows, you've got work to do.

💬 Comment LOCK and I'll DM you the free database lockdown guide (14 pages, SQL included).

#supabase #firebase #vibecoding #appsecurity #buildinpublic
```

**Alt text** (Advanced settings → Accessibility): describe slide 1's headline, e.g. "Poster: Anyone with your app's public key can read this table. Comment LOCK for the free guide."

---

## Comment → DM automation (ManyChat)

Only turn this on **after** the warm-up week and the first post, and only through ManyChat (an official Meta partner). Never use browser bots or unofficial DM tools.

1. Sign up at manychat.com with Instagram, connect **@hotfix.club**.
2. For each row in `keywords.json`: **Automation → New → Instagram → "User comments on your post or reel"**
   - Trigger: *specific post* (pick the post) · *comment contains* the keyword (also add lowercase).
   - Action 1: **public reply** to the comment (rotate a few so it isn't identical every time), e.g. "Sent! Check your DMs 📩" / "In your inbox 🩹" / "Done, check requests if you don't see it".
   - Action 2: **send DM** with the `dm_message` text from `keywords.json` (it has the right link).
3. Test from a second account before you rely on it.

Free plan limits change, so check ManyChat's current pricing page. If the free tier caps you, the paid plan is worth it once a post takes off.
