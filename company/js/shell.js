/* ==========================================================================
   GrihostiOS — Company section shell
   Language toggle, theme toggle, and the shared header/footer state.
   Kept deliberately small: no framework, no build step.
   ========================================================================== */
(function () {
  "use strict";

  var KEY_LANG = "grihosti_company_lang";
  var KEY_THEME = "grihosti_company_theme";

  function read(k, fallback) {
    try { return localStorage.getItem(k) || fallback; } catch (e) { return fallback; }
  }
  function write(k, v) {
    try { localStorage.setItem(k, v); } catch (e) { /* private mode */ }
  }

  var lang = read(KEY_LANG, "bn");
  var theme = read(KEY_THEME, "light");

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
  var ICON_MOON = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  var ICON_SUN = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" ' +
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

  function init() {
    applyTheme(theme);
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
    setLang: applyLang
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
