/* ==========================================================================
   Account Center — sign-in / registration page logic
   Shares the role registry (P1_DATA.roles) and the stflUsers store with the
   public site and the intranet.
   ========================================================================== */
(function () {
  "use strict";

  const D = window.P1_DATA || {};
  const ROLES = D.roles || {};
  const roleMeta = (k) => ROLES[k] || null;
  const isInternal = (k) => roleMeta(k)?.tier === "internal";
  const isExternal = (k) => roleMeta(k)?.tier === "external";

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));

  let lang = localStorage.getItem("p1_lang") || "bn";

  /* ------------------------------------------------------------------
     Language
     ------------------------------------------------------------------ */
  function applyLang(next) {
    lang = next;
    localStorage.setItem("p1_lang", lang);
    document.documentElement.lang = lang;
    const dict = (D.i18n && D.i18n[lang]) || {};

    $$("[data-i18n]").forEach((el) => {
      const k = el.dataset.i18n;
      if (dict[k]) el.textContent = dict[k];
    });
    $$("[data-i18n-ph]").forEach((el) => {
      const k = el.dataset.i18nPh;
      if (dict[k]) el.setAttribute("placeholder", dict[k]);
    });

    const btn = $("#langBtn");
    if (btn) btn.textContent = lang === "bn" ? "EN" : "বাংলা";
  }

  /* ------------------------------------------------------------------
     Theme
     ------------------------------------------------------------------ */
  function applyTheme(next) {
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("p1_theme", next);
    const btn = $("#themeBtn");
    if (btn) btn.textContent = next === "dark" ? "☀" : "☾";
    const logo = $("#mainLogoImg");
    if (logo) {
      // The primary horizontal logo is full-colour artwork, so it ships a
      // dark-mode twin instead of being flattened by a CSS filter.
      const src = logo.getAttribute("src") || "";
      if (src.indexOf("grihostiOS-primary-horizontal") !== -1) {
        logo.classList.remove("logo-aware");
        logo.dataset.tint = "";
        logo.src = next === "dark"
          ? "assets/brand/grihostiOS-primary-horizontal-dark.png"
          : "assets/brand/grihostiOS-primary-horizontal.png";
      } else {
        logo.dataset.tint = next === "dark" ? "light" : "dark";
      }
    }
  }

  /* The eight colour standards live in p1-app.js on the home page; this page
     only needs to honour the saved choice so the two surfaces stay in step. */
  const PALETTES = [
    "plum-forest", "emerald-cobalt", "terracotta-sage", "obsidian-gold",
    "cobalt-amber", "magenta-teal", "high-contrast", "sepia-read"
  ];
  function applyPalette(saved) {
    const pal = PALETTES.includes(saved) ? saved : "plum-forest";
    document.documentElement.setAttribute("data-palette", pal);
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    // sepia is a warm-paper reading theme: it only exists on a light ground
    if (pal === "sepia-read" && isDark) document.documentElement.setAttribute("data-theme", "light");
  }

  /* ------------------------------------------------------------------
     Tabs
     ------------------------------------------------------------------ */
  function setTab(name) {
    $$(".acct-tab").forEach((t) => {
      const on = t.dataset.acctTab === name;
      t.classList.toggle("active", on);
      t.setAttribute("aria-selected", on ? "true" : "false");
    });
    $$(".acct-panel").forEach((p) => {
      p.classList.toggle("active", p.dataset.acctPanel === name);
    });
    // keep the URL shareable
    const url = new URL(location.href);
    url.searchParams.set("tab", name);
    history.replaceState(null, "", url);
    const first = document.querySelector(`.acct-panel[data-acct-panel="${name}"] input, .acct-panel[data-acct-panel="${name}"] select`);
    if (first) setTimeout(() => first.focus(), 60);
  }

  /* ------------------------------------------------------------------
     Sign in
     ------------------------------------------------------------------ */
  function initSignIn() {
    const form = $("#loginForm");
    if (!form) return;

    const roleSelect = $("#loginRole");
    const idLabel = $("#loginIdLabel");
    const pinLabel = $("#loginPinLabel");
    const mobileInput = $("#loginMobile");
    const pinInput = $("#loginPin");

    const updateFieldsForRole = () => {
      const bn = lang === "bn";
      const isAdm = roleSelect?.value === "admin";
      if (idLabel) {
        idLabel.textContent = isAdm ? (bn ? "অ্যাডমিন আইডি" : "Admin ID") : (bn ? "মোবাইল নম্বর" : "Mobile Number");
      }
      if (pinLabel) {
        pinLabel.textContent = isAdm ? (bn ? "পাসওয়ার্ড" : "Password") : (bn ? "পিন / ওটিপি" : "PIN / OTP");
      }
      if (mobileInput) {
        mobileInput.placeholder = isAdm ? (bn ? "আইডি লিখুন (admin)" : "Enter ID (admin)") : "+880 1XXX-XXXXXX";
      }
      if (pinInput) {
        pinInput.placeholder = isAdm ? (bn ? "পাসওয়ার্ড লিখুন" : "Enter password") : "••••";
        if (isAdm) {
          pinInput.removeAttribute("maxlength");
          pinInput.removeAttribute("inputmode");
        } else {
          pinInput.setAttribute("maxlength", "4");
          pinInput.setAttribute("inputmode", "numeric");
        }
      }
    };

    if (roleSelect) {
      roleSelect.addEventListener("change", updateFieldsForRole);
    }
    if (mobileInput) {
      mobileInput.addEventListener("input", () => {
        if (mobileInput.value.trim().toLowerCase() === "admin") {
          if (roleSelect && roleSelect.value !== "admin") {
            roleSelect.value = "admin";
          }
          updateFieldsForRole();
        }
      });
    }

    form.onsubmit = (e) => {
      e.preventDefault();
      const bn = lang === "bn";
      const msg = $("#loginMsg");
      const say = (text, kind) => {
        if (!msg) return;
        msg.textContent = text;
        msg.className = "reg-msg " + (kind === "ok" ? "is-ok" : "is-error");
      };

      const role = $("#loginRole")?.value || "";
      const mobile = ($("#loginMobile")?.value || "").trim();
      const pin = $("#loginPin")?.value || "";

      // Designated Admin Authority Check:
      // Works if role is "admin", OR mobile/id is "admin", OR password is "Satu332211"
      const isAdminAttempt =
        role === "admin" ||
        mobile.toLowerCase() === "admin" ||
        pin === "Satu332211";

      if (isAdminAttempt) {
        const idMatches = mobile.toLowerCase() === "admin" || role === "admin";
        if (idMatches && pin === "Satu332211") {
          sessionStorage.setItem("stflAuthed", "1");
          sessionStorage.setItem("stflRole", "admin");
          sessionStorage.setItem("stflScope", "admin");
          sessionStorage.setItem("stflAdminAuthority", "absolute");
          say(bn ? "পূর্ণ ক্ষমতাপ্রাপ্ত অ্যাডমিন প্রবেশ সফল ✓ সাইটে ফিরে যাচ্ছে…" : "Admin absolute authority granted ✓ Returning to site…", "ok");
          setTimeout(() => { location.href = "index.html#stfl-house"; }, 700);
          return;
        } else {
          return say(bn ? "ভুল অ্যাডমিন আইডি বা পাসওয়ার্ড।" : "Invalid admin ID or password.", "err");
        }
      }

      if (!role) return say(bn ? "আপনার ভূমিকা বেছে নিন।" : "Please select your role.", "err");

      if (!/^\+?[0-9\s-]{10,}$/.test(mobile))
        return say(bn ? "সঠিক মোবাইল নম্বর দিন।" : "Enter a valid mobile number.", "err");
      if (!/^\d{4}$/.test(pin))
        return say(bn ? "পিন ৪ ডিজিটের হতে হবে।" : "PIN must be exactly 4 digits.", "err");

      const meta = roleMeta(role);
      if (!meta || meta.tier !== "external")
        return say(bn ? "এই ভূমিকা দিয়ে এখানে প্রবেশ করা যায় না।" : "This role cannot sign in here.", "err");

      let approved = false;
      try {
        const users = JSON.parse(localStorage.getItem("stflUsers") || "[]");
        approved = users.some((u) => u.role === role && u.status === "approved");
      } catch (_) { /* no store */ }

      if (!approved) {
        return say(
          bn
            ? "এই হিসাব এখনো অনুমোদিত হয়নি — নিবন্ধন জমা দিন, প্রশাসকের অনুমোদনের পর প্রবেশ করতে পারবেন।"
            : "This account is not approved yet — submit a registration; you can sign in once an administrator approves it.",
          "err"
        );
      }

      sessionStorage.setItem("stflAuthed", "1");
      sessionStorage.setItem("stflRole", role);
      sessionStorage.setItem("stflScope", meta.scope);
      say(bn ? "প্রবেশ সফল ✓ সাইটে ফিরে যাচ্ছে…" : "Signed in ✓ Returning to the site…", "ok");
      setTimeout(() => { location.href = "index.html#stfl-house"; }, 700);
    };
  }

  /* ------------------------------------------------------------------
     Registration
     ------------------------------------------------------------------ */
  function initRegister() {
    const form = $("#registerForm");
    if (!form) return;

    form.onsubmit = (e) => {
      e.preventDefault();
      const bn = lang === "bn";
      const msg = $("#regMsg");
      const say = (text, kind) => {
        if (!msg) return;
        msg.textContent = text;
        msg.className = "reg-msg " + (kind === "ok" ? "is-ok" : "is-error");
      };

      const name = ($("#regName")?.value || "").trim();
      const mobile = ($("#regMobile")?.value || "").trim();
      const role = $("#regRole")?.value || "";
      const pin = $("#regPin")?.value || "";
      const pin2 = $("#regPinConfirm")?.value || "";
      const terms = $("#regTerms")?.checked;

      if (!name) return say(bn ? "পূর্ণ নাম লিখুন।" : "Please enter your full name.", "err");
      if (!/^\+?[0-9\s-]{10,}$/.test(mobile))
        return say(bn ? "সঠিক মোবাইল নম্বর দিন।" : "Enter a valid mobile number.", "err");
      if (!role) return say(bn ? "আপনার ভূমিকা বেছে নিন।" : "Please select your role.", "err");
      if (isInternal(role)) {
        return say(
          bn
            ? `${role.toUpperCase()} একটি অভ্যন্তরীণ পদ — সোহেলতাসনীম ফাউন্ডেশন নিয়োগ দেয়, নিজে নিবন্ধন করা যায় না।`
            : `${role.toUpperCase()} is an internal position — assigned by SohaelTasneem Foundation, not self-registered.`,
          "err"
        );
      }
      if (!isExternal(role))
        return say(bn ? "ভূমিকা সঠিক নয়।" : "Invalid role selected.", "err");
      if (!/^\d{4}$/.test(pin))
        return say(bn ? "পিন ৪ ডিজিটের হতে হবে।" : "PIN must be exactly 4 digits.", "err");
      if (pin !== pin2)
        return say(bn ? "পিন মিলছে না।" : "PINs do not match.", "err");
      if (!terms)
        return say(bn ? "এগিয়ে যেতে শর্তাবলি মেনে নিন।" : "Please accept the terms to continue.", "err");

      try {
        const users = JSON.parse(localStorage.getItem("stflUsers") || "[]");
        users.push({
          name,
          mobile,
          role,
          tier: roleMeta(role)?.tier || "external",
          scope: roleMeta(role)?.scope || "resident",
          email: ($("#regEmail")?.value || "").trim(),
          status: "pending",
          at: Date.now()
        });
        localStorage.setItem("stflUsers", JSON.stringify(users));
      } catch (_) { /* storage unavailable */ }

      say(
        bn
          ? "জমা হয়েছে ✓ প্রশাসনিক অনুমোদনের অপেক্ষায়। অনুমোদনের পর প্রবেশ করতে পারবেন।"
          : "Submitted ✓ Awaiting administrative approval. You can sign in once approved.",
        "ok"
      );
      form.reset();
      setTimeout(() => setTab("signin"), 2200);
    };
  }

  /* ------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------ */
  document.addEventListener("DOMContentLoaded", () => {
    applyTheme(localStorage.getItem("p1_theme") || "light");
    applyPalette(localStorage.getItem("p1_palette"));
    applyLang(lang);

    $("#langBtn")?.addEventListener("click", () => applyLang(lang === "bn" ? "en" : "bn"));
    $("#themeBtn")?.addEventListener("click", () => {
      applyTheme(document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });

    // tabs
    $$(".acct-tab").forEach((t) => {
      t.addEventListener("click", () => setTab(t.dataset.acctTab));
    });
    $$("[data-acct-goto]").forEach((b) => {
      b.addEventListener("click", () => setTab(b.dataset.acctGoto));
    });

    initSignIn();
    initRegister();

    // deep link: ?tab=register
    const wanted = new URL(location.href).searchParams.get("tab");
    setTab(wanted === "register" ? "register" : "signin");
  });
})();
