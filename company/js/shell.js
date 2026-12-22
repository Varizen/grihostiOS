/* ==========================================================================
   গৃহস্থী ওএস — Company section shell
   --------------------------------------------------------------------------
   Mirrors the main site's behaviour (js/p1-app.js): the same eight palettes,
   the same language toggle, the same persisted-key pattern. Kept small and
   dependency-free so the section renders standalone.
   ========================================================================== */
(function () {
  "use strict";

  var KEY_LANG = "grihosti_company_lang";
  var KEY_THEME = "grihosti_company_theme";
  var KEY_PALETTE = "grihosti_company_palette";

  /* The eight standards, in the same order as the main site's #paletteBar. */
  var PALETTES = [
    { id: "plum-forest",     bn: "প্লাম ও ফরেস্ট",    en: "Plum & Forest",     grad: "linear-gradient(135deg,#3B1E3F,#15803D)", a11y: false },
    { id: "emerald-cobalt",  bn: "এমারল্ড ও কোবাল্ট",  en: "Emerald & Cobalt",  grad: "linear-gradient(135deg,#0F172A,#059669)", a11y: false },
    { id: "terracotta-sage", bn: "টেরাকোটা ও সেজ",    en: "Terracotta & Sage", grad: "linear-gradient(135deg,#243528,#C86D51)", a11y: false },
    { id: "obsidian-gold",   bn: "অবসিডিয়ান ও গোল্ড", en: "Obsidian & Gold",   grad: "linear-gradient(135deg,#1C1917,#B4842D)", a11y: false },
    { id: "cobalt-amber",    bn: "কোবাল্ট ও অ্যাম্বার", en: "Cobalt & Amber",   grad: "linear-gradient(135deg,#0B1B4D,#F59E0B)", a11y: true },
    { id: "magenta-teal",    bn: "ম্যাজেন্টা ও টিল",   en: "Magenta & Teal",    grad: "linear-gradient(135deg,#831843,#0F766E)", a11y: true },
    { id: "high-contrast",   bn: "উচ্চ কনট্রাস্ট",     en: "High contrast",     grad: "linear-gradient(135deg,#000,#FFF37A)",    a11y: true },
    { id: "sepia-read",      bn: "সেপিয়া পাঠ",         en: "Sepia reading",     grad: "linear-gradient(135deg,#3E2C1C,#E0A458)", a11y: true }
  ];

  function read(k, fallback) {
    try { return localStorage.getItem(k) || fallback; } catch (e) { return fallback; }
  }
  function write(k, v) {
    try { localStorage.setItem(k, v); } catch (e) { /* private mode */ }
  }

  var lang = read(KEY_LANG, "bn");
  var theme = read(KEY_THEME, "light");
  var palette = read(KEY_PALETTE, "plum-forest");

  function applyLang(l) {
    lang = l === "en" ? "en" : "bn";
    write(KEY_LANG, lang);
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-bn][data-en]").forEach(function (el) {
      var v = el.getAttribute("data-" + lang);
      if (v != null) el.innerHTML = v;
    });
    document.querySelectorAll("[data-bn-label][data-en-label]").forEach(function (el) {
      var v = el.getAttribute("data-" + lang + "-label");
      if (v != null) {
        el.setAttribute("aria-label", v);
        el.setAttribute("title", v);
      }
    });
    var btn = document.getElementById("langBtn");
    if (btn) {
      btn.textContent = lang === "bn" ? "EN" : "বাংলা";
      btn.setAttribute("aria-label", lang === "bn" ? "Switch to English" : "বাংলায় দেখুন");
    }
    if (window.GrihostiAgent) window.GrihostiAgent.setLang(lang);
    document.dispatchEvent(new CustomEvent("company:lang", { detail: { lang: lang } }));
  }

  /* Inline SVG rather than ☾/☀ — the sun glyph is missing from the Bengali
     webfont and rendered as an empty box in dark mode. */
  var ICON_MOON = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  var ICON_SUN = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true">' +
    '<circle cx="12" cy="12" r="4.2"/>' +
    '<path d="M12 2.4v2.2M12 19.4v2.2M4.2 12H2M22 12h-2.2' +
    'M5.6 5.6l1.6 1.6M16.8 16.8l1.6 1.6M18.4 5.6l-1.6 1.6M7.2 16.8l-1.6 1.6"/></svg>';

  function applyTheme(t) {
    theme = t === "dark" ? "dark" : "light";
    write(KEY_THEME, theme);
    document.documentElement.setAttribute("data-theme", theme);
    var btn = document.getElementById("themeBtn");
    if (btn) {
      btn.innerHTML = theme === "dark" ? ICON_SUN : ICON_MOON;
      btn.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    }
  }

  function applyPalette(id) {
    var found = PALETTES.filter(function (p) { return p.id === id; })[0];
    palette = found ? found.id : "plum-forest";
    write(KEY_PALETTE, palette);
    document.documentElement.setAttribute("data-palette", palette);
    // sepia-read is a light-only reading surface; force it, as the main site does.
    if (palette === "sepia-read" && theme === "dark") applyTheme("light");
    document.querySelectorAll("#paletteBar [data-pal]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-pal") === palette));
    });
    var status = document.getElementById("palStatus");
    if (status) {
      var p = PALETTES.filter(function (x) { return x.id === palette; })[0];
      status.textContent = lang === "bn"
        ? "রঙের থিম বদলানো হয়েছে: " + p.bn
        : "Colour theme changed to " + p.en;
    }
  }

  function buildPaletteBar() {
    var bar = document.getElementById("paletteBar");
    if (!bar) return;
    bar.innerHTML = PALETTES.map(function (p) {
      return '<button type="button" class="pal-dot' + (p.a11y ? " is-a11y" : "") + '"' +
        ' data-pal="' + p.id + '" aria-pressed="false"' +
        ' data-bn-label="' + p.bn + '" data-en-label="' + p.en + '"' +
        ' title="' + p.en + '" style="--pal-grad:' + p.grad + '"></button>';
    }).join("");
    bar.addEventListener("click", function (e) {
      var b = e.target.closest("[data-pal]");
      if (b) applyPalette(b.getAttribute("data-pal"));
    });
  }

  function init() {
    buildPaletteBar();
    applyTheme(theme);
    applyPalette(palette);
    applyLang(lang);

    var lb = document.getElementById("langBtn");
    if (lb) lb.addEventListener("click", function () { applyLang(lang === "bn" ? "en" : "bn"); });

    var tb = document.getElementById("themeBtn");
    if (tb) tb.addEventListener("click", function () { applyTheme(theme === "dark" ? "light" : "dark"); });

    // Mark the current page in the top nav.
    var here = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".c-top-nav a").forEach(function (a) {
      var href = (a.getAttribute("href") || "").split("/").pop();
      if (href === here) a.setAttribute("aria-current", "page");
    });
  }

  window.CompanyShell = {
    init: init,
    lang: function () { return lang; },
    theme: function () { return theme; },
    palette: function () { return palette; },
    palettes: PALETTES,
    setLang: applyLang,
    setPalette: applyPalette
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
