/* ==========================================================================
   গৃহস্থী ওএস P1 — Interactive Application Engine
   ========================================================================== */
(function () {
  const D = window.P1_DATA;
  const state = {
    lang: "bn", // Bengali default per 19_DOC_01_PAGE_INVENTORY.md
    theme: "light",
    zone: "all",
    roomType: "all",
    gender: "all",
    maxBudget: 999999,
    zeroDepOnly: false,
    portalTab: "key",
    rentPaid: false,
    calcUnit: "",
    calcAc: false,
    calcBath: false,
    activeRuralZone: "agri"
  };

  // Bangla digits, declared before anything that formats a number.
  const BN_DIGITS = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯"];
  const bnNumRaw = (v) => String(v).replace(/[0-9]/g, (d) => BN_DIGITS[+d]);

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));

  const fmtRaw = (n) => "৳" + Number(n).toLocaleString("en-IN");
  // In Bengali mode every figure on the page uses Bangla numerals, money included,
  // so a price never sits beside a Bengali count in two different scripts.
  const fmt = (n) => (state.lang === "bn" ? bnNumRaw(fmtRaw(n)) : fmtRaw(n));
  const bnNum = (v) => bnNumRaw(v);

  function applyLang(lang) {
    state.lang = lang;
    document.documentElement.lang = lang;
    try { localStorage.setItem("p1_lang", lang); } catch (_) { /* storage blocked */ }
    const dict = D.i18n[lang];
    $$("[data-i18n]").forEach((el) => {
      const k = el.dataset.i18n;
      if (dict[k]) el.textContent = dict[k];
    });
    // placeholders need their own attribute pass
    $$("[data-i18n-ph]").forEach((el) => {
      const k = el.dataset.i18nPh;
      if (dict[k]) el.setAttribute("placeholder", dict[k]);
    });
    // <optgroup> labels are attributes, not text nodes
    $$("[data-i18n-label]").forEach((el) => {
      const k = el.dataset.i18nLabel;
      if (dict[k]) el.setAttribute("label", dict[k]);
    });
    $("#langBtn").textContent = lang === "bn" ? "EN" : "বাংলা";
    renderHouses();
    renderChatChips();
    renderRuralZone();
    // these are generated, so data-i18n alone cannot translate them
    renderLandSchedule();
    renderCircularLoops();
    renderPortal();
    renderMates();
    renderCalc();
    // generated like the lists above: nav palette names are rebuilt per language
    if (window.P1_RENDER_PALETTE_PANEL) window.P1_RENDER_PALETTE_PANEL();
  }

  /* ------------------------------------------------------------------
     GIS-style coverage map for the explore panel.
     Positions are approximate normalised geography on a square canvas:
       x = west → east,  y = north → south
     Geographic anchors: Jamalpur north-west, Mymensingh north, Gazipur/
     Tongi centre, Dhaka south. New pins are placed from their real
     relative location instead of arbitrary scatter, so they never collide.
     ------------------------------------------------------------------ */

  // [label, x%, y%, group]  — group decides whether it lights up
  const MAP_AREAS = [
    ["Jamalpur",     16, 12, "mymensingh"],
    ["Joinati",      34,  7, "mymensingh"],
    ["Shakuai",      22, 25, "mymensingh"],
    ["Haluaghat",    11, 36, "mymensingh"],
    ["Mymensingh",   56, 15, "mymensingh"],
    ["Bhaluka",      47, 30, "gazipur"],
    ["Mawna",        39, 42, "gazipur"],
    ["Gazipur",      65, 52, "gazipur"],
    ["Tongi",        51, 63, "gazipur"],
    ["Uttara",       50, 77, "uttara"],
    ["Badda",        65, 82, "dhaka"],
    ["Rampura",      52, 92, "dhaka"],
    ["Ullon",        70, 90, "dhaka"]
  ];

  const z = (globalThis.P1_DATA || D).zones;
  const binOf = (zoneEn) => (z ? z[zoneEn] : null) || null;
  const colorOf = (group) => ({
    gazipur: "#15803D", uttara: "#0369A1", dhaka: "#6D28D9", mymensingh: "#6B7280"
  }[group] || "#6B7280");

  function renderCoverageMap() {
    const canvas = $("#mapCanvas");
    if (!canvas) return;
    // group → how many live listings sit in it
    const live = D.houses.reduce((acc, h) => { const b = binOf(h.zone_en); if (b) acc[b] = (acc[b] || 0) + 1; return acc; }, {});

    canvas.innerHTML =
      `<span class="map-north" aria-hidden="true">N</span>` +
      MAP_AREAS.map(([name, x, y, group], i) => {
        const count = live[group] || 0;
        const isLive = count > 0;
        const delay = (i * 55) + "ms";
        return `<span class="map-area ${isLive ? "is-live" : "is-idle"}" data-group="${group}"
          style="left:${x}%;top:${y}%;color:${colorOf(group)};animation-delay:${delay}"
          title="${name}${isLive ? ` — ${count} live listing${count > 1 ? "s" : ""}` : " — coverage planned"}">${name}</span>`;
      }).join("") +
      `<ul class="map-legend">
         <li><i class="lg-live"></i><span>${D.i18n[state.lang].mapLive}</span></li>
         <li><i class="lg-idle"></i><span>${D.i18n[state.lang].mapPlanned}</span></li>
       </ul>`;
  }

  function renderHouses() {
    const bn = state.lang === "bn";
    const pillRoom = (v) => bn ? ({ single: "সিঙ্গেল রুম", double: "ডাবল রুম", shared_bed: "শেয়ার্ড বেড" }[v] || v) : v;
    const pillBed = (v) => bn ? ({ single: "সিঙ্গেল বেড", double: "ডাবল বেড", bunk: "বাঙ্ক বেড" }[v] || v) : `${v} bed`;
    const pillBath = (v) => bn ? ({ attached: "সংযুক্ত বাথ", shared: "শেয়ার্ড বাথ" }[v] || v) : `${v} bath`;
    const pillGender = (v) => bn ? ({ any: "যেকোনো", female: "মহিলা", male: "পুরুষ" }[v] || v) : v;

    const list = D.houses.filter((h) => {
      if (state.zone !== "all" && h.zone_en !== state.zone) return false;
      if (state.roomType !== "all" && h.room_type !== state.roomType) return false;
      if (state.gender !== "all" && h.preferred_gender !== state.gender && h.preferred_gender !== "any") return false;
      if (h.rent_monthly > state.maxBudget) return false;
      if (state.zeroDepOnly && h.deposit > 0) return false;
      return true;
    });

    $("#cardsGrid").innerHTML = list.length
      ? list
          .map((h) => {
            const title = state.lang === "bn" ? h.title_bn : h.title_en;
            const zone = state.lang === "bn" ? h.zone_bn : h.zone_en;
            const pwr = state.lang === "bn" ? h.condition_power_bn : h.condition_power_en;
            const wat = state.lang === "bn" ? h.condition_water_bn : h.condition_water_en;
            const net = state.lang === "bn" ? h.condition_internet_bn : h.condition_internet_en;
            const depText = h.deposit === 0 ? (state.lang === "bn" ? "জামানতহীন" : "৳0 Deposit") : `${fmt(h.deposit)} ${state.lang === "bn" ? "অছি" : "Escrow"}`;

            return `
            <article class="house-card">
              <div class="house-media">
                <img src="${h.image}" alt="${title}" loading="lazy" />
                <div class="house-badges">
                  <span class="badge badge-green">${bn ? "পরিবেশ" : "Eco"} ${bn ? bnNum(h.ecoScore) : h.ecoScore}${bn ? "/১০০" : "/100"}</span>
                  <span class="badge badge-amber">${depText}</span>
                </div>
              </div>
              <div class="house-body">
                <div style="font-size:11px;font-weight:800;color:var(--green);text-transform:uppercase;">${zone} • ${bn ? bnNum(h.bedsLeft) : h.bedsLeft} ${D.i18n[state.lang].bedsOpen || "beds open"}</div>
                <h3 style="margin:4px 0;font-family:var(--font-display);font-size:17px;">${title}</h3>
                <div class="spec-pills">
                  <span class="spec-pill">${pillRoom(h.room_type)}</span>
                  <span class="spec-pill">${pillBed(h.bed_type)}</span>
                  <span class="spec-pill">${pillBath(h.bath)}</span>
                  <span class="spec-pill">${h.aircond ? (bn ? "এসি" : "AC") : (bn ? "নন-এসি" : "Non-AC")}</span>
                  <span class="spec-pill">${pillGender(h.preferred_gender)}</span>
                </div>
                <div class="cond-box">
                  ⚡ ${pwr} · 💧 ${wat} · 🌐 ${net}
                </div>
                <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding-top:10px;border-top:1px solid var(--border);">
                  <div style="min-width:0;">
                    <strong style="font-size:18px;white-space:nowrap;display:block;">${fmt(h.rent_monthly)}</strong>
                    <span style="font-size:11px;color:var(--muted);white-space:nowrap;display:block;">+ ${fmt(h.service_fee)} ${bn ? "সেবা" : "fee"}</span>
                  </div>
                  <button type="button" class="btn btn-plum btn-sm" data-open="${h.id}">
                    ${state.lang === "bn" ? "বিস্তারিত দেখুন ও বুক করুন" : "Inspect & Book"}
                  </button>
                </div>
              </div>
            </article>`;
          })
          .join("")
      : `<div style="grid-column:1/-1;padding:32px;text-align:center;background:var(--surface);border-radius:16px;border:1px solid var(--border);">${bn ? "এই শর্তে কোনো ইউনিট পাওয়া যায়নি।" : "No matching units found."}</div>`;

    renderCoverageMap();
  }
  /* A3 Itemized Checkout Drawer + P3 Honest Conditions */
  function openCheckoutDrawer(id) {
    const h = D.houses.find((x) => x.id === id);
    if (!h) return;
    let leaseMonths = 6;
    let payMode = "now";

    function draw() {
      const title = state.lang === "bn" ? h.title_bn : h.title_en;
      const dueNow = payMode === "now" ? h.rent_monthly + h.deposit + h.service_fee : 1000;
      const deferred = payMode === "now" ? 0 : h.rent_monthly + h.deposit + h.service_fee - 1000;

      $("#drawerBody").innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <span class="eyebrow">${h.zone_en} • ${h.room_type}</span>
          <button type="button" class="btn btn-outline btn-sm" id="closeDrawer">✕</button>
        </div>
        <img src="${h.image}" alt="${title}" style="width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:14px;margin-bottom:12px;" />
        <h2 style="font-family:var(--font-display);margin:0 0 8px;">${title}</h2>

        <div class="cond-box" style="font-size:12px;line-height:1.5;">
          <strong>Honest Condition Disclosures (Mandatory):</strong><br/>
          ⚡ ${state.lang === "bn" ? h.condition_power_bn : h.condition_power_en}<br/>
          💧 ${state.lang === "bn" ? h.condition_water_bn : h.condition_water_en}<br/>
          🌐 ${state.lang === "bn" ? h.condition_internet_bn : h.condition_internet_en}<br/>
          🔊 ${state.lang === "bn" ? h.condition_noise_bn : h.condition_noise_en}<br/>
          🛠️ ${state.lang === "bn" ? h.remediation_bn : h.remediation_en}
        </div>

        <div style="background:var(--bg);border:1px solid var(--border);border-radius:14px;padding:14px;margin-bottom:14px;font-size:13px;">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px;">
            <div>
              <label style="font-size:11px;font-weight:700;display:block;margin-bottom:3px;">${state.lang === "bn" ? "চুক্তির মেয়াদ" : "Lease Term"}</label>
              <select id="dTerm" style="width:100%;padding:8px;border-radius:8px;border:1px solid var(--border);background:var(--surface);color:var(--ink);">
                <option value="1" ${leaseMonths === 1 ? "selected" : ""}>${state.lang === "bn" ? "১ মাস" : "1 Month"}</option>
                <option value="3" ${leaseMonths === 3 ? "selected" : ""}>${state.lang === "bn" ? "৩ মাস" : "3 Months"}</option>
                <option value="6" ${leaseMonths === 6 ? "selected" : ""}>${state.lang === "bn" ? "৬ মাস" : "6 Months"}</option>
                <option value="12" ${leaseMonths === 12 ? "selected" : ""}>${state.lang === "bn" ? "১২ মাস" : "12 Months"}</option>
              </select>
            </div>
            <div>
              <label style="font-size:11px;font-weight:700;display:block;margin-bottom:3px;">${state.lang === "bn" ? "পরিশোধের সময়" : "Payment Timing"}</label>
              <select id="dPayMode" style="width:100%;padding:8px;border-radius:8px;border:1px solid var(--border);background:var(--surface);color:var(--ink);">
                <option value="now" ${payMode === "now" ? "selected" : ""}>${state.lang === "bn" ? "এখনই পরিশোধ (সম্পূর্ণ)" : "Pay Now (Full)"}</option>
                <option value="later" ${payMode === "later" ? "selected" : ""}>পরে পরিশোধ (৳১,০০০ অগ্রিম)</option>
              </select>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;"><span>${state.lang === "bn" ? "মাসিক ভাড়া" : "Monthly Rent"}</span><strong>${fmt(h.rent_monthly)}</strong></div>
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;"><span>${state.lang === "bn" ? "জামানত (অছি)" : "Security Deposit (Escrow)"}</span><strong>${fmt(h.deposit)}</strong></div>
          <div style="display:flex;justify-content:space-between;margin-bottom:8px;"><span>${state.lang === "bn" ? "সেবা ফি (DPDC/ওয়াসা/ফাইবার)" : "Service Fee (Exact DPDC/WASA/Fiber)"}</span><strong>${fmt(h.service_fee)}</strong></div>
          <div style="display:flex;justify-content:space-between;padding-top:8px;border-top:1px solid var(--border);font-size:16px;">
            <strong>${state.lang === "bn" ? "এখন দিতে হবে" : "Due Now"}</strong><strong style="color:var(--green);">${fmt(dueNow)}</strong>
          </div>
          ${deferred > 0 ? `<div style="display:flex;justify-content:space-between;color:var(--muted);font-size:12px;margin-top:4px;"><span>${state.lang === "bn" ? "ওঠার আগে বাকি" : "Due Before Move-In"}</span><span>${fmt(deferred)}</span></div>` : ""}
        </div>

        <form id="dBookForm" style="display:grid;gap:9px;">
          <input type="text" required placeholder="আপনার পূর্ণ নাম" style="padding:10px 12px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--ink);" />
          <input type="tel" required placeholder="+880 1XXX-XXXXXX" style="padding:10px 12px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--ink);" />
          <select style="padding:10px 12px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--ink);">
            <option>বিকাশ (SSLCommerz)</option>
            <option>নগদ (SSLCommerz)</option>
            <option>ভিসা / মাস্টারকার্ড</option>
          </select>
          <label style="display:flex;gap:8px;align-items:center;font-size:12px;cursor:pointer;">
            <input type="checkbox" required />
            <span>${state.lang === "bn" ? "আমি বাংলাদেশের statutory ভাড়াচুক্তির শর্তাবলি পড়েছি ও মেনে নিচ্ছি (ই-স্বাক্ষর সম্মতি)।" : "I have read &amp; agree to the statutory BD lease terms (e-Sign Consent)."}</span>
          </label>
          <button type="submit" class="btn btn-green" style="width:100%;">${state.lang === "bn" ? "নিশ্চিত করুন ও SHA-256 রসিদ দিন" : "Confirm &amp; Issue SHA-256 Receipt"}</button>
        </form>`;

      $("#closeDrawer").onclick = () => $("#drawer").classList.remove("open");
      $("#dTerm").onchange = (e) => { leaseMonths = Number(e.target.value); draw(); };
      $("#dPayMode").onchange = (e) => { payMode = e.target.value; draw(); };
      $("#dBookForm").onsubmit = (e) => {
        e.preventDefault();
        const ref = "STF-RCP-2026-" + Math.floor(10000 + Math.random() * 90000);
        $("#drawerBody").innerHTML = `
          <div style="text-align:center;padding:36px 12px;">
            <div style="font-size:48px;">✅</div>
            <h2 style="font-family:var(--font-display);">${state.lang === "bn" ? "বুকিং সম্পন্ন ও রসিদ দেওয়া হয়েছে" : "Booking &amp; Receipt Issued"}</h2>
            <p style="color:var(--muted);font-size:13px;">${state.lang === "bn" ? "রসিদ নম্বর" : "Receipt ID"}: <strong>${ref}</strong><br/>Hash: sha256:9f4b2c...a17e</p>
            <button type="button" class="btn btn-plum" onclick="document.getElementById('drawer').classList.remove('open')">${state.lang === "bn" ? "সম্পন্ন" : "Done"}</button>
          </div>`;
      };
    }
    draw();
    $("#drawer").classList.add("open");
  }

  /* Roommate Matcher */
  function renderMates() {
    const v = [Number($("#rSleep").value), Number($("#rWork").value), Number($("#rSoc").value)];
    $("#matesOut").innerHTML = D.roommates
      .map((m) => {
        const diff = Math.abs(m.vec[0] - v[0]) + Math.abs(m.vec[1] - v[1]) + Math.abs(m.vec[2] - v[2]);
        const pct = Math.max(55, Math.round(100 - diff / 3.2));
        const nm = state.lang === "bn" ? (m.name_bn || m.name) : m.name;
        const rl = state.lang === "bn" ? (m.role_bn || m.role) : m.role;
        const hs = state.lang === "bn" ? (m.house_bn || m.house) : m.house;
        return `<div class="mate-row"><div><strong>${nm}</strong><div style="font-size:12px;color:var(--muted);">${rl} • ${hs}</div></div><span class="mate-score">${pct}%</span></div>`;
      })
      .join("");
  }

  /* Exact Yield-Repair Panel (21_DOC_03_YIELD_FORMULA.md) */
  function calcYield() {
    const R0 = Number($("#yR0").value) || 0;
    const V0 = Number($("#yV0").value) || 0;
    const C = Math.max(1, Number($("#yC").value) || 1);
    const n = Number($("#yN").value) || 0;
    const r = Number($("#yR").value) || 0;
    const u = Number($("#yU").value) || 0;
    const f = Number($("#yF").value) || 0;
    const m = Number($("#yM").value) || 0;

    const I0 = R0 * (1 - V0 / 100);
    const G = n * r * (u / 100);
    const F = G * (f / 100);
    const M = G * (m / 100);
    const I1 = G - F - M;
    const Y = ((I1 - I0) * 12 / C) * 100;

    $("#outI0").textContent = fmt(Math.round(I0));
    $("#outI1").textContent = fmt(Math.round(I1));
    $("#outY").textContent = Y.toFixed(1) + "%";
  }

  /* ------------------------------------------------------------------
     All-In Rent & Move-In Calculator
     Backs the hero promise: one rent, no hidden costs. Reads the live
     house dataset so the numbers can never drift from the listings.
     ------------------------------------------------------------------ */
  const UTILITY_CAP = 0.10;   // GWD split is capped at 10% of base rent
  const AC_RATE = 0.12;       // AC surcharge on base rent
  const BATH_RATE = 0.08;     // private-bath surcharge on base rent

  function calcFor(house, addAc, addBath) {
    const base = house.rent_monthly;
    const service = house.service_fee || 0;
    const util = Math.round(base * UTILITY_CAP);
    const ac = addAc ? Math.round(base * AC_RATE) : 0;
    const bath = addBath ? Math.round(base * BATH_RATE) : 0;
    const monthly = base + service + util + ac + bath;
    // a traditional Dhaka lease asks for 3 months up front (2 advance + 1 rent)
    const traditional = monthly * 3;
    const moveIn = monthly + (house.deposit || 0);
    return { base, service, util, ac, bath, monthly, traditional, moveIn, saved: traditional - moveIn };
  }

  function renderCalc() {
    const body = $("#calcBody");
    const select = $("#calcUnit");
    if (!body || !select) return;

    const bn = state.lang === "bn";
    const t = D.i18n[state.lang];

    // rebuild the option labels on every pass so language switches take effect,
    // while keeping whatever the visitor had chosen
    if (!state.calcUnit) state.calcUnit = D.houses[0]?.id || "";
    select.innerHTML = D.houses
      .map((h) => `<option value="${h.id}">${bn ? h.title_bn : h.title_en}</option>`)
      .join("");
    select.value = state.calcUnit;

    const house = D.houses.find((h) => h.id === state.calcUnit) || D.houses[0];
    if (!house) return;

    const acBox = $("#calcAc");
    const bathBox = $("#calcBath");
    if (acBox) { acBox.checked = state.calcAc; acBox.disabled = !house.aircond; }
    if (bathBox) { bathBox.checked = state.calcBath; bathBox.disabled = house.bath === "attached"; }

    const addAc = state.calcAc && house.aircond;
    const addBath = state.calcBath && house.bath !== "attached";
    const c = calcFor(house, addAc, addBath);

    const rows = [
      [t.calcBase, c.base],
      [t.calcService, c.service],
      [t.calcUtil, c.util]
    ];
    if (addAc) rows.push([t.calcAcAdd, c.ac]);
    if (addBath) rows.push([t.calcBathAdd, c.bath]);

    body.innerHTML = `
      <div class="calc-hero">
        <div>
          <span class="portal-label">${t.calcMonthly}</span>
          <div class="calc-amount">${fmt(c.monthly)}</div>
        </div>
        <span class="portal-status ok">${t.calcInclusive}</span>
      </div>

      <div class="calc-breakdown">
        ${rows.map(([label, val]) => `
          <div class="portal-row"><span class="portal-label">${label}</span><code>${fmt(val)}</code></div>
        `).join("")}
      </div>

      <div class="calc-movein">
        <div class="portal-row">
          <span class="portal-label">${t.calcMoveInLabel}</span>
          <strong class="portal-amount">${fmt(c.moveIn)}</strong>
        </div>
        <div class="portal-row">
          <span class="portal-label">${t.calcDeposit}</span>
          <code>${house.deposit > 0 ? fmt(house.deposit) : t.calcZeroDep}</code>
        </div>
        <div class="portal-row calc-saved">
          <span class="portal-label">${t.calcSaved}</span>
          <code>${fmt(Math.max(0, c.saved))}</code>
        </div>
      </div>

      <p class="calc-note">${t.calcNote}</p>`;
  }

  /* Resident OS Mini-Portal */
  function renderPortal() {
    const body = $("#portalBody");
    const t = D.i18n[state.lang];

    if (state.portalTab === "key") {
      body.innerHTML = `
        <div class="portal-pane">
          <div class="portal-pane-head">
            <span class="portal-label">${t.portalPin}</span>
            <span class="portal-live"><i></i>${t.portalActive}</span>
          </div>
          <div class="portal-pin" aria-label="Rotating PIN">4 8 2 9<span class="portal-pin-hash">#</span></div>
          <div class="portal-tile">
            <div>
              <span class="portal-label">${t.portalWifi}</span>
              <code>Grihosti_5G_Mesh</code>
            </div>
            <button type="button" class="portal-copy" id="pCopyWifi">${t.portalCopy}</button>
          </div>
        </div>`;
      $("#pCopyWifi").onclick = (e) => {
        const btn = e.currentTarget;
        const done = () => { btn.textContent = t.portalCopied; setTimeout(() => (btn.textContent = t.portalCopy), 1600); };
        if (navigator.clipboard?.writeText) navigator.clipboard.writeText("Grihosti_5G_Mesh").then(done, done);
        else done();
      };
    } else if (state.portalTab === "pay") {
      const paid = state.rentPaid;
      body.innerHTML = `
        <div class="portal-pane">
          <div class="portal-pane-head">
            <span class="portal-label">${t.portalReceipt}</span>
            <span class="portal-status ${paid ? "ok" : "due"}">${paid ? t.portalPaid : t.portalDue}</span>
          </div>
          <div class="portal-receipt">
            <div class="portal-row"><span class="portal-label">${t.portalReceiptNo}</span><code>STF-RCP-2026-08421</code></div>
            <div class="portal-row"><span class="portal-label">${t.portalAmount}</span><strong class="portal-amount">৳18,300</strong></div>
            <div class="portal-row"><span class="portal-label">${t.portalSeal}</span><code>${paid ? "SHA-256 · SEALED" : "—"}</code></div>
          </div>
          <button type="button" class="btn btn-green btn-sm portal-pay" id="pPayBtn">${paid ? t.portalReconciled : t.portalPayBtn}</button>
        </div>`;
      $("#pPayBtn").onclick = () => { state.rentPaid = true; renderPortal(); };
    } else {
      body.innerHTML = `
        <div class="portal-pane">
          <div class="portal-pane-head">
            <span class="portal-label">${t.portalNoticeLog}</span>
            <span class="portal-status ok">${t.portalLogged}</span>
          </div>
          <ul class="portal-log">
            <li><span class="portal-dot"></span><div><strong>${state.lang === "bn" ? "সৌর ইনভার্টার পরিদর্শন" : "Solar inverter inspection"}</strong><small>${state.lang === "bn" ? "আগামীকাল · সকাল ১১:০০ — ২৬ ঘণ্টা আগে নোটিশ" : "Tomorrow · 11:00 AM — 26h advance notice"}</small></div></li>
            <li><span class="portal-dot"></span><div><strong>${state.lang === "bn" ? "বাড়িওয়ালাকে প্রবেশের অনুমতি" : "Entry granted to landlord"}</strong><small>${state.lang === "bn" ? "২৬ নভে · বিকাল ৩:১০ — অ্যাপে স্বীকৃত" : "26 Nov · 3:10 PM — tenant acknowledged in-app"}</small></div></li>
          </ul>
        </div>`;
    }
  }

  /* Zero-Token Rule-Engine Chatbot (22_DOC_04_CHATBOT_FLOW.md) */
  function renderChatChips() {
    $("#chatChips").innerHTML = D.faqBot
      .map((item, idx) => `<button type="button" data-faq="${idx}">${state.lang === "bn" ? item.q_bn : item.q_en}</button>`)
      .join("");
  }

  /* Integrated Agriculture, Fisheries & Livestock Master Plan */
  function renderRuralZone() {
    const z = D.ruralZones[state.activeRuralZone];
    const bn = state.lang === "bn";
    const dict = D.i18n[state.lang];
    const acres = Number($("#estateAcres")?.value || 10);
    const zAcresRaw = ((acres * z.pct) / 100).toFixed(2);
    const zBighaRaw = (Number(zAcresRaw) * 3.025).toFixed(1);
    const zAcres = bn ? bnNum(zAcresRaw) : zAcresRaw;
    const zBigha = bn ? bnNum(zBighaRaw) : zBighaRaw;
    const title = bn ? z.title_bn : z.title_en;
    const summary = bn ? z.summary_bn : z.summary_en;
    const items = bn && z.items_bn ? z.items_bn : z.items;
    const bio = bn && z.biosecurity_bn ? z.biosecurity_bn : z.biosecurity;
    const allocWord = dict.ruralAllocation || "Allocation";
    const acreWord = dict.ruralAcres || "Acres";
    const bighaWord = dict.ruralBigha || "Bigha";

    $("#ruralDetail").innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <span class="eyebrow">${z.pct}% ${allocWord} • ${zAcres} ${acreWord} (${zBigha} ${bighaWord})</span>
      </div>
      <img src="${z.image}" alt="${title}" style="width:100%;aspect-ratio:16/8;object-fit:cover;border-radius:14px;margin-bottom:12px;" />
      <h3 style="font-family:var(--font-display);margin:0 0 6px;font-size:20px;">${title}</h3>
      <p style="font-size:13px;color:var(--muted);margin:0;">${summary}</p>
      <ul class="checklist-2col">
        ${items.map((it) => `<li>${it}</li>`).join("")}
      </ul>
      <div class="detail-bio">
        🛡️ ${dict.biosecurityLabel || "Biosecurity & Hygiene"}: ${bio}
      </div>
    `;
  }

  function renderLandSchedule() {
    const bn = state.lang === "bn";
    const dict = D.i18n[state.lang];
    const acres = Number($("#estateAcres").value) || 10;
    const acreWord = dict.ruralAcres || "Acres";
    const bighaWord = dict.ruralBigha || "Bigha";
    $("#acresVal").textContent = (bn ? bnNum(acres) : acres) + " " + acreWord + " (" + (bn ? bnNum((acres * 3.025).toFixed(1)) : (acres * 3.025).toFixed(1)) + " " + bighaWord + ")";

    // keep the zone-tile metric line in sync with the estate size
    $$("[data-zone-area]").forEach((el) => {
      const z = D.ruralZones[el.dataset.zoneArea];
      if (!z) return;
      const a = ((acres * z.pct) / 100).toFixed(2);
      el.textContent = `${bn ? bnNum(a) : a} ${acreWord}`;
    });

    // stream counts and zone percentages must follow the active language,
    // otherwise the English view keeps Bengali numerals
    $$("[data-zone-streams]").forEach((el) => {
      const n = (D.ruralZones[el.dataset.zoneStreams]?.items || []).length;
      el.textContent = bn ? bnNum(n) : String(n);
    });
    $$("[data-zone-pct]").forEach((el) => {
      el.textContent = el.dataset.zonePct.split("+")
        .map((v) => `${bn ? bnNum(v) : v}%`).join(" + ");
    });
    $("#scheduleBody").innerHTML = D.landSchedule
      .map((row) => {
        const a = ((acres * row.pct) / 100).toFixed(2);
        const b = (a * 3.025).toFixed(1);
        return `
        <tr>
          <td><strong>${bn ? row.zone_bn : row.zone}</strong></td>
          <td><strong>${bn ? bnNum(row.pct) : row.pct}%</strong></td>
          <td>${bn ? bnNum(a) : a} ${bn ? "একর" : "ac"} (${bn ? bnNum(b) : b} ${bn ? "বিঘা" : "bigha"})</td>
          <td>${bn ? row.purpose_bn : row.purpose}</td>
          <td><span class="spec-pill">${bn ? row.buffer_bn : row.buffer}</span></td>
        </tr>`;
      })
      .join("");
  }

  function renderCircularLoops() {
    const bn = state.lang === "bn";
    $("#circularStrip").innerHTML = D.circularLoops
      .map((c) => `
      <div class="circ-card">
        <div style="font-size:20px;margin-bottom:6px;">${c.icon}</div>
        <strong>${bn && c.title_bn ? c.title_bn : c.title}</strong>
        <p style="margin:6px 0 0;color:var(--muted);font-size:12.5px;">${bn && c.desc_bn ? c.desc_bn : c.desc}</p>
      </div>`)
      .join("");
  }

  document.addEventListener("DOMContentLoaded", () => {
    /* iBilik-style room-type tabs drive the hidden #fType select, so the
       existing filter contract (state.roomType) keeps working unchanged. */
    const typeTabs = $$("#searchForm .search-tab");
    const fType = $("#fType");
    if (typeTabs.length && fType) {
      typeTabs.forEach((tab) => {
        tab.addEventListener("click", () => {
          fType.value = tab.dataset.type;
          typeTabs.forEach((t) => {
            const on = t === tab;
            t.classList.toggle("is-active", on);
            t.setAttribute("aria-checked", String(on));
          });
        });
      });
    }

    $("#searchForm").onsubmit = (e) => {
      e.preventDefault();
      state.zone = $("#fZone").value;
      state.roomType = $("#fType").value;
      state.maxBudget = Number($("#fBudget").value);
      renderHouses();
      $("#explore").scrollIntoView({ behavior: "smooth" });
    };

    $("#quickChips").onclick = (e) => {
      const b = e.target.closest(".chip");
      if (!b) return;
      const f = b.dataset.chip;
      state.zeroDepOnly = f === "zero";
      state.gender = f === "female" ? "female" : "all";
      $$("#quickChips .chip").forEach((c) => c.classList.toggle("active", c === b));
      renderHouses();
    };

    $("#cardsGrid").onclick = (e) => {
      const b = e.target.closest("[data-open]");
      if (b) openCheckoutDrawer(b.dataset.open);
    };
    $("#drawer").onclick = (e) => { if (e.target.id === "drawer") $("#drawer").classList.remove("open"); };

    $("#langBtn").onclick = () => applyLang(state.lang === "bn" ? "en" : "bn");

    /* Off-canvas navigation */
    const navPanel = $("#navPanel"), navScrim = $("#navScrim"), navBurger = $("#navBurger");
    function setNav(open) {
      if (!navPanel || !navBurger) return;
      navPanel.classList.toggle("open", open);
      navPanel.setAttribute("aria-hidden", String(!open));
      navBurger.setAttribute("aria-expanded", String(open));
      if (navScrim) {
        navScrim.hidden = !open;
        navScrim.classList.toggle("open", open);
      }
      document.body.style.overflow = open ? "hidden" : "";
    }
    if (navBurger) navBurger.onclick = () => setNav(!navPanel.classList.contains("open"));
    if (navScrim) navScrim.onclick = () => setNav(false);
    const navClose = $("#navClose");
    if (navClose) navClose.onclick = () => setNav(false);
    // clicking a link inside the panel closes it so the anchor jump is visible
    if (navPanel) navPanel.addEventListener("click", (e) => { if (e.target.closest("a.btn")) setNav(false); });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && navPanel?.classList.contains("open")) setNav(false);
    });

    $("#themeBtn").onclick = () => {
      state.theme = state.theme === "light" ? "dark" : "light";
      document.documentElement.setAttribute("data-theme", state.theme);
      $("#themeBtn").textContent = state.theme === "dark" ? "☀" : "☾";
      try { localStorage.setItem("p1_theme", state.theme); } catch (_) { /* storage blocked */ }
    };

    ["#rSleep", "#rWork", "#rSoc"].forEach((s) => $(s).addEventListener("input", renderMates));
    ["#yR0", "#yV0", "#yC", "#yN", "#yR", "#yU", "#yF", "#yM"].forEach((s) => $(s).addEventListener("input", calcYield));

    $("#calcUnit").onchange = (e) => {
      state.calcUnit = e.target.value;
      // a new unit may not support the add-ons currently ticked
      const h = D.houses.find((x) => x.id === state.calcUnit);
      if (h && !h.aircond) state.calcAc = false;
      if (h && h.bath === "attached") state.calcBath = false;
      renderCalc();
    };
    $("#calcAc").onchange = (e) => { state.calcAc = e.target.checked; renderCalc(); };
    $("#calcBath").onchange = (e) => { state.calcBath = e.target.checked; renderCalc(); };

    $("#portalTabs").onclick = (e) => {
      const b = e.target.closest(".chip");
      if (!b) return;
      state.portalTab = b.dataset.ptab;
      $$("#portalTabs .chip").forEach((c) => c.classList.toggle("active", c === b));
      renderPortal();
    };

    $("#chatFab").onclick = () => $("#chatBox").classList.toggle("open");
    $("#chatClose").onclick = () => $("#chatBox").classList.remove("open");
    $("#chatChips").onclick = (e) => {
      const b = e.target.closest("[data-faq]");
      if (!b) return;
      const item = D.faqBot[Number(b.dataset.faq)];
      const q = state.lang === "bn" ? item.q_bn : item.q_en;
      const a = state.lang === "bn" ? item.a_bn : item.a_en;
      $("#chatLog").innerHTML += `<div class="msg-user">${q}</div><div class="msg-bot">${a}</div>`;
      $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
    };

    $("#zoneMap").onclick = (e) => {
      const btn = e.target.closest("[data-zone]");
      if (!btn) return;
      state.activeRuralZone = btn.dataset.zone;
      $$("#zoneMap .zone-tile").forEach((t) => t.classList.toggle("active", t === btn));
      renderRuralZone();
    };
    $("#estateAcres").oninput = () => {
      renderLandSchedule();
      renderRuralZone();
    };

    const savedPal = localStorage.getItem("p1_palette") || "plum-forest";
    // Values cached from an older build (or hand-edited storage) must not leave
    // the document on a palette that no longer exists.
    const PALETTES = ["plum-forest", "cobalt-amber", "high-contrast"];
    const A11Y_PALETTES = ["cobalt-amber", "high-contrast"];
    // Mirror of the header swatch gradients. Kept in JS so the off-canvas panel
    // can be generated once and re-labelled on every language switch.
    const PAL_META = {
      "plum-forest":     { grad: "linear-gradient(135deg,#3B1E3F,#16A34A)", key: "palPlumForest", tag: "" },
      "cobalt-amber":    { grad: "linear-gradient(135deg,#1E3A8A,#F59E0B)", key: "palCobaltAmber", tag: "palA11yHue" },
      "high-contrast":   { grad: "linear-gradient(135deg,#000000,#FFE94A)", key: "palHighContrast", tag: "palA11yLowVision" }
    };
    function currentPalette() {
      const p = document.documentElement.getAttribute("data-palette");
      return PALETTES.includes(p) ? p : "plum-forest";
    }
    function markPalette(pal) {
      $$("#paletteBar .pal-dot").forEach((b) => {
        const on = b.dataset.pal === pal;
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      $$("#navPalette .nav-pal-opt").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.dataset.pal === pal));
      });
    }
    // The off-canvas panel names each standard in words — a colour-blind visitor
    // cannot read the header dots, so the names are the accessible control.
    function renderPalettePanel() {
      const host = $("#navPalette");
      if (!host) return;
      const dict = D.i18n[state.lang] || D.i18n.bn;
      host.innerHTML = PALETTES.map((pal) => {
        const m = PAL_META[pal];
        const label = dict[m.key] || pal;
        const a11y = A11Y_PALETTES.includes(pal);
        const tag = a11y ? `<em>${dict[m.tag] || ""}</em>` : "";
        return `<button type="button" class="nav-pal-opt" data-pal="${pal}" data-a11y="${a11y ? 1 : 0}"
            aria-pressed="false" aria-label="${label}${a11y ? " — " + (dict.palA11yTag || "") : ""}"
            title="${label}" style="--pal-grad:${m.grad};"><i aria-hidden="true"></i><span>${label}</span>${tag}</button>`;
      }).join("");
      markPalette(currentPalette());
    }
    function setPalette(pal) {
      if (!PALETTES.includes(pal)) return;
      document.documentElement.setAttribute("data-palette", pal);
      try { localStorage.setItem("p1_palette", pal); } catch (_) { /* storage blocked */ }
      markPalette(pal);
      // A warm-paper reading theme makes no sense at night, so it forces the
      // light ground instead of pairing with whatever the visitor had on.
      if (pal === "sepia-read" && document.documentElement.getAttribute("data-theme") === "dark") {
        state.theme = "light";
        document.documentElement.setAttribute("data-theme", "light");
        const tb = $("#themeBtn");
        if (tb) tb.textContent = "☾";
        try { localStorage.setItem("p1_theme", "light"); } catch (_) { /* storage blocked */ }
      }
      const live = $("#palStatus");
      if (live) {
        const dict = D.i18n[state.lang] || D.i18n.bn;
        live.textContent = (dict.palSwitched || "") + (dict[PAL_META[pal].key] || pal);
      }
    }
    // Header rail labels are generated per language, so they are refreshed by
    // applyLang() through renderPalette(), which runs after the text pass.
    window.P1_RENDER_PALETTE_PANEL = renderPalettePanel;

    const initialPal = PALETTES.includes(savedPal) ? savedPal : "plum-forest";
    setPalette(initialPal);
    const palRail = $("#paletteBar");
    if (palRail) {
      palRail.addEventListener("click", (e) => {
        const d = e.target.closest(".pal-dot");
        if (d) setPalette(d.dataset.pal);
      });
      // arrow-key roving so the eight swatches are usable without a mouse
      palRail.addEventListener("keydown", (e) => {
        if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
        const dots = $$("#paletteBar .pal-dot");
        const i = dots.indexOf(document.activeElement);
        if (i < 0) return;
        e.preventDefault();
        let n = i;
        if (e.key === "ArrowLeft") n = (i - 1 + dots.length) % dots.length;
        if (e.key === "ArrowRight") n = (i + 1) % dots.length;
        if (e.key === "Home") n = 0;
        if (e.key === "End") n = dots.length - 1;
        dots[n].focus();
        setPalette(dots[n].dataset.pal);
      });
    }
    const navPal = $("#navPalette");
    if (navPal) navPal.addEventListener("click", (e) => {
      const b = e.target.closest(".nav-pal-opt");
      if (b) setPalette(b.dataset.pal);
    });

    // Only these wordmarks are offered in the header picker. A visitor who
    // previously chose a retired option still has it cached in localStorage, so
    // validate the saved value and fall back rather than leaving a blank select.
    const LOGO_CHOICES = [
      "grihostiOS-wordmark.png",
      "grihostiOS-primary-horizontal.png",
      "colored-text-logo-on-light.png",
      "dark-text-logo-on-light.png",
      "light-text-logo-on-light.png",
      "light-emblem-logo-on-light.png",
      "light-emblem2-logo-on-light.png"
    ];
    // The header carries the wordmark alone; the emblem lives in the footer lockup.
    const DEFAULT_LOGO = "grihostiOS-wordmark.png";

    // Full-colour artwork cannot be tinted with a CSS filter — brightness(0)
    // would flatten the emblem to a black silhouette. These logos ship a
    // hand-built dark-mode twin instead, so we swap the file rather than filter.
    const LOGO_DARK_VARIANT = {
      "grihostiOS-wordmark.png": "grihostiOS-wordmark-dark.png",
      "grihostiOS-primary-horizontal.png": "grihostiOS-primary-horizontal-dark.png"
    };

    const cachedLogo = localStorage.getItem("p1_logo");
    // If user or browser had the old full lockup cached, migrate to the text-only wordmark
    let savedLogo = DEFAULT_LOGO;
    if (cachedLogo && cachedLogo !== "grihostiOS-primary-horizontal.png" && LOGO_CHOICES.includes(cachedLogo)) {
      savedLogo = cachedLogo;
    } else {
      try { localStorage.setItem("p1_logo", DEFAULT_LOGO); } catch (_) { /* storage blocked */ }
    }
    // Footer sits on a dark plum surface: always keep the full lockup with emblem.
    const FOOTER_LOGO_SRC = "assets/brand/grihostiOS-primary-horizontal-dark.png";
    const FOOTER_LOGO_MAP = {
      "grihostiOS-wordmark.png": "grihostiOS-primary-horizontal-dark.png",
      "grihostiOS-primary-horizontal.png": "grihostiOS-primary-horizontal-dark.png",
      "colored-text-logo-on-light.png": "grihostiOS-primary-horizontal-dark.png",
      "dark-text-logo-on-light.png": "grihostiOS-primary-horizontal-dark.png",
      "light-emblem-logo-on-light.png": "grihostiOS-primary-horizontal-dark.png",
      "light-emblem2-logo-on-light.png": "grihostiOS-primary-horizontal-dark.png",
      "logo-white.png": "grihostiOS-primary-horizontal-dark.png"
    };
    function footerSrc(file) {
      return FOOTER_LOGO_SRC;
    }

    /* Day/night logo tint.
       The wordmark assets are a single colour, so we paint them with a CSS filter:
         daylight  → pure black  (#000)
         night     → bright white (#FFF)
       Filter maths (per-channel, luminance-preserving):
         0.33·R + 0.33·G + 0.33·B + 0      → drop the artwork's own colour
         target·L + 0                      → multiply into the wanted tone
       so filter = 'brightness(0) invert(1)' yields clean white and
                  'brightness(0)'            yields clean black. */
    function applyLogoTheme(theme) {
      const img = $("#mainLogoImg");
      const navLogo = document.querySelector(".nav-panel-logo");
      if (navLogo) {
        navLogo.src = "assets/brand/" + (theme === "dark" ? "grihostiOS-wordmark-dark.png" : "grihostiOS-wordmark.png");
      }
      if (!img) return;
      const base = localStorage.getItem("p1_logo") || DEFAULT_LOGO;
      const darkTwin = LOGO_DARK_VARIANT[base];

      if (darkTwin) {
        // Full-colour logo: swap to its dark-mode twin, never filter it.
        img.classList.remove("logo-aware");
        img.dataset.tint = "";
        img.src = "assets/brand/" + (theme === "dark" ? darkTwin : base);
        return;
      }

      img.classList.add("logo-aware");
      img.dataset.tint = theme === "dark" ? "light" : "dark";
    }

    function applyLogo(file) {
      const m = $("#mainLogoImg");
      const f = $("#footerLogoImg");
      if (m) m.src = "assets/brand/" + file;
      if (f) f.src = footerSrc(file);
      if ($("#logoSelect")) $("#logoSelect").value = file;
      localStorage.setItem("p1_logo", file);
      applyLogoTheme(document.documentElement.getAttribute("data-theme") || "light");
    }
    applyLogo(savedLogo);
    $("#logoSelect")?.addEventListener("change", (e) => applyLogo(e.target.value));

    /* keep the wordmark legible: pure black by day, bright white at night */
    const syncLogoToTheme = () => applyLogoTheme(document.documentElement.getAttribute("data-theme") || "light");
    syncLogoToTheme();
    new MutationObserver(syncLogoToTheme).observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["data-theme"]
    });

    /* restore the visitor's saved language + theme so account.html stays in sync */
    try {
      const savedTheme = localStorage.getItem("p1_theme");
      if (savedTheme === "dark" || savedTheme === "light") {
        state.theme = savedTheme;
        document.documentElement.setAttribute("data-theme", savedTheme);
        $("#themeBtn").textContent = savedTheme === "dark" ? "☀" : "☾";
      }
    } catch (_) { /* storage blocked */ }
    // Sepia reading is a warm-paper theme; a cached dark mode must not win over it.
    if (currentPalette() === "sepia-read" && document.documentElement.getAttribute("data-theme") === "dark") {
      state.theme = "light";
      document.documentElement.setAttribute("data-theme", "light");
      $("#themeBtn").textContent = "☾";
    }

    applyLang(localStorage.getItem("p1_lang") === "en" ? "en" : "bn");
    renderMates();
    calcYield();
    renderCalc();
    renderPortal();
    renderCircularLoops();
    renderLandSchedule();
    renderRuralZone();
  });})();
