/* ==========================================================================
   গৃহস্থী ওএস Co-Living — Interactive Application Engine
   ========================================================================== */

(function () {
  const DATA = window.GRIHOSTI_DATA;
  const I18N = window.GRIHOSTI_I18N;

  const state = {
    lang: "en",
    theme: "light",
    hub: "all",
    type: "all",
    maxBudget: 999999,
    chipFilter: "all",
    sortBy: "recommended",
    savedOnly: false,
    savedIds: JSON.parse(localStorage.getItem("grihosti_saved") || "[]"),
    rsvpIds: JSON.parse(localStorage.getItem("grihosti_rsvp") || "[]"),
    activePillar: "hydroponics",
    activePortalTab: "key",
    rentPaid: false,
    lastReceiptId: "STFL-RCP-2026-08421"
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function formatBDT(num) {
    return "৳" + Number(num).toLocaleString("en-IN");
  }

  function showToast(msg) {
    const t = $("#toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(t._timer);
    t._timer = setTimeout(() => t.classList.remove("show"), 2800);
  }

  /* ------------------------------------------------------------------------
     1. Bilingual (EN / বাংলা) & Theme & Logo Color Customizer
     ------------------------------------------------------------------------ */
  function applyLanguage(lang) {
    state.lang = lang;
    document.documentElement.lang = lang;
    const dict = I18N[lang];
    $$("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key]) el.textContent = dict[key];
    });
    $$(".lang-pill button").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === lang);
    });
    renderHouses();
    renderCommons();
  }

  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    $("#themeIcon").textContent = theme === "dark" ? "☀" : "☾";
  }

  const LOGO_PALETTES = {
    plum: { primary: "#3B1E3F", leaf: "#16A34A", accent: "#F59E0B", water: "#0EA5E9" },
    forest: { primary: "#14532D", leaf: "#22C55E", accent: "#EAB308", water: "#0284C7" },
    terracotta: { primary: "#7C2D12", leaf: "#15803D", accent: "#F59E0B", water: "#0D9488" },
    ocean: { primary: "#0F766E", leaf: "#10B981", accent: "#FBBF24", water: "#3B82F6" }
  };

  function applyLogoPalette(name) {
    const p = LOGO_PALETTES[name];
    if (!p) return;
    const root = document.documentElement.style;
    root.setProperty("--logo-primary", p.primary);
    root.setProperty("--logo-leaf", p.leaf);
    root.setProperty("--logo-accent", p.accent);
    root.setProperty("--logo-water", p.water);
    $$(".swatch-btn").forEach((b) => b.classList.toggle("active", b.dataset.palette === name));
    showToast(`Logo palette switched to ${name.toUpperCase()}`);
  }

  /* ------------------------------------------------------------------------
     2. Explore Houses, Filters, Map Pins & Saved Shortlist
     ------------------------------------------------------------------------ */
  function getFilteredHouses() {
    let list = DATA.houses.filter((h) => {
      if (state.savedOnly && !state.savedIds.includes(h.id)) return false;
      if (state.hub !== "all" && h.hub !== state.hub) return false;
      if (state.type !== "all" && h.type !== state.type) return false;
      if (h.price > state.maxBudget) return false;

      if (state.chipFilter === "zero-deposit" && h.depositMode !== "zero") return false;
      if (state.chipFilter === "female" && !h.femaleWing) return false;
      if (state.chipFilter === "pet" && !h.petFriendly) return false;
      if (state.chipFilter === "farm" && !h.tags.some((t) => /Farm|Aquaponics|Permaculture/i.test(t))) return false;
      return true;
    });

    if (state.sortBy === "price-asc") list.sort((a, b) => a.price - b.price);
    if (state.sortBy === "price-desc") list.sort((a, b) => b.price - a.price);
    if (state.sortBy === "eco") list.sort((a, b) => b.ecoScore - a.ecoScore);
    return list;
  }

  function renderHouses() {
    const grid = $("#housesGrid");
    const list = getFilteredHouses();
    const dict = I18N[state.lang];
    $("#savedCount").textContent = state.savedIds.length;

    if (list.length === 0) {
      grid.innerHTML = `
        <div style="grid-column:1/-1;text-align:center;padding:48px 20px;background:var(--bg-surface);border:1px solid var(--border);border-radius:var(--radius-lg);">
          <h3>No matching sanctuaries found</h3>
          <p style="color:var(--ink-muted);">Try widening your budget or resetting filters.</p>
          <button type="button" class="btn btn-primary" onclick="window.resetGrihostiFilters()">Reset All Filters</button>
        </div>`;
      renderMap([]);
      return;
    }

    grid.innerHTML = list
      .map((h) => {
        const isSaved = state.savedIds.includes(h.id);
        const title = state.lang === "bn" ? h.nameBn : h.name;
        const hub = state.lang === "bn" ? h.hubBn : h.hub;
        const vibe = state.lang === "bn" ? h.vibeBn : h.vibe;
        const depLabel = h.depositMode === "zero" ? dict.zeroDeposit : dict.escrowDeposit;

        return `
        <article class="house-card">
          <div class="house-media">
            <img src="${h.image}" alt="${title}" loading="lazy" />
            <div class="house-badges">
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <span class="badge badge-green">Eco ${h.ecoScore}/100</span>
                <span class="badge ${h.depositMode === "zero" ? "badge-amber" : "badge-glass"}">${depLabel}</span>
              </div>
              <button type="button" class="save-btn ${isSaved ? "saved" : ""}" data-save="${h.id}" aria-label="Save ${title}">
                ${isSaved ? "♥" : "♡"}
              </button>
            </div>
          </div>
          <div class="house-body">
            <div class="house-loc">${hub} • ${h.bedsLeft} beds open</div>
            <h3 class="house-title">${title}</h3>
            <p class="house-vibe">${vibe}</p>
            <div class="house-perks">
              ${h.tags.map((t) => `<span class="perk-tag">${t}</span>`).join("")}
            </div>
            <div class="house-footer">
              <div class="price-block">
                <span class="price-main">${formatBDT(h.price)}</span>
                <span class="price-sub">${dict.allInclusive}</span>
              </div>
              <button type="button" class="btn btn-plum btn-sm" data-inspect="${h.id}">${dict.bookTourBtn}</button>
            </div>
          </div>
        </article>`;
      })
      .join("");

    renderMap(list);
  }

  function renderMap(list) {
    const map = $("#dhakaMap");
    if (!map) return;
    // Remove old pins
    map.querySelectorAll(".map-pin").forEach((p) => p.remove());
    $("#mapStatus").textContent = `${list.length} active sanctuaries shown`;

    list.forEach((h) => {
      const pin = document.createElement("button");
      pin.type = "button";
      pin.className = "map-pin";
      pin.style.left = h.mapPos.x + "%";
      pin.style.top = h.mapPos.y + "%";
      pin.textContent = `${h.hub} • ${formatBDT(h.price)}`;
      pin.addEventListener("click", () => openHouseModal(h.id));
      map.appendChild(pin);
    });
  }

  window.resetGrihostiFilters = function () {
    state.hub = "all";
    state.type = "all";
    state.maxBudget = 999999;
    state.chipFilter = "all";
    state.savedOnly = false;
    $("#searchHub").value = "all";
    $("#searchType").value = "all";
    $("#searchBudget").value = "999999";
    $$("#filterChips .chip").forEach((c) => c.classList.toggle("active", c.dataset.filter === "all"));
    renderHouses();
  };

  /* ------------------------------------------------------------------------
     3. Room Inspector, Cost Calculator & 3-Step Booking Modal
     ------------------------------------------------------------------------ */
  function openHouseModal(houseId) {
    const h = DATA.houses.find((item) => item.id === houseId);
    if (!h) return;

    let selectedRoomIdx = 0;
    let durationMonths = 6;
    let includeHarvestMeal = true;

    const modal = $("#houseModal");
    const content = $("#modalContent");

    function renderModalBody() {
      const room = h.rooms[selectedRoomIdx];
      const discount = durationMonths >= 12 ? 0.08 : durationMonths >= 6 ? 0.04 : 0;
      const baseRent = Math.round(room.price * (1 - discount));
      const mealCost = includeHarvestMeal ? 3200 : 0;
      const totalMonthly = baseRent + h.utilityCap + mealCost;
      const escrowDeposit = h.depositMode === "zero" ? 0 : baseRent;

      content.innerHTML = `
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:start;">
          <div>
            <img src="${h.image}" alt="${h.name}" style="width:100%;border-radius:var(--radius-md);aspect-ratio:16/10;object-fit:cover;margin-bottom:14px;" />
            <span class="badge badge-green">${h.hub} • Eco ${h.ecoScore}/100</span>
            <h2 id="modalTitle" style="margin:10px 0 6px;font-size:22px;">${h.name}</h2>
            <p style="color:var(--ink-muted);font-size:14px;margin:0 0 12px;">${h.vibe}</p>
            <div style="padding:12px;border-radius:var(--radius-md);background:var(--bg-mint);font-size:13px;color:var(--green-deep);font-weight:600;">
              🌱 Included Harvest Perk: ${h.harvestPerk}
            </div>
          </div>

          <div style="background:var(--bg-canvas);border:1px solid var(--border);border-radius:var(--radius-lg);padding:18px;">
            <h3 style="margin:0 0 12px;font-size:16px;">Transparent Cost &amp; Stay Builder</h3>
            <label style="display:block;font-size:12px;font-weight:700;margin-bottom:4px;">Select Room Tier</label>
            <select id="mRoomSelect" style="width:100%;padding:9px;border-radius:8px;border:1px solid var(--border);background:var(--bg-surface);color:var(--ink);margin-bottom:12px;">
              ${h.rooms.map((r, i) => `<option value="${i}" ${i === selectedRoomIdx ? "selected" : ""}>${r.tier} (${r.sqft} sq.ft) — ${formatBDT(r.price)}</option>`).join("")}
            </select>

            <label style="display:block;font-size:12px;font-weight:700;margin-bottom:4px;">Stay Duration</label>
            <select id="mDurationSelect" style="width:100%;padding:9px;border-radius:8px;border:1px solid var(--border);background:var(--bg-surface);color:var(--ink);margin-bottom:12px;">
              <option value="1" ${durationMonths === 1 ? "selected" : ""}>1 Month (Flexible)</option>
              <option value="3" ${durationMonths === 3 ? "selected" : ""}>3 Months</option>
              <option value="6" ${durationMonths === 6 ? "selected" : ""}>6 Months (4% Utopian Discount)</option>
              <option value="12" ${durationMonths === 12 ? "selected" : ""}>12 Months (8% Utopian Discount)</option>
            </select>

            <label style="display:flex;align-items:center;gap:8px;font-size:13px;font-weight:600;margin-bottom:14px;cursor:pointer;">
              <input type="checkbox" id="mMealCheck" ${includeHarvestMeal ? "checked" : ""} />
              Add Farm-to-Table Community Tiffin (+৳3,200/mo)
            </label>

            <div style="border-top:1px solid var(--border);padding-top:10px;font-size:13px;display:grid;gap:6px;">
              <div style="display:flex;justify-content:space-between;"><span>Base Rent</span><strong>${formatBDT(baseRent)}</strong></div>
              <div style="display:flex;justify-content:space-between;"><span>Exact-Tariff Utility Cap (DPDC/WASA/Fiber)</span><strong>${formatBDT(h.utilityCap)}</strong></div>
              <div style="display:flex;justify-content:space-between;"><span>Community Tiffin</span><strong>${formatBDT(mealCost)}</strong></div>
              <div style="display:flex;justify-content:space-between;font-size:16px;padding-top:6px;border-top:1px dashed var(--border);">
                <strong>Total Monthly</strong><strong style="color:var(--green-deep);">${formatBDT(totalMonthly)}</strong>
              </div>
              <div style="display:flex;justify-content:space-between;color:var(--ink-muted);">
                <span>Security Deposit (Statutory Escrow)</span><strong>${escrowDeposit === 0 ? "৳0 (Zero-Deposit)" : formatBDT(escrowDeposit)}</strong>
              </div>
            </div>

            <form id="mBookingForm" style="margin-top:16px;display:grid;gap:8px;">
              <input type="text" id="mGuestName" placeholder="Your Full Name" required style="padding:9px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg-surface);color:var(--ink);" />
              <input type="tel" id="mGuestPhone" placeholder="+880 1XXX-XXXXXX" required style="padding:9px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg-surface);color:var(--ink);" />
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
                <button type="submit" data-mode="tour" class="btn btn-outline btn-sm">Schedule Tour</button>
                <button type="submit" data-mode="reserve" class="btn btn-primary btn-sm">Reserve &amp; Draft Lease</button>
              </div>
            </form>
          </div>
        </div>`;

      $("#mRoomSelect").addEventListener("change", (e) => {
        selectedRoomIdx = Number(e.target.value);
        renderModalBody();
      });
      $("#mDurationSelect").addEventListener("change", (e) => {
        durationMonths = Number(e.target.value);
        renderModalBody();
      });
      $("#mMealCheck").addEventListener("change", (e) => {
        includeHarvestMeal = e.target.checked;
        renderModalBody();
      });

      $("#mBookingForm").addEventListener("submit", (e) => {
        e.preventDefault();
        const mode = e.submitter?.dataset?.mode || "reserve";
        const name = $("#mGuestName").value.trim();
        const phone = $("#mGuestPhone").value.trim();
        const refId = "GRI-RES-2026-" + Math.floor(1000 + Math.random() * 9000);
        const hash = "sha256:" + Math.random().toString(16).slice(2, 14) + "f9a4";

        content.innerHTML = `
          <div style="text-align:center;padding:18px 8px;">
            <div style="font-size:42px;margin-bottom:8px;">✅</div>
            <h2 style="margin:0 0 8px;">${mode === "tour" ? "Live Tour Confirmed!" : "Sanctuary Reserved & Lease Drafted!"}</h2>
            <p style="color:var(--ink-muted);max-width:50ch;margin:0 auto 18px;">
              Thank you, <strong>${name}</strong> (${phone}). Your ${mode === "tour" ? "guided visit" : "digital agreement preview"} for <strong>${h.name} — ${room.tier}</strong> is ready.
            </p>
            <div class="receipt-box" style="text-align:left;max-width:520px;margin:0 auto 20px;">
              <div><strong>REFERENCE ID:</strong> ${refId}</div>
              <div><strong>MONTHLY TOTAL:</strong> ${formatBDT(totalMonthly)} (${durationMonths} mo)</div>
              <div><strong>ESCROW DEPOSIT:</strong> ${escrowDeposit === 0 ? "৳0 (Zero-Deposit)" : formatBDT(escrowDeposit)}</div>
              <div><strong>STATUTE SEAL:</strong> BD Premise Rent Control Act 1991</div>
              <div><strong>CRYPTO HASH:</strong> ${hash}</div>
            </div>
            <button type="button" class="btn btn-primary" onclick="document.getElementById('houseModal').classList.remove('open')">Done</button>
          </div>`;
        showToast(`${refId} generated!`);
      });
    }

    renderModalBody();
    modal.classList.add("open");
  }

  /* ------------------------------------------------------------------------
     4. Roommate Compatibility Matcher
     ------------------------------------------------------------------------ */
  function renderRoommates() {
    const userVec = [
      Number($("#rangeSleep").value),
      Number($("#rangeWork").value),
      Number($("#rangeSocial").value),
      Number($("#rangeFood").value),
      Number($("#rangeTidy").value)
    ];

    $("#valSleep").textContent = userVec[0] + "%";
    $("#valWork").textContent = userVec[1] + "%";
    $("#valSocial").textContent = userVec[2] + "%";
    $("#valFood").textContent = userVec[3] + "%";
    $("#valTidy").textContent = userVec[4] + "%";

    const scored = DATA.roommates
      .map((m) => {
        const diff = m.vector.reduce((acc, v, idx) => acc + Math.abs(v - userVec[idx]), 0);
        const pct = Math.max(55, Math.round(100 - diff / 5.2));
        return { ...m, pct };
      })
      .sort((a, b) => b.pct - a.pct);

    $("#mateList").innerHTML = scored
      .map(
        (m) => `
      <div class="mate-card">
        <div style="display:flex;align-items:center;gap:12px;">
          <div class="mate-avatar">${m.name.split(" ").map((x) => x[0]).join("")}</div>
          <div>
            <div style="font-weight:700;font-size:15px;">${m.name}</div>
            <div style="font-size:12px;color:var(--green-deep);font-weight:600;">${m.role} • ${m.house}</div>
            <div style="font-size:12px;color:var(--ink-muted);margin-top:2px;">${m.bio}</div>
          </div>
        </div>
        <div class="mate-score">${m.pct}%</div>
      </div>`
      )
      .join("");
  }

  /* ------------------------------------------------------------------------
     5. Utopian Commons & Community Events
     ------------------------------------------------------------------------ */
  function renderCommons() {
    const p = DATA.commonsPillars[state.activePillar];
    const title = state.lang === "bn" ? p.titleBn : p.title;
    $("#commonsPanel").innerHTML = `
      <div class="commons-media">
        <img src="${p.image}" alt="${title}" />
      </div>
      <div>
        <h3 style="font-size:24px;margin:0 0 10px;">${title}</h3>
        <p style="color:var(--ink-secondary);margin:0;">${p.desc}</p>
        <div class="metric-grid">
          ${p.metrics
            .map(
              (m) => `
            <div class="metric-box">
              <div class="metric-val">${m.val}</div>
              <div class="metric-lbl">${m.lbl}</div>
            </div>`
            )
            .join("")}
        </div>
      </div>`;
  }

  function renderEvents() {
    $("#eventsGrid").innerHTML = DATA.events
      .map((ev) => {
        const joined = state.rsvpIds.includes(ev.id);
        return `
        <div class="event-card">
          <div class="event-date">${ev.date}</div>
          <h4 style="margin:0;font-size:16px;">${ev.title}</h4>
          <div style="font-size:13px;color:var(--ink-muted);">${ev.hub} • ${ev.spots}</div>
          <button type="button" class="btn ${joined ? "btn-primary" : "btn-outline"} btn-sm" data-rsvp="${ev.id}" style="margin-top:auto;">
            ${joined ? "✓ RSVP Confirmed" : "Join Gathering"}
          </button>
        </div>`;
      })
      .join("");
  }

  /* ------------------------------------------------------------------------
     6. Safeguards & Resident OS Portal
     ------------------------------------------------------------------------ */
  function renderSafeguards() {
    $("#safeguardsGrid").innerHTML = DATA.safeguards
      .map(
        (s) => `
      <div class="safeguard-card">
        <span class="safeguard-code">${s.code}</span>
        <h3 style="margin:0 0 8px;font-size:17px;">${s.title}</h3>
        <p style="margin:0;font-size:14px;color:var(--ink-muted);">${s.desc}</p>
      </div>`
      )
      .join("");
  }

  function renderPortal() {
    const body = $("#portalBody");
    if (state.activePortalTab === "key") {
      body.innerHTML = `
        <h3 style="margin-top:0;">Smart-Lock Digital Key &amp; Fiber Access</h3>
        <p style="color:var(--ink-muted);font-size:14px;">Dhanmondi Lakeview Sanctuary • Room 3B (Private En-Suite)</p>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:16px;">
          <div class="metric-box">
            <div class="metric-lbl">Rotating Door PIN (Valid 24h)</div>
            <div class="metric-val" style="letter-spacing:4px;">4829#</div>
            <button type="button" class="btn btn-outline btn-sm" style="margin-top:10px;" onclick="navigator.clipboard?.writeText('4829#');alert('PIN 4829# copied!')">Copy PIN</button>
          </div>
          <div class="metric-box">
            <div class="metric-lbl">1Gbps Dual-ISP Wi-Fi</div>
            <div class="metric-val" style="font-size:18px;">Grihosti_5G_Mesh</div>
            <div style="font-size:12px;color:var(--ink-muted);margin-top:4px;">Solar UPS Protected • 0ms Drop</div>
          </div>
        </div>`;
    } else if (state.activePortalTab === "pay") {
      body.innerHTML = `
        <h3 style="margin-top:0;">Rent Ledger &amp; Cryptographic Receipt</h3>
        <p style="color:var(--ink-muted);font-size:14px;">Instant reconciliation via bKash, Nagad, or SSLCOMMERZ with immutable SHA-256 verification.</p>
        <div class="receipt-box" style="margin-bottom:16px;">
          <div><strong>RECEIPT ID:</strong> ${state.lastReceiptId}</div>
          <div><strong>PERIOD:</strong> December 2026 • Room 3B + Exact DPDC/WASA</div>
          <div><strong>AMOUNT:</strong> ৳18,300 (Rent ৳16,500 + Utilities ৳1,800)</div>
          <div><strong>STATUS:</strong> <span style="color:var(--green-deep);font-weight:800;">${state.rentPaid ? "RECONCILED &amp; SIGNED" : "DUE IN 3 DAYS"}</span></div>
          <div><strong>HASH SEAL:</strong> sha256:8c4f21a9e7710b3d...e912</div>
        </div>
        <button type="button" id="payRentBtn" class="btn btn-primary btn-sm">
          ${state.rentPaid ? "✓ Paid via bKash • Download Receipt" : "Pay ৳18,300 via bKash / Nagad"}
        </button>`;
      $("#payRentBtn").addEventListener("click", () => {
        state.rentPaid = true;
        renderPortal();
        showToast("Payment reconciled! SHA-256 Receipt issued.");
      });
    } else if (state.activePortalTab === "notice") {
      body.innerHTML = `
        <h3 style="margin-top:0;">24-Hour Entry Notice &amp; Care Log</h3>
        <p style="color:var(--ink-muted);font-size:14px;">Statutory NO-02 compliance: no staff or landlord can enter without your verifiable 24h digital approval.</p>
        <div class="mate-card">
          <div>
            <strong>Solar Inverter &amp; Hydroponic Pump Check</strong>
            <div style="font-size:12px;color:var(--ink-muted);">Scheduled: Tomorrow, 11:00 AM (26h advance notice logged)</div>
          </div>
          <span class="badge badge-green">Approved</span>
        </div>`;
    } else {
      body.innerHTML = `
        <h3 style="margin-top:0;">Rooftop Harvest Credits</h3>
        <p style="color:var(--ink-muted);font-size:14px;">Redeem your weekly share of pesticide-free rooftop lettuce, basil, cherry tomatoes, and aquaponics greens.</p>
        <div class="metric-grid">
          <div class="metric-box"><div class="metric-val">2.5 kg</div><div class="metric-lbl">Available This Friday</div></div>
          <div class="metric-box"><div class="metric-val">৳1,450</div><div class="metric-lbl">Grocery Savings This Month</div></div>
        </div>`;
    }
  }

  /* ------------------------------------------------------------------------
     7. Partner Yield Estimator
     ------------------------------------------------------------------------ */
  function updatePartnerYield() {
    const rate = Number($("#partnerHub").value);
    const rooms = Number($("#partnerRooms").value);
    $("#partnerRoomsVal").textContent = rooms;
    const gross = Math.round(rate * rooms * 0.94); // 94% target occupancy
    $("#partnerYieldOut").textContent = formatBDT(gross) + " / mo";
  }

  /* ------------------------------------------------------------------------
     8. Event Bindings & Boot
     ------------------------------------------------------------------------ */
  function init() {
    // Search form
    $("#searchForm").addEventListener("submit", (e) => {
      e.preventDefault();
      state.hub = $("#searchHub").value;
      state.type = $("#searchType").value;
      state.maxBudget = Number($("#searchBudget").value);
      state.savedOnly = false;
      renderHouses();
      $("#explore").scrollIntoView({ behavior: "smooth" });
    });

    // Chips
    $("#filterChips").addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      state.chipFilter = btn.dataset.filter;
      state.savedOnly = false;
      $$("#filterChips .chip").forEach((c) => c.classList.toggle("active", c === btn));
      renderHouses();
    });

    // Sort & Map
    $("#sortSelect").addEventListener("change", (e) => {
      state.sortBy = e.target.value;
      renderHouses();
    });

    $("#mapToggleBtn").addEventListener("click", () => {
      $("#mapPanel").classList.toggle("open");
    });

    // Saved filter
    $("#savedFilterBtn").addEventListener("click", () => {
      state.savedOnly = !state.savedOnly;
      renderHouses();
      $("#explore").scrollIntoView({ behavior: "smooth" });
      showToast(state.savedOnly ? "Showing saved sanctuaries" : "Showing all sanctuaries");
    });

    // House grid delegation (Save & Inspect)
    $("#housesGrid").addEventListener("click", (e) => {
      const saveBtn = e.target.closest("[data-save]");
      if (saveBtn) {
        const id = saveBtn.dataset.save;
        if (state.savedIds.includes(id)) {
          state.savedIds = state.savedIds.filter((x) => x !== id);
          showToast("Removed from shortlist");
        } else {
          state.savedIds.push(id);
          showToast("Saved to shortlist ♥");
        }
        localStorage.setItem("grihosti_saved", JSON.stringify(state.savedIds));
        renderHouses();
        return;
      }
      const inspectBtn = e.target.closest("[data-inspect]");
      if (inspectBtn) {
        openHouseModal(inspectBtn.dataset.inspect);
      }
    });

    // Modal close
    $("#modalCloseBtn").addEventListener("click", () => $("#houseModal").classList.remove("open"));
    $("#houseModal").addEventListener("click", (e) => {
      if (e.target.id === "houseModal") $("#houseModal").classList.remove("open");
    });

    // Roommate sliders
    ["#rangeSleep", "#rangeWork", "#rangeSocial", "#rangeFood", "#rangeTidy"].forEach((id) => {
      $(id).addEventListener("input", renderRoommates);
    });

    // Commons tabs
    $("#commonsTabs").addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      state.activePillar = btn.dataset.pillar;
      $$("#commonsTabs .chip").forEach((c) => c.classList.toggle("active", c === btn));
      renderCommons();
    });

    // Events RSVP
    $("#eventsGrid").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-rsvp]");
      if (!btn) return;
      const id = btn.dataset.rsvp;
      if (state.rsvpIds.includes(id)) {
        state.rsvpIds = state.rsvpIds.filter((x) => x !== id);
      } else {
        state.rsvpIds.push(id);
        showToast("RSVP confirmed! Calendar invite sent.");
      }
      localStorage.setItem("grihosti_rsvp", JSON.stringify(state.rsvpIds));
      renderEvents();
    });

    // Portal tabs
    $("#portalNav").addEventListener("click", (e) => {
      const btn = e.target.closest(".portal-nav-btn");
      if (!btn) return;
      state.activePortalTab = btn.dataset.tab;
      $$("#portalNav .portal-nav-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderPortal();
    });

    // Partner estimator
    $("#partnerHub").addEventListener("change", updatePartnerYield);
    $("#partnerRooms").addEventListener("input", updatePartnerYield);

    // Language, Theme & Logo Palette
    $$(".lang-pill button").forEach((b) => b.addEventListener("click", () => applyLanguage(b.dataset.lang)));
    $("#themeToggle").addEventListener("click", () => applyTheme(state.theme === "light" ? "dark" : "light"));
    $$(".swatch-btn").forEach((b) => b.addEventListener("click", () => applyLogoPalette(b.dataset.palette)));

    // Initial render
    renderHouses();
    renderRoommates();
    renderCommons();
    renderEvents();
    renderSafeguards();
    renderPortal();
    updatePartnerYield();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
