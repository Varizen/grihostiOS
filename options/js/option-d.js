(function () {
  const DATA = window.GRIHOSTI_DATA;
  const I18N = window.GRIHOSTI_I18N;
  let lang = "en";
  let hub = "all";
  const $ = (s) => document.querySelector(s);
  const fmt = (n) => "৳" + Number(n).toLocaleString("en-IN");

  function render() {
    const list = DATA.houses.filter((h) => hub === "all" || h.hub === hub);
    $("#gridD").innerHTML = list
      .map((h) => {
        const name = lang === "bn" ? h.nameBn : h.name;
        const vibe = lang === "bn" ? h.vibeBn : h.vibe;
        return `
        <article class="card-d">
          <img src="${h.image}" alt="${name}" loading="lazy" />
          <div class="card-d-body">
            <div style="font-size:11px;font-weight:700;color:var(--d-clay);text-transform:uppercase;">${h.hub} • ${h.bedsLeft} beds open</div>
            <h3 style="font-family:var(--font-serif);font-size:20px;margin:6px 0;color:var(--d-sage);">${name}</h3>
            <p style="font-size:13px;color:var(--d-muted);margin:0 0 16px;">${vibe}</p>
            <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding-top:14px;border-top:1px solid var(--d-border);">
              <div><strong style="font-size:19px;">${fmt(h.price)}</strong><span style="font-size:12px;color:var(--d-muted);"> /mo</span></div>
              <button type="button" class="btn-d btn-d-sage" data-open="${h.id}">Visit &amp; Reserve</button>
            </div>
          </div>
        </article>`;
      })
      .join("");
  }

  function openModal(id) {
    const h = DATA.houses.find((x) => x.id === id);
    if (!h) return;
    $("#modalDBody").innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <span style="font-size:12px;font-weight:700;color:var(--d-clay);">${h.hub}</span>
        <button type="button" class="btn-d" id="closeD">✕</button>
      </div>
      <h2 style="font-family:var(--font-serif);margin:0 0 6px;color:var(--d-sage);">${h.name}</h2>
      <p style="font-size:13px;color:var(--d-muted);margin:0 0 14px;">${h.harvestPerk}</p>
      <div style="background:var(--d-bg);padding:14px;border-radius:14px;font-size:13px;margin-bottom:16px;">
        <div style="display:flex;justify-content:space-between;margin-bottom:6px;"><span>Base Rent (${h.rooms[0].tier})</span><strong>${fmt(h.rooms[0].price)}</strong></div>
        <div style="display:flex;justify-content:space-between;margin-bottom:6px;"><span>Exact DPDC/WASA/Fiber</span><strong>${fmt(h.utilityCap)}</strong></div>
        <div style="display:flex;justify-content:space-between;font-size:16px;padding-top:8px;border-top:1px dashed var(--d-border);">
          <strong>Monthly All-Inclusive</strong><strong style="color:var(--d-clay);">${fmt(h.rooms[0].price + h.utilityCap)}</strong>
        </div>
      </div>
      <form id="formD" style="display:grid;gap:10px;">
        <input type="text" required placeholder="Your Full Name" style="padding:11px 14px;border-radius:12px;border:1px solid var(--d-border);" />
        <input type="tel" required placeholder="+880 1XXX-XXXXXX" style="padding:11px 14px;border-radius:12px;border:1px solid var(--d-border);" />
        <button type="submit" class="btn-d btn-d-clay">Book Guided Tour / Draft Lease</button>
      </form>`;
    $("#closeD").addEventListener("click", () => $("#modalD").classList.remove("open"));
    $("#formD").addEventListener("submit", (e) => {
      e.preventDefault();
      $("#modalDBody").innerHTML = `
        <div style="text-align:center;padding:20px 0;">
          <div style="font-size:42px;">🏡</div>
          <h2 style="font-family:var(--font-serif);color:var(--d-sage);">Welcome to ${h.hub}!</h2>
          <p style="color:var(--d-muted);font-size:14px;">Reference GRI-D-${Math.floor(1000 + Math.random() * 9000)} confirmed.</p>
          <button type="button" class="btn-d btn-d-sage" onclick="document.getElementById('modalD').classList.remove('open')">Done</button>
        </div>`;
    });
    $("#modalD").classList.add("open");
  }

  document.addEventListener("DOMContentLoaded", () => {
    $("#vibeTabs").addEventListener("click", (e) => {
      const b = e.target.closest(".vibe-tab");
      if (!b) return;
      hub = b.dataset.hub;
      document.querySelectorAll(".vibe-tab").forEach((t) => t.classList.toggle("active", t === b));
      render();
    });
    $("#gridD").addEventListener("click", (e) => {
      const b = e.target.closest("[data-open]");
      if (b) openModal(b.dataset.open);
    });
    $("#modalD").addEventListener("click", (e) => {
      if (e.target.id === "modalD") $("#modalD").classList.remove("open");
    });
    $("#langD").addEventListener("click", () => {
      lang = lang === "en" ? "bn" : "en";
      $("#langD").textContent = lang === "en" ? "বাংলা" : "EN";
      document.documentElement.lang = lang;
      const d = I18N[lang];
      document.querySelectorAll("[data-i18n]").forEach((el) => {
        if (d[el.dataset.i18n]) el.textContent = d[el.dataset.i18n];
      });
      render();
    });
    render();
  });
})();
