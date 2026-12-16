(function () {
  const DATA = window.GRIHOSTI_DATA;
  const I18N = window.GRIHOSTI_I18N;
  let lang = "en";
  const $ = (s) => document.querySelector(s);
  const fmt = (n) => "৳" + Number(n).toLocaleString("en-IN");

  function render() {
    const q = ($("#cmdQuery").value || "").toLowerCase();
    const hub = $("#cmdHub").value;
    const list = DATA.houses.filter(
      (h) =>
        (hub === "all" || h.hub === hub) &&
        (!q || h.name.toLowerCase().includes(q) || h.vibe.toLowerCase().includes(q) || h.hub.toLowerCase().includes(q))
    );

    $("#gridC").innerHTML = list
      .map((h) => {
        const name = lang === "bn" ? h.nameBn : h.name;
        const vibe = lang === "bn" ? h.vibeBn : h.vibe;
        return `
        <article class="card-c">
          <div class="card-c-img">
            <img src="${h.image}" alt="${name}" loading="lazy" />
          </div>
          <div class="card-c-body">
            <div style="display:flex;justify-content:space-between;font-size:11px;font-weight:700;color:var(--c-mint);">
              <span>${h.hub.toUpperCase()}</span><span>ECO ${h.ecoScore}%</span>
            </div>
            <h3 style="margin:6px 0;font-family:var(--font-display);font-size:18px;">${name}</h3>
            <p style="font-size:13px;color:var(--c-muted);margin:0 0 12px;">${vibe}</p>
            <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;">
              ${h.tags.slice(0, 3).map((t) => `<span class="tag-c">${t}</span>`).join("")}
            </div>
            <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding-top:12px;border-top:1px solid var(--c-border);">
              <div><strong style="font-size:18px;color:var(--c-mint);">${fmt(h.price)}</strong><span style="font-size:12px;color:var(--c-muted);"> /mo</span></div>
              <button type="button" class="btn-c btn-c-mint" data-inspect="${h.id}">Connect &amp; Book</button>
            </div>
          </div>
        </article>`;
      })
      .join("");
  }

  function openModal(id) {
    const h = DATA.houses.find((x) => x.id === id);
    if (!h) return;
    $("#modalCBody").innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <span style="color:var(--c-mint);font-size:12px;font-weight:700;">NODE // ${h.hub.toUpperCase()}</span>
        <button type="button" class="btn-c" id="closeC">✕</button>
      </div>
      <h2 style="margin:0 0 6px;font-family:var(--font-display);">${h.name}</h2>
      <p style="color:var(--c-muted);font-size:13px;margin:0 0 14px;">${h.harvestPerk}</p>
      <div style="background:#070B09;border:1px solid var(--c-border);border-radius:12px;padding:14px;margin-bottom:16px;font-size:13px;">
        <div style="display:flex;justify-content:space-between;margin-bottom:6px;"><span>Base Rent (${h.rooms[0].tier})</span><strong>${fmt(h.rooms[0].price)}</strong></div>
        <div style="display:flex;justify-content:space-between;margin-bottom:6px;"><span>Exact DPDC/WASA/1Gbps Fiber</span><strong>${fmt(h.utilityCap)}</strong></div>
        <div style="display:flex;justify-content:space-between;color:var(--c-mint);font-size:16px;padding-top:8px;border-top:1px dashed var(--c-border);">
          <strong>Total Monthly</strong><strong>${fmt(h.rooms[0].price + h.utilityCap)}</strong>
        </div>
      </div>
      <form id="formC" style="display:grid;gap:10px;">
        <input type="text" required placeholder="Resident Name" style="padding:10px 12px;border-radius:10px;border:1px solid var(--c-border);background:#070B09;color:#fff;" />
        <input type="tel" required placeholder="+880 1XXX-XXXXXX" style="padding:10px 12px;border-radius:10px;border:1px solid var(--c-border);background:#070B09;color:#fff;" />
        <button type="submit" class="btn-c btn-c-mint">Issue SHA-256 Lease Preview</button>
      </form>`;
    $("#closeC").addEventListener("click", () => $("#modalC").classList.remove("open"));
    $("#formC").addEventListener("submit", (e) => {
      e.preventDefault();
      $("#modalCBody").innerHTML = `
        <div style="text-align:center;padding:20px 0;">
          <div style="font-size:40px;">⚡</div>
          <h2 style="color:var(--c-mint);">Lease Hash Generated</h2>
          <p style="color:var(--c-muted);font-size:13px;">Reference GRI-C-${Math.floor(1000 + Math.random() * 9000)} • 100% Statutory Compliant.</p>
          <button type="button" class="btn-c btn-c-mint" onclick="document.getElementById('modalC').classList.remove('open')">Done</button>
        </div>`;
    });
    $("#modalC").classList.add("open");
  }

  document.addEventListener("DOMContentLoaded", () => {
    $("#cmdQuery").addEventListener("input", render);
    $("#cmdHub").addEventListener("change", render);
    $("#gridC").addEventListener("click", (e) => {
      const b = e.target.closest("[data-inspect]");
      if (b) openModal(b.dataset.inspect);
    });
    $("#modalC").addEventListener("click", (e) => {
      if (e.target.id === "modalC") $("#modalC").classList.remove("open");
    });
    $("#langC").addEventListener("click", () => {
      lang = lang === "en" ? "bn" : "en";
      $("#langC").textContent = lang === "en" ? "বাংলা" : "EN";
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
