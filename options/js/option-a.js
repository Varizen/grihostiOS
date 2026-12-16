(function () {
  const DATA = window.GRIHOSTI_DATA;
  const I18N = window.GRIHOSTI_I18N;
  let lang = "en";
  let hub = "all";
  let type = "all";
  let maxBudget = 999999;

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const fmt = (n) => "৳" + Number(n).toLocaleString("en-IN");

  function render() {
    const list = DATA.houses.filter(
      (h) => (hub === "all" || h.hub === hub) && (type === "all" || h.type === type) && h.price <= maxBudget
    );

    $("#cardsA").innerHTML = list
      .map((h) => {
        const name = lang === "bn" ? h.nameBn : h.name;
        const vibe = lang === "bn" ? h.vibeBn : h.vibe;
        return `
        <article class="card-a">
          <div class="card-a-img">
            <img src="${h.image}" alt="${name}" loading="lazy" />
          </div>
          <div class="card-a-body">
            <div style="display:flex;justify-content:space-between;font-size:11px;font-weight:700;color:var(--a-emerald-dark);text-transform:uppercase;">
              <span>${h.hub}</span><span>Eco ${h.ecoScore}/100</span>
            </div>
            <h3 style="margin:6px 0;font-size:17px;font-family:var(--font-display);">${name}</h3>
            <p style="font-size:13px;color:var(--a-muted);margin:0 0 14px;">${vibe}</p>
            <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding-top:12px;border-top:1px solid var(--a-border);">
              <div><strong style="font-size:18px;">${fmt(h.price)}</strong><span style="font-size:12px;color:var(--a-muted);"> /mo</span></div>
              <button type="button" class="btn-a btn-a-dark" data-open="${h.id}">Inspect</button>
            </div>
          </div>
        </article>`;
      })
      .join("");

    const map = $("#mapA");
    map.querySelectorAll(".pin-a").forEach((p) => p.remove());
    list.forEach((h) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "pin-a";
      btn.style.left = h.mapPos.x + "%";
      btn.style.top = h.mapPos.y + "%";
      btn.textContent = `${h.hub} • ${fmt(h.price)}`;
      btn.addEventListener("click", () => openDrawer(h.id));
      map.appendChild(btn);
    });
  }

  function openDrawer(id) {
    const h = DATA.houses.find((x) => x.id === id);
    if (!h) return;
    let tierIdx = 0;
    let months = 6;

    function draw() {
      const r = h.rooms[tierIdx];
      const disc = months >= 12 ? 0.08 : months >= 6 ? 0.04 : 0;
      const rent = Math.round(r.price * (1 - disc));
      const total = rent + h.utilityCap;
      $("#drawerBody").innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;">
          <span style="font-size:12px;font-weight:800;color:var(--a-emerald-dark);text-transform:uppercase;">${h.hub} • Verified</span>
          <button type="button" class="btn-a btn-a-ghost" id="closeDrawer">Close ✕</button>
        </div>
        <img src="${h.image}" alt="${h.name}" style="width:100%;border-radius:16px;aspect-ratio:16/10;object-fit:cover;margin-bottom:14px;" />
        <h2 style="margin:0 0 6px;font-family:var(--font-display);">${h.name}</h2>
        <p style="color:var(--a-muted);font-size:14px;margin:0 0 18px;">${h.vibe}</p>

        <div style="background:var(--a-bg);padding:16px;border-radius:16px;margin-bottom:18px;">
          <label style="display:block;font-size:12px;font-weight:700;margin-bottom:6px;">Room Tier</label>
          <select id="dTier" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--a-border);margin-bottom:12px;">
            ${h.rooms.map((rm, i) => `<option value="${i}" ${i === tierIdx ? "selected" : ""}>${rm.tier} (${rm.sqft} sq.ft) — ${fmt(rm.price)}</option>`).join("")}
          </select>
          <label style="display:block;font-size:12px;font-weight:700;margin-bottom:6px;">Duration</label>
          <select id="dMonths" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--a-border);margin-bottom:14px;">
            <option value="1" ${months === 1 ? "selected" : ""}>1 Month</option>
            <option value="6" ${months === 6 ? "selected" : ""}>6 Months (4% Off)</option>
            <option value="12" ${months === 12 ? "selected" : ""}>12 Months (8% Off)</option>
          </select>
          <div style="display:flex;justify-content:space-between;font-size:14px;margin-bottom:6px;"><span>Base Rent</span><strong>${fmt(rent)}</strong></div>
          <div style="display:flex;justify-content:space-between;font-size:14px;margin-bottom:6px;"><span>Exact DPDC/WASA/Fiber</span><strong>${fmt(h.utilityCap)}</strong></div>
          <div style="display:flex;justify-content:space-between;font-size:18px;padding-top:10px;border-top:1px solid var(--a-border);">
            <strong>Monthly Total</strong><strong style="color:var(--a-emerald-dark);">${fmt(total)}</strong>
          </div>
        </div>

        <form id="dForm" style="display:grid;gap:10px;">
          <input type="text" required placeholder="Full Name" style="padding:11px 14px;border-radius:12px;border:1px solid var(--a-border);" />
          <input type="tel" required placeholder="+880 1XXX-XXXXXX" style="padding:11px 14px;border-radius:12px;border:1px solid var(--a-border);" />
          <button type="submit" class="btn-a btn-a-emerald" style="width:100%;padding:13px;">Confirm Instant Booking / Tour</button>
        </form>`;

      $("#closeDrawer").addEventListener("click", () => $("#drawer").classList.remove("open"));
      $("#dTier").addEventListener("change", (e) => { tierIdx = Number(e.target.value); draw(); });
      $("#dMonths").addEventListener("change", (e) => { months = Number(e.target.value); draw(); });
      $("#dForm").addEventListener("submit", (e) => {
        e.preventDefault();
        const ref = "GRI-A-" + Math.floor(1000 + Math.random() * 9000);
        $("#drawerBody").innerHTML = `
          <div style="text-align:center;padding:40px 12px;">
            <div style="font-size:48px;">🌿</div>
            <h2>Booking Drafted (${ref})</h2>
            <p style="color:var(--a-muted);">Your digital lease for ${h.name} (${r.tier}) at ${fmt(total)}/mo is ready.</p>
            <button type="button" class="btn-a btn-a-dark" onclick="document.getElementById('drawer').classList.remove('open')">Done</button>
          </div>`;
      });
    }
    draw();
    $("#drawer").classList.add("open");
  }

  document.addEventListener("DOMContentLoaded", () => {
    $("#cardsA").addEventListener("click", (e) => {
      const b = e.target.closest("[data-open]");
      if (b) openDrawer(b.dataset.open);
    });
    $("#drawer").addEventListener("click", (e) => {
      if (e.target.id === "drawer") $("#drawer").classList.remove("open");
    });
    $("#searchA").addEventListener("submit", (e) => {
      e.preventDefault();
      hub = $("#hubA").value;
      type = $("#typeA").value;
      maxBudget = Number($("#budgetA").value);
      render();
      $("#exploreA").scrollIntoView({ behavior: "smooth" });
    });
    $("#langBtnA").addEventListener("click", () => {
      lang = lang === "en" ? "bn" : "en";
      $("#langBtnA").textContent = lang === "en" ? "বাংলা" : "EN";
      document.documentElement.lang = lang;
      const d = I18N[lang];
      $$("[data-i18n]").forEach((el) => {
        if (d[el.dataset.i18n]) el.textContent = d[el.dataset.i18n];
      });
      render();
    });
    render();
  });
})();
