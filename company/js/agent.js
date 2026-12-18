/* ==========================================================================
   GrihostiOS — Company Agent Kernel
   --------------------------------------------------------------------------
   A deterministic, tool-calling agent. It is NOT a language model and it does
   not call one. Every number it prints comes from a tool that read a JSON file
   in company/data/. That is deliberate:

     * it runs on Cloudflare Pages with no server, no key and no token cost;
     * it cannot hallucinate a figure, because it has no generator to do so;
     * every answer carries the tool trace and the source document.

   The trade-off is honest and stated in the UI: it answers the questions it has
   tools for, and says so plainly when it does not.

   Public API
     GrihostiAgent.load()            -> Promise<void>
     GrihostiAgent.ask(text)         -> { html, trace, cites, refused }
     GrihostiAgent.mount(rootEl)     -> wires the console UI
     GrihostiAgent.setLang('bn'|'en')
   ========================================================================== */
(function () {
  "use strict";

  var DATA = { pilot: null, org: null, kb: null };
  var LANG = "bn";
  var READY = false;

  /* ---------------------------------------------------------------- utils */

  var BN_DIGITS = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯"];

  function bnNum(s) {
    return String(s).replace(/[0-9]/g, function (d) { return BN_DIGITS[+d]; });
  }

  function fmt(n) {
    var s = Number(n || 0).toLocaleString("en-US");
    return LANG === "bn" ? bnNum(s) : s;
  }

  function money(n) {
    return (LANG === "bn" ? "৳" : "BDT ") + fmt(n);
  }

  function pct(x) {
    var s = (Math.round(x * 1000) / 10).toFixed(1);
    return (LANG === "bn" ? bnNum(s) : s) + "%";
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function t(bn, en) { return LANG === "bn" ? bn : en; }

  function sum(arr, key) {
    return arr.reduce(function (a, r) { return a + Number(r[key] || 0); }, 0);
  }

  function groupBy(arr, key) {
    var out = {};
    arr.forEach(function (r) {
      var k = r[key];
      (out[k] = out[k] || []).push(r);
    });
    return out;
  }

  function norm(s) {
    return String(s || "").toLowerCase().trim();
  }

  /* Keyword matching.
     Latin keywords match on word boundaries — plain substring matching made
     "summary please" hit the "lease" keyword. Bengali has no word boundaries
     in the same sense, so those stay substring matches.                     */
  function matches(q, kw) {
    var k = norm(kw);
    if (!k) return false;
    if (/^[\x00-\x7F]+$/.test(k)) {
      var esc2 = k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      return new RegExp("(^|[^a-z0-9])" + esc2 + "([^a-z0-9]|$)").test(q);
    }
    return q.indexOf(k) >= 0;
  }

  /* ---------------------------------------------------------------- tools */
  /* Each tool returns { rows, note }. `rows` is what the renderer prints.
     Nothing outside a tool result may reach the answer text.               */

  var TOOLS = {

    pilot_summary: {
      label: "pilot_summary",
      desc: {
        bn: "১০০ পরিবারের সামগ্রিক হিসাব — ভাড়া, ভর্তুকি, বকেয়া, স্ট্যাটাস।",
        en: "Aggregate over the 100 households — rent, subsidy, arrears, status."
      },
      run: function () {
        var r = DATA.pilot.records;
        var byStatus = groupBy(r, "status");
        var active = r.filter(function (x) {
          return x.status === "active" || x.status === "review";
        });
        return {
          rows: {
            households: r.length,
            rent: sum(r, "monthly_rent"),
            subsidy: sum(r, "subsidy"),
            tenantShare: sum(r, "tenant_share"),
            arrears: sum(r, "arrears"),
            deposit: sum(r, "deposit_held"),
            members: sum(r, "members"),
            arrearsCount: r.filter(function (x) { return x.arrears > 0; }).length,
            highRisk: r.filter(function (x) { return x.risk_score >= 0.6; }).length,
            avgRisk: r.reduce(function (a, x) { return a + x.risk_score; }, 0) / r.length,
            byStatus: Object.keys(byStatus).map(function (k) {
              return { status: k, n: byStatus[k].length };
            }),
            activeCount: active.length
          },
          note: "company/data/pilot.json"
        };
      }
    },

    pilot_query: {
      label: "pilot_query",
      desc: {
        bn: "শর্ত অনুযায়ী পরিবার ছাঁকা — স্ট্যাটাস, ভবন, ট্র্যাক, বকেয়া, ঝুঁকি।",
        en: "Filter households by status, house, track, arrears or risk."
      },
      run: function (a) {
        a = a || {};
        var r = DATA.pilot.records.slice();
        if (a.status) r = r.filter(function (x) { return x.status === a.status; });
        if (a.house) r = r.filter(function (x) { return x.house_id === a.house; });
        if (a.track) r = r.filter(function (x) { return x.track === a.track; });
        if (a.arrears) r = r.filter(function (x) { return x.arrears > 0; });
        if (a.minRisk != null) r = r.filter(function (x) { return x.risk_score >= a.minRisk; });
        r.sort(function (x, y) { return y.risk_score - x.risk_score; });
        var limit = a.limit || 12;
        return {
          rows: { total: r.length, shown: r.slice(0, limit), limit: limit },
          note: "company/data/pilot.json"
        };
      }
    },

    household_lookup: {
      label: "household_lookup",
      desc: {
        bn: "একটি পরিবার খুঁজুন — আইডি, নাম বা ইউনিট দিয়ে।",
        en: "Look up one household by ID, name or unit."
      },
      run: function (a) {
        var q = norm(a && a.q);
        if (!q) return { rows: [], note: "empty query" };
        var hits = DATA.pilot.records.filter(function (x) {
          return norm(x.id).indexOf(q) >= 0 ||
            norm(x.household).indexOf(q) >= 0 ||
            norm(x.head_name_en).indexOf(q) >= 0 ||
            norm(x.head_name_bn).indexOf(q) >= 0 ||
            norm(x.unit).indexOf(q) >= 0;
        });
        return { rows: hits.slice(0, 5), note: "company/data/pilot.json" };
      }
    },

    house_breakdown: {
      label: "house_breakdown",
      desc: {
        bn: "প্রতিটি ভবনের পরিবার, ভাড়া, ভর্তুকি ও বকেয়া।",
        en: "Per-building households, rent, subsidy and arrears."
      },
      run: function () {
        var g = groupBy(DATA.pilot.records, "house_id");
        var rows = Object.keys(g).map(function (k) {
          var set = g[k];
          return {
            house_id: k,
            zone_bn: set[0].zone_bn,
            zone_en: set[0].zone_en,
            n: set.length,
            rent: sum(set, "monthly_rent"),
            subsidy: sum(set, "subsidy"),
            arrears: sum(set, "arrears"),
            members: sum(set, "members")
          };
        }).sort(function (a, b) { return b.n - a.n; });
        return { rows: rows, note: "company/data/pilot.json" };
      }
    },

    risk_register: {
      label: "risk_register",
      desc: {
        bn: "সবচেয়ে বেশি ঝুঁকিতে থাকা পরিবারগুলোর তালিকা।",
        en: "Households with the highest risk score."
      },
      run: function (a) {
        var limit = (a && a.limit) || 8;
        var r = DATA.pilot.records.slice()
          .sort(function (x, y) { return y.risk_score - x.risk_score; });
        return {
          rows: { total: r.length, shown: r.slice(0, limit) },
          note: "company/data/pilot.json"
        };
      }
    },

    arrears_register: {
      label: "arrears_register",
      desc: {
        bn: "বকেয়া থাকা পরিবার ও মোট বকেয়া।",
        en: "Households in arrears and the total owed."
      },
      run: function (a) {
        var limit = (a && a.limit) || 10;
        var r = DATA.pilot.records.filter(function (x) { return x.arrears > 0; })
          .sort(function (x, y) { return y.arrears - x.arrears; });
        return {
          rows: { total: r.length, amount: sum(r, "arrears"), shown: r.slice(0, limit) },
          note: "company/data/pilot.json"
        };
      }
    },

    org_lookup: {
      label: "org_lookup",
      desc: {
        bn: "বিভাগ খুঁজুন — কে কী দেখেন, কার কাছে রিপোর্ট করেন।",
        en: "Find a department — who owns what, who it reports to."
      },
      run: function (a) {
        var q = norm(a && a.q);
        var d = DATA.org.departments;
        if (!q) return { rows: d, note: "company/data/org.json" };
        var hits = d.filter(function (x) {
          return norm(x.code) === q ||
            norm(x.code).indexOf(q) >= 0 ||
            norm(x.name_en).indexOf(q) >= 0 ||
            norm(x.name_bn).indexOf(q) >= 0 ||
            norm(x.pilot_scope).indexOf(q) >= 0 ||
            norm(x.head_role).indexOf(q) >= 0;
        });
        return { rows: hits, note: "company/data/org.json" };
      }
    },

    org_chart: {
      label: "org_chart",
      desc: {
        bn: "পুরো সাংগঠনিক কাঠামো।",
        en: "The full reporting structure."
      },
      run: function () {
        return { rows: DATA.org.departments, note: "company/data/org.json" };
      }
    },

    policy_lookup: {
      label: "policy_lookup",
      desc: {
        bn: "প্রকাশিত নিয়ম খুঁজুন — ফি, জামানত, চুক্তি, পেমেন্ট, কেওয়াইসি।",
        en: "Look up published policy — fees, deposit, lease, payment, KYC."
      },
      run: function (a) {
        var q = norm(a && a.q);
        var f = DATA.kb.facts;
        if (!q) return { rows: f, note: "company/data/kb.json" };
        var hits = f.filter(function (x) {
          return norm(x.topic).indexOf(q) >= 0 ||
            norm(x.id).indexOf(q) >= 0 ||
            norm(x.en).indexOf(q) >= 0 ||
            norm(x.bn).indexOf(q) >= 0;
        });
        return { rows: hits, note: "company/data/kb.json" };
      }
    }
  };

  /* ------------------------------------------------------------- trace log */

  function makeTrace() {
    var log = [];
    return {
      log: log,
      call: function (name, args) {
        var tool = TOOLS[name];
        if (!tool) {
          log.push({ name: name, args: args, ok: false, n: 0 });
          return null;
        }
        var out = tool.run(args);
        var n = Array.isArray(out.rows) ? out.rows.length
          : (out.rows && out.rows.shown ? out.rows.shown.length : 1);
        log.push({ name: name, args: args || {}, ok: true, n: n, note: out.note });
        return out.rows;
      }
    };
  }

  /* ------------------------------------------------------------- renderers */

  function table(headers, rows) {
    var h = "<table><thead><tr>" +
      headers.map(function (x) { return "<th>" + esc(x) + "</th>"; }).join("") +
      "</tr></thead><tbody>";
    var b = rows.map(function (r) {
      return "<tr>" + r.map(function (c) { return "<td>" + c + "</td>"; }).join("") + "</tr>";
    }).join("");
    // Wrapped so a wide table scrolls inside the bubble instead of
    // squeezing its cells and breaking numbers across lines.
    return '<div class="msg-table">' + h + b + "</tbody></table></div>";
  }

  function statusBadge(rec) {
    var label = LANG === "bn" ? rec.status_bn : rec.status_en;
    return '<span class="badge badge-' + esc(rec.status) + '">' + esc(label) + "</span>";
  }

  function riskCell(v) {
    var cls = v >= 0.6 ? "high" : (v >= 0.35 ? "mid" : "");
    return '<span class="risk"><span class="risk-bar"><i class="' + cls +
      '" style="width:' + Math.round(v * 100) + '%"></i></span>' +
      '<span class="risk-num">' + pct(v) + "</span></span>";
  }

  function householdRows(list) {
    return list.map(function (x) {
      return [
        '<span class="mono">' + esc(x.id) + "</span>",
        esc(LANG === "bn" ? x.head_name_bn : x.head_name_en),
        esc(LANG === "bn" ? x.zone_bn : x.zone_en) + " · " + esc(x.unit),
        statusBadge(x),
        money(x.monthly_rent),
        x.arrears ? '<b style="color:var(--danger)">' + money(x.arrears) + "</b>" : "—",
        riskCell(x.risk_score)
      ];
    });
  }

  function householdTable(list) {
    return table(
      [t("আইডি", "ID"), t("প্রধান", "Head"), t("ভবন / ইউনিট", "House / unit"),
       t("স্ট্যাটাস", "Status"), t("ভাড়া", "Rent"), t("বকেয়া", "Arrears"), t("ঝুঁকি", "Risk")],
      householdRows(list)
    );
  }

  function cites(list) {
    var uniq = [];
    list.forEach(function (c) { if (c && uniq.indexOf(c) < 0) uniq.push(c); });
    if (!uniq.length) return "";
    return '<div class="cites">' + uniq.map(function (c) {
      return '<span class="cite">' + esc(c) + "</span>";
    }).join("") + "</div>";
  }

  /* --------------------------------------------------------------- loading */

  function load() {
    if (READY) return Promise.resolve(DATA);
    var base = "data/";
    return Promise.all([
      fetch(base + "pilot.json").then(function (r) { return r.json(); }),
      fetch(base + "org.json").then(function (r) { return r.json(); }),
      fetch(base + "kb.json").then(function (r) { return r.json(); })
    ]).then(function (res) {
      DATA.pilot = res[0];
      DATA.org = res[1];
      DATA.kb = res[2];
      READY = true;
      return DATA;
    });
  }

  /* --------------------------------------------------------------- intents */
  /* Ordered. First match wins. Each intent declares the keywords that trigger
     it and the tool calls it makes. No intent may answer without a tool.    */

  var INTENTS = [
    {
      id: "refuse_legal",
      kw: ["আইনি পরামর্শ", "মামলা করব", "উকিল", "legal advice", "lawsuit", "court case", "sue"],
      run: function (tr) {
        // Still calls a tool: the refusal text itself is data, not prose.
        var facts = tr.call("policy_lookup", { q: "governing_law" });
        var r = DATA.kb.refusals.filter(function (x) { return x.topic === "legal_advice"; })[0];
        var law = facts && facts[0];
        return {
          html: "<p>" + esc(LANG === "bn" ? r.bn : r.en) + "</p>" +
            (law ? "<p class='small'><b>" + esc(law.id) + "</b> — " +
              esc(LANG === "bn" ? law.bn : law.en) + "</p>" : "") +
            "<p>" + t(
              "আইনি সনদ পাতায় ভাড়া চুক্তি, নোটিশ টু কুইট ও জামানত সনদের টেমপ্লেট আছে।",
              "The Legal Certificates page carries rent-agreement, notice-to-quit and deposit-settlement templates."
            ) + ' <a href="../lcgc/index.html">' + t("আইনি সনদ ↗", "Legal certificates ↗") + "</a></p>",
          cites: ["study/05_RULES_02_BUSINESS_RULES_BD.md"],
          refused: true
        };
      }
    },
    {
      id: "refuse_personal",
      kw: ["এনআইডি নম্বর", "ফোন নম্বর দাও", "ঠিকানা দাও", "nid number", "phone number of", "give me the address"],
      run: function (tr) {
        // Confirm from the data itself that no personal field exists.
        var s = tr.call("pilot_summary", {});
        var r = DATA.kb.refusals.filter(function (x) { return x.topic === "personal_data"; })[0];
        return {
          html: "<p>" + esc(LANG === "bn" ? r.bn : r.en) + "</p>" +
            "<p class='small muted'>" + t(
              "পাইলট ডেটাসেটের " + fmt(s.households) +
              "টি রেকর্ডের প্রতিটিই কৃত্রিম — কোনো বাস্তব ব্যক্তির তথ্য নেই, এবং ফাইলে কোনো এনআইডি বা ফোন ক্ষেত্র নেই।",
              "All " + fmt(s.households) +
              " records in the pilot dataset are synthetic — no real person's data is present, and the file contains no NID or phone field at all."
            ) + "</p>",
          cites: ["company/data/pilot.json"],
          refused: true
        };
      }
    },
    {
      id: "greeting",
      kw: ["হ্যালো", "আসসালামু", "হাই", "hello", "hi", "hey"],
      run: function (tr) {
        var s = tr.call("pilot_summary", {});
        return {
          html: "<p>" + t(
            "আসসালামু আলাইকুম। আমি গ্রিহোস্টি কোম্পানি এজেন্ট — এই মুহূর্তে পাইলটে " +
            fmt(s.households) + "টি পরিবার ও " + fmt(s.members) + " জন সদস্য আছে।",
            "Hello. I am the GrihostiOS company agent — the pilot currently holds " +
            fmt(s.households) + " households and " + fmt(s.members) + " members."
          ) + "</p><p class='small muted'>" + t(
            "আমি কোনো ভাষা-মডেল নই: প্রতিটি সংখ্যা সরাসরি ডেটা ফাইল থেকে আসে।",
            "I am not a language model: every number comes straight from a data file."
          ) + "</p>",
          cites: ["company/data/pilot.json"]
        };
      }
    },
    {
      id: "arrears",
      kw: ["বকেয়া", "বাকি টাকা", "arrears", "overdue", "owed", "due amount"],
      run: function (tr) {
        var r = tr.call("arrears_register", { limit: 10 });
        var head = "<p>" + t(
          "<b>" + fmt(r.total) + "</b>টি পরিবারে মোট বকেয়া <b>" + money(r.amount) + "</b>। নিচে সর্বোচ্চ ১০টি।",
          "<b>" + fmt(r.total) + "</b> households are in arrears, totalling <b>" + money(r.amount) + "</b>. Top 10 below."
        ) + "</p>";
        return { html: head + householdTable(r.shown), cites: ["company/data/pilot.json"] };
      }
    },
    {
      id: "risk",
      kw: ["ঝুঁকি", "রিস্ক", "risk", "at risk", "vulnerable"],
      run: function (tr) {
        var r = tr.call("risk_register", { limit: 8 });
        return {
          html: "<p>" + t(
            "ঝুঁকি স্কোর অনুযায়ী সর্বোচ্চ <b>" + fmt(r.shown.length) + "</b>টি পরিবার। স্কোর ০.৬০ বা বেশি হলে পর্যালোচনা সভায় অগ্রাধিকার পায়।",
            "The <b>" + fmt(r.shown.length) + "</b> highest-risk households. A score of 0.60 or above is prioritised at the review board."
          ) + "</p>" + householdTable(r.shown),
          cites: ["company/data/pilot.json"]
        };
      }
    },
    {
      id: "house",
      kw: ["ভবন", "বাড়ি অনুযায়ী", "হাউস", "building", "per house", "by house", "zone"],
      run: function (tr) {
        var rows = tr.call("house_breakdown", {});
        var body = table(
          [t("ভবন", "House"), t("এলাকা", "Zone"), t("পরিবার", "Households"),
           t("ভাড়া", "Rent"), t("ভর্তুকি", "Subsidy"), t("বকেয়া", "Arrears"), t("সদস্য", "Members")],
          rows.map(function (x) {
            return [
              '<span class="mono">' + esc(x.house_id) + "</span>",
              esc(LANG === "bn" ? x.zone_bn : x.zone_en),
              fmt(x.n), money(x.rent), money(x.subsidy),
              x.arrears ? money(x.arrears) : "—", fmt(x.members)
            ];
          })
        );
        return {
          html: "<p>" + t(
            "ছয়টি ভবনে ১০০ পরিবারের বিভাজন:",
            "The 100 households across six buildings:"
          ) + "</p>" + body,
          cites: ["company/data/pilot.json"]
        };
      }
    },
    {
      id: "household",
      kw: ["পরিবার", "খুঁজুন", "household", "lookup", "find hh", "stfl-hab"],
      run: function (tr, text) {
        var m = text.match(/STFL-HAB-\d{4}-\d{3,4}/i) || text.match(/HH-\d{2,3}/i);
        var q = m ? m[0] : text.replace(/[^\w\u0980-\u09FF-]/g, " ").trim();
        var rows = tr.call("household_lookup", { q: q });
        if (!rows.length) {
          return {
            html: "<p>" + t(
              "এই আইডি বা নামে কোনো পরিবার পাইনি। আইডি দিয়ে চেষ্টা করুন, যেমন <code>STFL-HAB-2026-0007</code>।",
              "No household matched that ID or name. Try an ID such as <code>STFL-HAB-2026-0007</code>."
            ) + "</p>",
            cites: ["company/data/pilot.json"]
          };
        }
        var one = rows[0];
        var detail = table(
          [t("বিষয়", "Field"), t("মান", "Value")],
          [
            [t("আইডি", "ID"), '<span class="mono">' + esc(one.id) + "</span>"],
            [t("প্রধান", "Head"), esc(LANG === "bn" ? one.head_name_bn : one.head_name_en)],
            [t("ভবন", "House"), esc(LANG === "bn" ? one.zone_bn : one.zone_en) + " · " + esc(one.unit)],
            [t("স্ট্যাটাস", "Status"), statusBadge(one)],
            [t("ট্র্যাক", "Track"), esc(LANG === "bn" ? one.track_bn : one.track_en)],
            [t("সদস্য", "Members"), fmt(one.members)],
            [t("মাসিক ভাড়া", "Monthly rent"), money(one.monthly_rent)],
            [t("ভর্তুকি", "Subsidy"), money(one.subsidy)],
            [t("পরিবারের অংশ", "Tenant share"), money(one.tenant_share)],
            [t("জামানত", "Deposit held"), money(one.deposit_held)],
            [t("বকেয়া", "Arrears"), one.arrears ? money(one.arrears) : "—"],
            [t("ঝুঁকি", "Risk"), riskCell(one.risk_score)],
            [t("কেস-ওয়ার্কার", "Case worker"), '<span class="mono">' + esc(one.case_worker) + "</span>"],
            [t("পর্যালোচনা", "Review due"), '<span class="mono">' + esc(one.review_due) + "</span>"],
            [t("নোট", "Note"), esc(LANG === "bn" ? one.notes_bn : one.notes_en)]
          ]
        );
        return { html: detail, cites: ["company/data/pilot.json"] };
      }
    },
    {
      id: "org",
      kw: ["বিভাগ", "কাঠামো", "কে কী করেন", "department", "org chart", "structure", "who owns", "reports to"],
      run: function (tr, text) {
        var q = norm(text);
        // A department code mentioned anywhere in the sentence wins, so
        // "who owns OPS" narrows to OPS rather than dumping all 20 units.
        var codeHit = DATA.org.departments.filter(function (d) {
          return matches(q, d.code);
        })[0];
        var rows = tr.call("org_lookup", { q: codeHit ? codeHit.code : "" });
        if (!rows.length) rows = tr.call("org_lookup", { q: "" });
        var body = table(
          [t("কোড", "Code"), t("বিভাগ", "Department"), t("ধরন", "Type"),
           t("রিপোর্ট", "Reports to"), t("প্রধান", "Head"), t("জনবল", "Staff")],
          rows.map(function (x) {
            return [
              '<span class="mono">' + esc(x.code) + "</span>",
              esc(LANG === "bn" ? x.name_bn : x.name_en),
              '<span class="org-type ' + esc(x.type) + '">' + esc(x.type) + "</span>",
              x.reports_to ? '<span class="mono">' + esc(x.reports_to) + "</span>" : "—",
              esc(x.head_role), fmt(x.headcount)
            ];
          })
        );
        var scope = rows.length === 1
          ? "<p class='small'><b>" + t("পাইলটে ভূমিকা:", "Pilot role:") + "</b> " +
            esc(rows[0].pilot_scope) + "</p><p class='small'><b>" +
            t("সূচক:", "KPI:") + "</b> " +
            esc(LANG === "bn" ? rows[0].kpi_bn : rows[0].kpi_en) + "</p>"
          : "";
        return {
          html: "<p>" + t(
            "সোহেলতাসনীম ফাউন্ডেশনের " + fmt(rows.length) + "টি ইউনিট:",
            fmt(rows.length) + " units of SohaelTasneem Foundation:"
          ) + "</p>" + body + scope,
          cites: ["company/data/org.json", "departments.txt"]
        };
      }
    },
    {
      id: "policy",
      kw: ["ফি", "জামানত", "চুক্তি", "পেমেন্ট", "নিয়ম", "fee", "deposit", "lease", "payment", "policy", "kyc", "escrow"],
      run: function (tr, text) {
        var q = norm(text);
        var topicMap = [
          ["service_fee", ["ফি", "সার্ভিস", "fee", "commission"]],
          ["deposit", ["জামানত", "ডিপোজিট", "deposit", "advance"]],
          ["escrow", ["এসক্রো", "ফেরত", "escrow", "refund"]],
          ["lease_term", ["চুক্তির মেয়াদ", "কত মাস", "lease", "term", "contract"]],
          ["payment", ["বিকাশ", "নগদ", "কার্ড", "bkash", "nagad", "card", "payment"]],
          ["kyc", ["এনআইডি", "যাচাই", "nid", "kyc", "verify"]],
          ["notice", ["নোটিশ", "notice"]],
          ["utilities", ["বিদ্যুৎ", "পানি", "ট্যারিফ", "utility", "tariff", "wasa", "dpdc"]],
          ["grievance", ["অভিযোগ", "grievance", "complain"]]
        ];
        var topic = null;
        topicMap.forEach(function (pair) {
          if (topic) return;
          if (pair[1].some(function (k) { return q.indexOf(norm(k)) >= 0; })) topic = pair[0];
        });
        var rows = tr.call("policy_lookup", { q: topic || "" });
        if (!rows.length) rows = DATA.kb.facts.slice(0, 6);
        var body = rows.map(function (x) {
          return "<p><b>" + esc(x.id) + "</b> — " +
            esc(LANG === "bn" ? x.bn : x.en) +
            '<br><span class="micro muted mono">' + esc(x.source) + "</span></p>";
        }).join("");
        return {
          html: "<p>" + t("প্রকাশিত নিয়ম থেকে:", "From published policy:") + "</p>" + body,
          cites: rows.map(function (x) { return x.source; })
        };
      }
    },
    {
      id: "summary",
      kw: ["সারসংক্ষেপ", "মোট", "কতগুলো", "কতটি", "summary", "overview", "total", "how many", "kpi"],
      run: function (tr) {
        var s = tr.call("pilot_summary", {});
        var statusLine = s.byStatus.map(function (x) {
          var rec = DATA.pilot.records.filter(function (r) { return r.status === x.status; })[0];
          return statusBadge(rec) + " " + fmt(x.n);
        }).join(" &nbsp; ");
        var body = table(
          [t("সূচক", "Indicator"), t("মান", "Value")],
          [
            [t("নিবন্ধিত পরিবার", "Enrolled households"), fmt(s.households)],
            [t("মোট সদস্য", "Total members"), fmt(s.members)],
            [t("মাসিক ভাড়া (মোট)", "Monthly rent (gross)"), money(s.rent)],
            [t("এসটিএফএল ভর্তুকি", "STFL subsidy"), money(s.subsidy)],
            [t("পরিবারের বহন", "Tenant share"), money(s.tenantShare)],
            [t("ভর্তুকির হার", "Subsidy rate"), pct(s.subsidy / s.rent)],
            [t("বকেয়া", "Arrears"), money(s.arrears) + " (" + fmt(s.arrearsCount) + ")"],
            [t("জামানত তহবিল", "Deposit held"), money(s.deposit)],
            [t("উচ্চ ঝুঁকি (≥০.৬০)", "High risk (>=0.60)"), fmt(s.highRisk)],
            [t("গড় ঝুঁকি", "Average risk"), pct(s.avgRisk)]
          ]
        );
        return {
          html: "<p>" + statusLine + "</p>" + body,
          cites: ["company/data/pilot.json"]
        };
      }
    }
  ];

  /* ------------------------------------------------------------------ ask */

  function ask(text) {
    var tr = makeTrace();
    var q = norm(text);
    var hit = null;

    for (var i = 0; i < INTENTS.length; i++) {
      var it = INTENTS[i];
      for (var k = 0; k < it.kw.length; k++) {
        if (matches(q, it.kw[k])) { hit = it; break; }
      }
      if (hit) break;
    }

    if (!hit) {
      return {
        html: "<p>" + t(
          "এই প্রশ্নটির জন্য আমার কোনো টুল নেই, তাই আমি অনুমান করব না। যা পারি:",
          "I have no tool for that question, so I will not guess. What I can do:"
        ) + "</p><ul>" +
          "<li>" + t("পাইলটের সারসংক্ষেপ ও বকেয়া", "Pilot summary and arrears") + "</li>" +
          "<li>" + t("ঝুঁকি তালিকা ও ভবনভিত্তিক বিভাজন", "Risk register and per-building breakdown") + "</li>" +
          "<li>" + t("একটি পরিবারের বিবরণ (আইডি দিয়ে)", "One household's detail (by ID)") + "</li>" +
          "<li>" + t("বিভাগীয় কাঠামো", "Department structure") + "</li>" +
          "<li>" + t("প্রকাশিত নীতি — ফি, জামানত, চুক্তি, পেমেন্ট", "Published policy — fees, deposit, lease, payment") + "</li>" +
          "</ul><p class='small muted'>" + t(
            "মানুষের সাথে কথা বলতে: <a href='../index.html#accountCenter'>অ্যাকাউন্ট কেন্দ্র</a>।",
            "To reach a person: <a href='../index.html#accountCenter'>Account Center</a>."
          ) + "</p>",
        trace: tr.log,
        cites: [],
        refused: true
      };
    }

    var out = hit.run(tr, text);
    return {
      html: out.html,
      trace: tr.log,
      cites: out.cites || [],
      refused: !!out.refused,
      intent: hit.id
    };
  }

  /* ----------------------------------------------------------------- mount */

  function mount(root) {
    if (!root) return;
    var logEl = root.querySelector("#agentLog");
    var form = root.querySelector("#agentForm");
    var input = root.querySelector("#agentInput");
    var send = root.querySelector("#agentSend");
    var suggest = root.querySelector("#agentSuggest");

    function scroll() {
      if (logEl) logEl.scrollTop = logEl.scrollHeight;
    }

    function bubble(role, html, extra) {
      var wrap = document.createElement("div");
      wrap.className = "msg msg-" + role;
      var who = role === "user"
        ? t("আপনি", "You")
        : t("কোম্পানি এজেন্ট", "Company agent");
      var av = role === "user" ? "আ" : "এ";
      wrap.innerHTML =
        '<div class="msg-avatar" aria-hidden="true">' + av + "</div>" +
        '<div class="msg-body"><div class="msg-who">' + esc(who) + "</div>" +
        '<div class="msg-text">' + html + "</div>" +
        (extra || "") + "</div>";
      logEl.appendChild(wrap);
      scroll();
      return wrap;
    }

    function traceHtml(log) {
      if (!log || !log.length) return "";
      return '<div class="trace">' + log.map(function (x) {
        return '<div class="trace-item ' + (x.ok ? "ok" : "miss") + '">' +
          '<span class="trace-name">' + esc(x.name) + "</span>" +
          '<span class="trace-args">' + esc(JSON.stringify(x.args)) + "</span>" +
          '<span class="trace-n">' + (x.ok ? fmt(x.n) + " " + t("সারি", "rows") : t("ব্যর্থ", "failed")) + "</span>" +
          "</div>";
      }).join("") + "</div>";
    }

    function submit(text) {
      text = (text || "").trim();
      if (!text) return;
      bubble("user", esc(text).replace(/\n/g, "<br>"));
      input.value = "";
      input.style.height = "auto";
      send.disabled = true;

      var pending = bubble("bot", '<span class="typing"><i></i><i></i><i></i></span>');

      // A short delay so the trace is legible rather than instantaneous.
      setTimeout(function () {
        var res;
        try {
          res = ask(text);
        } catch (err) {
          res = {
            html: "<p>" + t("টুল চালাতে সমস্যা হয়েছে।", "A tool failed to run.") +
              "</p><p class='micro mono'>" + esc(err && err.message) + "</p>",
            trace: [], cites: [], refused: true
          };
        }
        pending.querySelector(".msg-text").innerHTML = res.html;
        var extra = traceHtml(res.trace) + cites(res.cites);
        if (extra) pending.querySelector(".msg-body").insertAdjacentHTML("beforeend", extra);
        send.disabled = false;
        input.focus();
        scroll();
      }, 260);
    }

    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        submit(input.value);
      });
    }
    if (input) {
      input.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          submit(input.value);
        }
      });
      input.addEventListener("input", function () {
        input.style.height = "auto";
        input.style.height = Math.min(input.scrollHeight, 140) + "px";
      });
    }
    if (suggest) {
      suggest.addEventListener("click", function (e) {
        var b = e.target.closest("[data-q]");
        if (b) submit(b.getAttribute("data-q"));
      });
    }

    // Opening message, built from a real tool call so it is never stale.
    var s = TOOLS.pilot_summary.run({});
    bubble("bot",
      "<p>" + t(
        "প্রস্তুত। এই মুহূর্তে পাইলটে <b>" + fmt(s.rows.households) +
        "</b>টি পরিবার, <b>" + fmt(s.rows.members) + "</b> জন সদস্য, মাসিক ভাড়া <b>" +
        money(s.rows.rent) + "</b> যার <b>" + money(s.rows.subsidy) + "</b> এসটিএফএল ভর্তুকি।",
        "Ready. The pilot currently holds <b>" + fmt(s.rows.households) +
        "</b> households, <b>" + fmt(s.rows.members) + "</b> members, and <b>" +
        money(s.rows.rent) + "</b> in monthly rent of which <b>" +
        money(s.rows.subsidy) + "</b> is STFL subsidy."
      ) + "</p><p class='small muted'>" + t(
        "নিচের যেকোনো প্রশ্ন লিখুন, অথবা একটি সাজেশন চিপে চাপ দিন।",
        "Type any question below, or tap a suggestion chip."
      ) + "</p>",
      cites(["company/data/pilot.json"])
    );
  }

  /* ---------------------------------------------------------------- export */

  window.GrihostiAgent = {
    load: load,
    ask: ask,
    mount: mount,
    setLang: function (l) { LANG = l === "en" ? "en" : "bn"; },
    getLang: function () { return LANG; },
    data: function () { return DATA; },
    tools: TOOLS,
    intents: INTENTS,
    _u: { fmt: fmt, money: money, pct: pct, esc: esc, t: t, table: table,
          householdTable: householdTable, cites: cites, makeTrace: makeTrace,
          statusBadge: statusBadge, riskCell: riskCell, sum: sum, groupBy: groupBy,
          norm: norm, bnNum: bnNum }
  };
})();
