/* Hotfix Club guide site. No framework, no build step, no trackers. */
(() => {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const main = $("#main");
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage blocked */ } },
  };

  let CFG = {}, GUIDES = [];
  const metaCache = {};

  // ---------- helpers ----------
  function toast(msg) {
    const t = $("#toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove("show"), 1800);
  }
  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); return true; }
    catch (e) {
      const ta = document.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      let ok = false; try { ok = document.execCommand("copy"); } catch (_) { /* ignore */ }
      ta.remove(); return ok;
    }
  }
  function titleHTML(title, accent) {
    const t = esc(title);
    if (accent && title.includes(accent)) return t.replace(esc(accent), `<span class="hl">${esc(accent)}</span>`);
    return t;
  }
  const norm = (s) => String(s || "").trim().toUpperCase().replace(/[^A-Z0-9]/g, "");
  function guideURL(slug) { return `${location.origin}${location.pathname.replace(/index\.html$/, "")}g/${slug}/`; }
  async function getMeta(slug) {
    if (!metaCache[slug]) {
      const r = await fetch(`guides/${slug}/meta.json`, { cache: "no-cache" });
      if (!r.ok) throw new Error("not found");
      metaCache[slug] = await r.json();
    }
    return metaCache[slug];
  }
  function setTitle(t) { document.title = t ? `${t} · ${CFG.name || "Hotfix Club"}` : `${CFG.name || "Hotfix Club"} · Free guides for people who ship with AI`; }

  // ---------- views ----------
  function cardHTML(g) {
    return `<a class="card" href="#/g/${esc(g.slug)}">
      <img src="${esc(g.cover)}" alt="${esc(g.title)} cover" loading="lazy" width="540" height="675">
      <div class="cb"><span class="pill">${esc(g.keyword)}</span>
        <h3>${esc(g.title)}</h3>
        <div class="m">${esc(g.pages)} pages · ~${esc(g.minutes)} min · ${esc(g.tag)}</div></div></a>`;
  }

  function findGuides(q) {
    const k = norm(q);
    if (!k) return { exact: null, list: GUIDES };
    const exact = GUIDES.find((g) => norm(g.keyword) === k) || null;
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    const list = GUIDES.filter((g) => {
      const hay = `${g.keyword} ${g.title} ${g.subtitle} ${g.tag}`.toLowerCase();
      return norm(g.keyword).startsWith(k) || words.every((w) => hay.includes(w));
    });
    return { exact, list };
  }

  function renderHome(initial = "") {
    setTitle("");
    main.innerHTML = `
      <section class="hero wrap">
        <span class="kicker">FREE GUIDES · NO SIGN-UP</span>
        <h1>Type the word<br>you <span class="hl">commented</span>.</h1>
        <p class="lead">Every guide from ${esc(CFG.handle || "our posts")} lives here. Enter the keyword from the post and your guide opens.</p>
        <form class="search" id="kform" role="search">
          <label for="kw" class="sr">Keyword</label>
          <input id="kw" name="kw" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="e.g. SHIP" value="${esc(initial)}">
          <button class="btn" type="submit">Get my guide →</button>
        </form>
        <div class="hint" id="hint"></div>
      </section>
      <section class="wrap">
        <div class="section-h"><h2 id="list-h">All guides</h2><span class="muted" id="count"></span></div>
        <div class="grid" id="grid"></div>
        <div class="funnel-row">${kitTeaserHTML()}${signupHTML("home")}</div>
      </section>`;
    const input = $("#kw"), grid = $("#grid"), hint = $("#hint");
    const draw = () => {
      const q = input.value;
      const { exact, list } = findGuides(q);
      grid.innerHTML = list.length ? list.map(cardHTML).join("") :
        `<div class="empty">No guide matches <b>${esc(q)}</b> yet. Check the spelling from the post, or browse everything below.</div>`;
      $("#count").textContent = `${list.length} of ${GUIDES.length}`;
      $("#list-h").textContent = q.trim() ? "Matches" : "All guides";
      hint.innerHTML = exact ? `Found it: <b>${esc(exact.title)}</b>. Press Enter.` : (q.trim() ? "Keep typing, or pick a guide below." : "");
      if (!list.length && q.trim()) grid.innerHTML += GUIDES.map(cardHTML).join("");
    };
    input.addEventListener("input", draw);
    $("#kform").addEventListener("submit", (e) => {
      e.preventDefault();
      const { exact, list } = findGuides(input.value);
      const hit = exact || (list.length === 1 ? list[0] : null);
      if (hit) location.hash = `#/g/${hit.slug}`;
      else { hint.textContent = "No exact match. Pick one below."; }
    });
    draw();
    if (!("ontouchstart" in window)) input.focus();
  }

  async function renderGuide(slug) {
    main.innerHTML = `<div class="wrap"><p class="muted" style="padding:40px 0">Loading guide…</p></div>`;
    let m;
    try { m = await getMeta(slug); }
    catch (e) { return renderMissing(slug); }
    setTitle(m.title);
    const url = guideURL(m.slug);
    const tools = (m.tools || []).map((t) =>
      `<li><a href="${esc(t.url)}" target="_blank" rel="noopener${t.affiliate ? " sponsored" : ""}">${esc(t.name)}</a><br><span class="muted">${esc(t.note || "")}</span></li>`).join("");
    const sources = (m.sources || []).map((s) => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a></li>`).join("");
    const prompts = (m.prompts || []).map((p, i) =>
      `<div class="prompt"><div class="pt"><span>${esc(p.title)}</span><button class="copy" data-p="${i}">Copy</button></div><pre>${esc(p.text)}</pre></div>`).join("");
    const pages = m.images.map((f, i) =>
      `<figure data-i="${i}"><img src="guides/${esc(m.slug)}/${esc(f)}" alt="${esc((m.text && m.text[i]) || `Page ${i + 1}`).slice(0, 300)}" loading="${i < 2 ? "eager" : "lazy"}" width="1080" height="1350"><figcaption>${i + 1}/${m.pages}</figcaption></figure>`).join("");
    const nl = signupHTML(m.keyword);
    const others = GUIDES.filter((g) => g.slug !== m.slug).slice(0, 3);

    main.innerHTML = `
      <div class="wrap">
        <a class="back" href="#/">← All guides</a>
        <div class="g-head">
          <div>
            <span class="pill">KEYWORD: ${esc(m.keyword)}</span> <span class="pill dim">${esc(m.tag)}</span>
            <h1>${titleHTML(m.title, m.accent)}</h1>
            <p>${esc(m.subtitle)}</p>
            <div class="g-meta"><span class="pill dim">${esc(m.pages)} pages</span><span class="pill dim">~${esc(m.minutes)} min</span>
              <span class="pill dim">${esc(m.level)}</span><span class="pill dim">Updated ${esc(m.updated)}</span></div>
          </div>
          <div class="actions">
            <a class="btn" href="guides/${esc(m.slug)}/${esc(m.pdf)}" download>Download PDF</a>
            <button class="btn ghost" id="share">Share</button>
          </div>
        </div>
        <div class="layout">
          <div>
            <div class="pages" id="pages">${pages}</div>
            <details class="text-version"><summary>Text version</summary>${(m.text || []).map((t) => `<p>${esc(t)}</p>`).join("")}</details>
          </div>
          <aside class="side">
            ${prompts ? `<div class="box"><h3>Copy-paste prompts</h3>${prompts}</div>` : ""}
            ${tools ? `<div class="box"><h3>Tools mentioned</h3><ul>${tools}</ul>${CFG.disclosure ? `<p class="small">${esc(CFG.disclosure)}</p>` : ""}</div>` : ""}
            ${nl}
            ${kitTeaserHTML()}
            ${sources ? `<div class="box"><h3>Sources</h3><ul>${sources}</ul></div>` : ""}
            ${others.length ? `<div class="box"><h3>More guides</h3><ul>${others.map((g) => `<li><a href="#/g/${esc(g.slug)}">${esc(g.title)}</a> <span class="pill dim">${esc(g.keyword)}</span></li>`).join("")}</ul></div>` : ""}
          </aside>
        </div>
      </div>`;
    window.scrollTo(0, 0);

    main.querySelectorAll(".copy").forEach((b) => b.addEventListener("click", async () => {
      const ok = await copyText(m.prompts[+b.dataset.p].text);
      toast(ok ? "Prompt copied" : "Couldn't copy, select the text instead");
      if (ok) { b.textContent = "Copied"; setTimeout(() => (b.textContent = "Copy"), 1500); }
    }));
    $("#share").addEventListener("click", async () => {
      if (navigator.share) { try { await navigator.share({ title: m.title, text: m.subtitle, url }); return; } catch (e) { if (e.name === "AbortError") return; } }
      toast((await copyText(url)) ? "Link copied" : url);
    });
    $("#pages").addEventListener("click", (e) => {
      const f = e.target.closest("figure"); if (f) openLightbox(m, +f.dataset.i);
    });
  }


  // ---------- funnel helpers ----------
  function signupHTML(tag, cls = "") {
    if (!(CFG.newsletter && CFG.newsletter.username)) return "";
    return `<div class="box signup ${cls}"><h3>Get the next fix by email</h3>
      <form action="https://buttondown.com/api/emails/embed-subscribe/${esc(CFG.newsletter.username)}" method="post" target="_blank">
        <label for="em-${esc(tag)}" class="sr">Email</label>
        <input id="em-${esc(tag)}" type="email" name="email" required placeholder="you@example.com">
        <input type="hidden" name="tag" value="${esc(tag)}">
        <button class="btn" type="submit">Subscribe</button>
      </form><p class="small">${esc(CFG.newsletter.pitch || "")}</p></div>`;
  }
  function kitTeaserHTML() {
    if (!(CFG.kit && CFG.kit.enabled)) return "";
    return `<div class="box"><span class="kicker">THE KIT</span><h3 style="margin-top:12px">${esc(CFG.kit.name)}</h3>
      <p class="muted">${esc(CFG.kit.pitch)}</p><a class="btn" href="#/kit">See what's inside →</a></div>`;
  }

  function renderKit() {
    const k = CFG.kit || {};
    setTitle(k.name || "Kit");
    const cta = k.checkout_url
      ? `<a class="btn" href="${esc(k.checkout_url)}" target="_blank" rel="noopener">Get the Kit · ${esc(k.price)}</a>`
      : `<span class="soon">OPENS SOON</span><p class="small" style="margin-top:10px">Join the email list and you'll get the launch price first.</p>`;
    main.innerHTML = `<div class="wrap">
      <section class="kit-hero">
        <div><span class="kicker">ONE PAYMENT · UPDATES INCLUDED</span>
          <h1>${esc(k.name || "")}</h1>
          <p class="lead">${esc(k.pitch || "")}</p>
          <div class="price">${esc(k.price || "")}<small>no subscription</small></div>
          ${cta}
        </div>
        <div class="kit-card"><span class="kicker">WHAT'S INSIDE</span>
          <ul>${(k.includes || []).map((i) => `<li>${esc(i)}</li>`).join("")}</ul></div>
      </section>
      ${signupHTML("kit", "home-signup")}
      <section class="faq" style="margin-top:28px"><h2>Questions</h2>
        ${(k.faq || []).map(([q, a]) => `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join("")}
      </section>
      <p class="small muted" style="margin-top:24px">${esc(CFG.disclosure || "")}</p>
    </div>`;
  }

  function renderGo(slug) {
    const url = CFG.go && CFG.go[slug];
    if (!url) return renderMissing(slug);
    setTitle("Redirecting");
    main.innerHTML = `<div class="wrap prose"><p class="muted" style="padding:40px 0">Sending you to <a href="${esc(url)}" rel="noopener sponsored">${esc(url)}</a>…</p></div>`;
    setTimeout(() => location.replace(url), 300);
  }

  function renderMissing(what) {
    setTitle("Not found");
    main.innerHTML = `<div class="wrap prose"><h1>No guide called “${esc(what)}” yet.</h1>
      <p class="muted">Double-check the keyword from the post. Here's everything we have:</p></div>
      <div class="wrap"><div class="grid">${GUIDES.map(cardHTML).join("")}</div></div>`;
  }

  function renderAbout() {
    setTitle("About");
    main.innerHTML = `<div class="wrap prose">
      <span class="kicker">ABOUT</span>
      <h1>Fixes for people who ship with AI.</h1>
      <p>${esc(CFG.tagline || "")} AI tools make it easy to build an app in a weekend. They don't always make it safe. Each guide here is one problem, explained plainly, with steps and copy-paste prompts you can hand straight to your AI.</p>
      <h2>How it works</h2>
      <p>See a post from ${esc(CFG.handle || "us")}, comment the keyword, and we'll DM you the link. Or just type the keyword on the home page.</p>
      <h2>Ground rules</h2>
      <ul><li>Free for personal use. Share the page link, not the files.</li>
        <li>Every guide lists its sources. If something is wrong or out of date, tell us and we'll fix it.</li>
        <li>No account needed. If you join the email list, it's one email when there's a new fix, and unsubscribing takes one click.</li>
        <li>Not legal or professional advice. When money, health or kids' data are involved, get a professional review.</li></ul>
      ${CFG.contact_email ? `<h2>Contact</h2><p><a href="mailto:${esc(CFG.contact_email)}">${esc(CFG.contact_email)}</a></p>` : ""}
    </div>`;
  }

  // ---------- lightbox ----------
  const lb = $("#lightbox"); let lbM = null, lbI = 0;
  function openLightbox(m, i) { lbM = m; lbI = i; lb.hidden = false; showLB(); document.body.style.overflow = "hidden"; lb.querySelector(".lb-close").focus(); }
  function closeLB() { lb.hidden = true; document.body.style.overflow = ""; }
  function showLB() {
    lbI = Math.max(0, Math.min(lbM.images.length - 1, lbI));
    const img = lb.querySelector("img"); img.src = `guides/${lbM.slug}/${lbM.images[lbI]}`; img.alt = `Page ${lbI + 1}`;
    lb.querySelector(".lb-count").textContent = `${lbI + 1} / ${lbM.images.length}`;
  }
  lb.querySelector(".lb-close").addEventListener("click", closeLB);
  lb.querySelector(".lb-prev").addEventListener("click", () => { lbI--; showLB(); });
  lb.querySelector(".lb-next").addEventListener("click", () => { lbI++; showLB(); });
  lb.addEventListener("click", (e) => { if (e.target === lb) closeLB(); });
  document.addEventListener("keydown", (e) => {
    if (lb.hidden) return;
    if (e.key === "Escape") closeLB(); else if (e.key === "ArrowLeft") { lbI--; showLB(); } else if (e.key === "ArrowRight") { lbI++; showLB(); }
  });
  let tx = null;
  lb.addEventListener("touchstart", (e) => { tx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener("touchend", (e) => { if (tx === null) return; const dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 40) { lbI += dx < 0 ? 1 : -1; showLB(); } tx = null; });

  // ---------- theme ----------
  $("#theme").addEventListener("click", () => {
    const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = t; store.set("hc-theme", t);
  });

  // ---------- router ----------
  function route() {
    const h = location.hash.replace(/^#\/?/, "");
    const [view, arg] = h.split("/");
    if (view === "g" && arg) return renderGuide(decodeURIComponent(arg));
    if (view === "k" && arg) {
      const g = GUIDES.find((x) => norm(x.keyword) === norm(decodeURIComponent(arg)));
      return g ? (location.replace(`#/g/${g.slug}`)) : renderHome(decodeURIComponent(arg));
    }
    if (view === "about") return renderAbout();
    if (view === "kit") return renderKit();
    if (view === "go" && arg) return renderGo(decodeURIComponent(arg));
    const q = new URLSearchParams(location.search).get("k") || "";
    if (q) {
      const g = GUIDES.find((x) => norm(x.keyword) === norm(q));
      if (g) return location.replace(`#/g/${g.slug}`);
    }
    return renderHome(q);
  }

  async function boot() {
    try {
      const [c, g] = await Promise.all([fetch("config.json").then((r) => r.json()), fetch("guides/index.json", { cache: "no-cache" }).then((r) => r.json())]);
      CFG = c; GUIDES = g;
    } catch (e) {
      main.innerHTML = `<div class="wrap prose"><h1>Couldn't load the guides.</h1><p class="muted">Refresh the page. If you opened this file directly from your computer, run a local server instead (see README).</p></div>`;
      return;
    }
    if (CFG.tagline) $("#tagline").textContent = CFG.tagline;
    if (CFG.contact_email) $("#contact").innerHTML = `Contact: <a href="mailto:${esc(CFG.contact_email)}">${esc(CFG.contact_email)}</a>`;
    window.addEventListener("hashchange", route);
    route();
  }
  boot();
})();
