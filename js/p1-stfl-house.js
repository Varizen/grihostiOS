/* ==========================================================================
   গৃহস্থী ওএস P1 — SohaelTasneem Foundation House (173 East Ullon Rd) Room Map, Money Flow & Tenant Desk
   ========================================================================== */
(function () {
  const ROOMS = [
    { no: "01", side: "left", row: 1, person: "Ratan", cls: "t-free", badge: "NO RENT", amount: "− Tk 1,895", sub: "gwd −1,895 → net shown 5,105", flow: "↘ house-side bill/value", defaultRent: 0, note: "Source shows Ratan with gwd −1,895 and a 5,105 line. Actual box: (1,895)." },
    { no: "02", side: "right", row: 1, person: "Tenant2", cls: "t-vac", badge: "VACANT", amount: "Tk 0", sub: "Nominal rent 7,000; no rent collected", flow: "↘ 7,000 not collected", defaultRent: 7000, note: "Marked vacant / no rent collected (nominal 7,000)." },
    { no: "03", side: "left", row: 2, person: "Chhoton", cls: "t-free", badge: "NO RENT", amount: "− Tk 1,895", sub: "gwd −1,895 → net shown 5,105", flow: "↘ house-side bill/value", defaultRent: 0, note: "Mirrors Room 01: gwd −1,895 and net shown 5,105." },
    { no: "04", side: "right", row: 2, person: "Tenant3", cls: "t-cash", badge: "CASH / ACTUAL", amount: "+ Tk 5,105", sub: "gwd −1,895 → to be 5,105 → actual 5,105", flow: "↗ money into house", defaultRent: 5105, note: "Named beside source note 'r5, r4, r6' for actual cash collected." },
    { no: "05", side: "left", row: 3, person: "Tenant1", cls: "t-cash", badge: "CASH / ACTUAL", amount: "+ Tk 5,105", sub: "gwd −1,895 → to be 5,105 → actual 5,105", flow: "↗ money into house", defaultRent: 5105, note: "Named beside source note 'r5, r4, r6' for actual cash collected." },
    { no: "06", side: "right", row: 3, person: "Dulal", cls: "t-dulal", badge: "3-ROOM LINE", amount: "Tk 5,105", sub: "gwd −1,895; shown in r5,r4,r6 actual grouping", flow: "↔ Dulal-related line", defaultRent: 5105, note: "Dulal arrangement (nearby source: Dulal salary panel 3 / −21,000 / −5,685 / adj. −28,000)." },
    { no: "07", side: "left", row: 4, person: "Jebon", cls: "t-salary", badge: "SALARY", amount: "Tk 6,250", sub: "7,000 − gwd 750 → 6,250; actual 0", flow: "→ actual 0", defaultRent: 0, note: "Source shows 7,000 − 750 = 6,250 and actual 0." },
    { no: "08", side: "right", row: 4, person: "Jebon", cls: "t-salary", badge: "SALARY", amount: "Tk 5,105", sub: "gwd −1,895 → 5,105; actual 0", flow: "→ actual 0", defaultRent: 0, note: "Source shows gwd −1,895, 5,105 and actual 0." }
  ];

  const RULES = [
    ["01", "Identity first", "Every occupied room must have signatory name + National ID or mobile recorded."],
    ["02", "Agreement before occupancy", "Download room agreement, obtain physical signatures, then upload signed copy."],
    ["03", "Rent receipt", "Generated from the room's mini statement matching current management record."],
    ["04", "Complaints with evidence", "Include a short description and photo/PDF evidence file."],
    ["05", "Mini statement", "Update Due, Credit, and Net whenever rent or adjustments change."],
    ["06", "Room-specific records", "Documents & notifications are tagged to room number and signatory identity."],
    ["07", "Notification trail", "Every agreement, upload, receipt, or complaint logs an internal audit event."],
    ["08", "Landlord email", "Configure landlord email to prepare ready-to-send email notifications."]
  ];

  let selectedRoom = "04";
  const deskState = JSON.parse(localStorage.getItem("stflTenantDesk") || "{}");
  const notifLog = JSON.parse(localStorage.getItem("stflNotificationLog") || "[]");

  function getRoomState(no) {
    const r = ROOMS.find((x) => x.no === no) || ROOMS[0];
    deskState[no] = Object.assign(
      { signatory: r.person, nid: "", mobile: "", due: r.defaultRent, credit: 0, receipt: r.defaultRent, agreement: "", complaint: "", complaintText: "" },
      deskState[no] || {}
    );
    return deskState[no];
  }

  function saveDesk() {
    localStorage.setItem("stflTenantDesk", JSON.stringify(deskState));
  }

  function logEvent(roomNo, action, fileName = "") {
    const st = getRoomState(roomNo);
    const ev = {
      time: new Date().toISOString(),
      room: roomNo,
      action,
      fileName,
      signatory: st.signatory,
      due: Number(st.due || 0),
      net: Number(st.due || 0) - Number(st.credit || 0)
    };
    notifLog.unshift(ev);
    if (notifLog.length > 50) notifLog.pop();
    localStorage.setItem("stflNotificationLog", JSON.stringify(notifLog));
    renderLog();

    const email = (localStorage.getItem("stflLandlordEmail") || "").trim();
    const auto = document.getElementById("stflAutoEmail")?.checked;
    if (email && auto) {
      const subject = `SohaelTasneem Foundation House — Room ${roomNo} — ${action}`;
      const body = `Room: ${roomNo}\nAction: ${action}\nSignatory: ${st.signatory}\nDue: Tk ${ev.due}\nNet: Tk ${ev.net}\nDocument: ${fileName || "N/A"}`;
      try {
        window.location.href = `mailto:${encodeURIComponent(email)}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      } catch (e) {}
    }
  }

  function downloadDoc(roomNo, type) {
    const st = getRoomState(roomNo);
    const isAgr = type === "agreement";
    const title = isAgr ? `Rental Agreement — Room ${roomNo}` : `Current Rent Receipt — Room ${roomNo}`;
    const amt = isAgr ? Number(st.due || 0) : Number(st.receipt || st.due || 0);
    const html = `<!doctype html><html><head><meta charset="utf-8"><title>${title}</title><style>body{font-family:Arial,sans-serif;max-width:740px;margin:40px auto;color:#172E2A}h1{color:#123C36}table{width:100%;border-collapse:collapse}td{padding:9px;border-bottom:1px solid #ddd}</style></head><body><h1>STFL House · গৃহস্থী ওএস</h1><p>173 East Ullon Road, West Rampura, Dhaka 1219</p><h2>${title}</h2><table><tr><td>Room</td><td>${roomNo}</td></tr><tr><td>Signatory</td><td>${st.signatory}</td></tr><tr><td>National ID</td><td>${st.nid}</td></tr><tr><td>Mobile</td><td>${st.mobile}</td></tr><tr><td>Amount</td><td>Tk ${amt.toLocaleString()}</td></tr><tr><td>Generated</td><td>${new Date().toLocaleString()}</td></tr></table></body></html>`;
    const blob = new Blob([html], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `SohaelTasneemFoundation_Room_${roomNo}_${isAgr ? "Agreement" : "Receipt"}.html`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    logEvent(roomNo, isAgr ? "Rental agreement downloaded" : "Current rent receipt downloaded", a.download);
  }

  function uploadDoc(roomNo, type) {
    const inp = document.createElement("input");
    inp.type = "file";
    inp.accept = type === "agreement" ? ".pdf,.jpg,.jpeg,.png,.webp" : "image/*,.pdf";
    inp.onchange = () => {
      const f = inp.files && inp.files[0];
      if (!f) return;
      const st = getRoomState(roomNo);
      st[type === "agreement" ? "agreement" : "complaint"] = f.name;
      saveDesk();
      renderDetail();
      logEvent(roomNo, type === "agreement" ? "Signed agreement uploaded" : "Complaint/photo uploaded", f.name);
    };
    inp.click();
  }

  function renderCorridor() {
    const box = document.getElementById("stflCorridor");
    if (!box) return;
    box.innerHTML =
      `<div class="corridor-label">CORRIDOR</div>` +
      ROOMS.map(
        (r) => `
      <div class="stfl-room ${r.cls} ${r.side} ${r.no === selectedRoom ? "selected" : ""}" style="grid-row:${r.row};" data-stfl-room="${r.no}">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
          <span><strong style="font-size:15px;">${r.no}</strong> <small style="color:var(--muted);">${r.person}</small></span>
          <span class="stfl-badge">${r.badge}</span>
        </div>
        <div style="font-size:18px;font-weight:800;margin:6px 0 2px;">${r.amount}</div>
        <div style="font-size:11px;color:var(--muted);">${r.sub}</div>
        <div style="font-size:10px;font-weight:700;margin-top:4px;">${r.flow}</div>
      </div>`
      ).join("");
  }

  function renderDetail() {
    const r = ROOMS.find((x) => x.no === selectedRoom) || ROOMS[0];
    const st = getRoomState(r.no);
    const net = Number(st.due || 0) - Number(st.credit || 0);
    const el = document.getElementById("stflDetail");
    if (!el) return;

    el.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="stfl-badge">${r.badge}</span>
        <small style="color:var(--muted);">Room ${r.no} · ${r.person}</small>
      </div>
      <h3 style="margin:8px 0 2px;font-family:var(--font-display);">Room ${r.no} — ${st.signatory || r.person}</h3>
      <div style="font-size:24px;font-weight:800;color:var(--green);margin-bottom:6px;">${r.amount}</div>
      <div style="font-size:12px;background:var(--amber-soft);padding:8px 10px;border-radius:8px;color:#92400E;margin-bottom:10px;">
        ${r.note}
      </div>

      <strong style="font-size:11px;text-transform:uppercase;letter-spacing:0.04em;">Tenant Desk · Identity &amp; Documents</strong>
      <div class="desk-inputs">
        <input id="dkName" placeholder="Signatory name" value="${st.signatory}" />
        <input id="dkNid" placeholder="National ID" value="${st.nid}" />
        <input id="dkMob" placeholder="Mobile phone" value="${st.mobile}" />
      </div>
      <input id="dkComp" placeholder="Complaint / note (optional)" value="${st.complaintText || ""}" style="width:100%;padding:7px 10px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font-size:12px;margin-bottom:8px;" />

      <div class="desk-actions">
        <button type="button" class="desk-btn" id="dkAgrDown">📄 Download Agreement</button>
        <button type="button" class="desk-btn" id="dkAgrUp">⬆ Upload Signed Agreement</button>
        <button type="button" class="desk-btn" id="dkRecDown">🧾 Download Rent Receipt</button>
        <button type="button" class="desk-btn" id="dkCompUp">📷 Complaint / Photo</button>
      </div>

      <div class="desk-stmt">
        <div><label>Due (Tk)</label><input id="dkDue" type="number" value="${Number(st.due || 0)}" /></div>
        <div><label>Credit (Tk)</label><input id="dkCred" type="number" value="${Number(st.credit || 0)}" /></div>
        <div><label>Receipt (Tk)</label><input id="dkRec" type="number" value="${Number(st.receipt || 0)}" /></div>
      </div>

      <div style="margin-top:10px;padding:8px 10px;border-radius:10px;background:var(--elevated);font-size:12px;">
        <strong>Net: Tk ${net.toLocaleString()}</strong> · Agreement: ${st.agreement || "not uploaded"} · Complaint: ${st.complaint || "none"}
      </div>
    `;

    document.getElementById("dkName").oninput = (e) => { st.signatory = e.target.value; saveDesk(); };
    document.getElementById("dkNid").oninput = (e) => { st.nid = e.target.value; saveDesk(); };
    document.getElementById("dkMob").oninput = (e) => { st.mobile = e.target.value; saveDesk(); };
    document.getElementById("dkComp").oninput = (e) => { st.complaintText = e.target.value; saveDesk(); };
    document.getElementById("dkDue").oninput = (e) => { st.due = Number(e.target.value || 0); saveDesk(); renderDetail(); };
    document.getElementById("dkCred").oninput = (e) => { st.credit = Number(e.target.value || 0); saveDesk(); renderDetail(); };
    document.getElementById("dkRec").oninput = (e) => { st.receipt = Number(e.target.value || 0); saveDesk(); };
    document.getElementById("dkAgrDown").onclick = () => downloadDoc(r.no, "agreement");
    document.getElementById("dkAgrUp").onclick = () => uploadDoc(r.no, "agreement");
    document.getElementById("dkRecDown").onclick = () => downloadDoc(r.no, "receipt");
    document.getElementById("dkCompUp").onclick = () => uploadDoc(r.no, "complaint");
  }

  function renderLog() {
    const el = document.getElementById("stflNotifLog");
    if (!el) return;
    el.innerHTML = notifLog.length
      ? notifLog
          .map(
            (x) =>
              `<div class="stfl-log-row"><strong>Room ${x.room} · ${x.action}</strong><div style="color:var(--muted);font-size:11px;">${new Date(x.time).toLocaleString()} · ${x.signatory || "N/A"} · Net Tk ${Number(x.net || 0).toLocaleString()}</div></div>`
          )
          .join("")
      : `<div class="stfl-log-row" style="color:var(--muted);">No room desk actions recorded yet.</div>`;
  }

  function renderRules() {
    const el = document.getElementById("stflRulesList");
    if (!el) return;
    el.innerHTML = RULES.map(
      (r) =>
        `<div style="padding:10px 12px;border:1px solid var(--border);border-radius:12px;background:var(--bg);font-size:12px;">
          <strong style="color:var(--green);">${r[0]} · ${r[1]}</strong>
          <div style="color:var(--muted);margin-top:2px;">${r[2]}</div>
        </div>`
    ).join("");
  }

  /* ------------------------------------------------------------------
     Role orchestration — one registry drives every dropdown, every
     validation rule and every unlock decision. See P1_DATA.roles.
     ------------------------------------------------------------------ */
  const ROLES = (window.P1_DATA && window.P1_DATA.roles) || {};
  const roleMeta = (key) => ROLES[key] || null;
  const isInternal = (key) => roleMeta(key)?.tier === "internal";
  const isExternal = (key) => roleMeta(key)?.tier === "external";

  function updateAuthUI() {
    const authed = sessionStorage.getItem("stflAuthed") === "1";
    const role = sessionStorage.getItem("stflRole") || "";
    const meta = roleMeta(role);
    const sec = document.getElementById("stfl-house");
    const headerBtn = document.getElementById("headerLoginBtn");
    const footBtn = document.getElementById("footerSignInBtn");
    const status = document.getElementById("accountStatusText");
    const bn = document.documentElement.lang === "bn";

    if (sec) sec.classList.toggle("unlocked", authed);

    const signedInLabel = (bn ? "লগআউট (" : "Logout (") + role.toUpperCase() + ")";
    const signInLabel = bn ? "প্রবেশ" : "Login";
    if (headerBtn) headerBtn.textContent = authed ? signedInLabel : signInLabel;
    if (footBtn) {
      const label = authed ? signedInLabel : (bn ? "সাইন ইন" : "Sign In");
      if (footBtn.querySelector("svg")) {
        /* icon chip — keep the glyph, update the accessible label only */
        footBtn.setAttribute("aria-label", label);
        footBtn.setAttribute("title", label);
      } else {
        footBtn.textContent = authed ? signedInLabel : (bn ? "সাইন ইন →" : "Sign In →");
      }
    }

    if (status) {
      if (authed) {
        if (role === "admin" || sessionStorage.getItem("stflAdminAuthority") === "absolute") {
          status.textContent = bn
            ? "ADMIN (সর্বোচ্চ কর্তৃপক্ষ) হিসেবে প্রবেশ করেছেন — সমস্ত সুরক্ষিত তথ্য, ঘরচিত্র ও কন্ট্রোল প্যানেল সম্পূর্ণ উন্মুক্ত।"
            : "Signed in as ADMIN with Absolute Authority — all secured sections, room maps & controls unlocked.";
        } else {
          status.textContent = bn
            ? `${role.toUpperCase()} হিসেবে প্রবেশ করেছেন — ঘরচিত্র ও ভাড়াটে ডেস্ক খুলে গেছে।`
            : `Signed in as ${role.toUpperCase()} — Room Map & Tenant Desk unlocked.`;
        }
      } else {
        status.textContent = bn
          ? "আপনার ভাড়াটে তথ্য, চুক্তি, ইউটিলিটি লেজার ও ভাড়ার রসিদ দেখতে প্রবেশ করুন।"
          : "Sign in to manage your tenancy, agreements, utility ledger and rent receipts.";
      }
    }
  }

  /* ------------------------------------------------------------------
     Registration lives on account.html — nothing to wire here.
     ------------------------------------------------------------------ */

  /* ------------------------------------------------------------------
     Account entry — the public page carries no account forms. Both the
     header button and the footer tile button navigate to account.html.
     Signing out happens in place.
     ------------------------------------------------------------------ */
  function initLogin() {
    ["headerLoginBtn", "footerSignInBtn"].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener("click", (e) => {
        /* the footer control is a link to account.html — stop the default
           so the logout branch stays in place */
        if (el.tagName === "A") e.preventDefault();
        if (sessionStorage.getItem("stflAuthed") === "1") {
          sessionStorage.removeItem("stflAuthed");
          sessionStorage.removeItem("stflRole");
          sessionStorage.removeItem("stflScope");
          updateAuthUI();
          return;
        }
        location.href = "account.html";
      });
    });
  }

  /* ------------------------------------------------------------------
     "Coming soon" flash for placeholder footer chips (iOS app store).
     Exposed globally because the chip is an inline onclick anchor.
     ------------------------------------------------------------------ */
  let fsToastEl = null;
  let fsToastTimer = null;

  window.showComingSoon = function (e) {
    if (e && e.preventDefault) e.preventDefault();
    const bn = document.documentElement.lang === "bn";
    const msg = e && e.currentTarget && e.currentTarget.dataset.msg
      ? e.currentTarget.dataset.msg
      : bn
        ? "আইওএস অ্যাপ — শীঘ্রই আসছে"
        : "iOS app — coming soon";

    if (!fsToastEl) {
      fsToastEl = document.createElement("div");
      fsToastEl.className = "fs-toast";
      fsToastEl.setAttribute("role", "status");
      fsToastEl.setAttribute("aria-live", "polite");
      document.body.appendChild(fsToastEl);
    }

    fsToastEl.textContent = msg;
    /* restart the flash even on rapid repeat clicks */
    fsToastEl.classList.remove("is-on");
    void fsToastEl.offsetWidth;
    fsToastEl.classList.add("is-on");

    clearTimeout(fsToastTimer);
    fsToastTimer = setTimeout(() => fsToastEl.classList.remove("is-on"), 2600);
    return false;
  };

  document.addEventListener("DOMContentLoaded", () => {
    initLogin();
    updateAuthUI();

    const corr = document.getElementById("stflCorridor");
    if (corr) {
      corr.addEventListener("click", (e) => {
        const rm = e.target.closest("[data-stfl-room]");
        if (!rm) return;
        selectedRoom = rm.dataset.stflRoom;
        renderCorridor();
        renderDetail();
      });
    }
    const emailInp = document.getElementById("stflLandlordEmail");
    if (emailInp) emailInp.value = localStorage.getItem("stflLandlordEmail") || "";
    const saveBtn = document.getElementById("stflSaveEmail");
    if (saveBtn) {
      saveBtn.onclick = () => {
        localStorage.setItem("stflLandlordEmail", (emailInp.value || "").trim());
        document.getElementById("stflEmailSaved").textContent = "Saved ✓";
        setTimeout(() => (document.getElementById("stflEmailSaved").textContent = ""), 1500);
      };
    }
    const clrBtn = document.getElementById("stflClearLog");
    if (clrBtn) {
      clrBtn.onclick = () => {
        notifLog.length = 0;
        localStorage.setItem("stflNotificationLog", "[]");
        renderLog();
      };
    }

    updateAuthUI();
    renderCorridor();
    renderDetail();
    renderLog();
    renderRules();
  });
})();
