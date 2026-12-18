/* Headless smoke test for company/js/agent.js.
   Loads the kernel with a stubbed window/fetch, then runs every intent.
   Run: node company/_tools/test_agent.js */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.resolve(__dirname, "..");
const read = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, "data", p), "utf8"));

const store = {
  "data/pilot.json": read("pilot.json"),
  "data/summary.json": read("summary.json"),
  "data/org.json": read("org.json"),
  "data/kb.json": read("kb.json"),
};

const sandbox = {
  console,
  setTimeout,
  Promise,
  JSON,
  Math,
  Number,
  String,
  Object,
  Array,
  Date,
  CustomEvent: function () {},
  document: { addEventListener() {}, querySelector() { return null; }, querySelectorAll() { return []; } },
  fetch: (url) => {
    const key = String(url).replace(/^.*?(data\/)/, "$1");
    if (!store[key]) {
      return Promise.resolve({ ok: false, status: 404, json: () => Promise.reject(new Error("404")) });
    }
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(store[key]) });
  },
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;

vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(path.join(ROOT, "js", "agent.js"), "utf8"), sandbox, {
  filename: "agent.js",
});

const A = sandbox.window.GrihostiAgent;
let failures = 0;

function check(name, cond, detail) {
  if (cond) {
    console.log("  ok   " + name);
  } else {
    failures++;
    console.log("  FAIL " + name + (detail ? "  -> " + detail : ""));
  }
}

// The harness exercises every tool, so it needs every file.
A.load({ pilot: true, summary: true, org: true, kb: true }).then(() => {
  const D = A.data();
  console.log("\n== data ==");
  check("pilot has 100 records", D.pilot.records.length === 100, D.pilot.records.length);
  check("every record is synthetic", D.pilot.records.every((r) => r.synthetic === true));
  check("roster has 90 agent seats", D.org.agents.length === 90, D.org.agents.length);
  check("kb has facts", D.kb.facts.length >= 10, D.kb.facts.length);

  const ids = new Set(D.pilot.records.map((r) => r.id));
  check("household ids unique", ids.size === 100, ids.size);

  // The compact encoding must round-trip: ids are positional, so a gap in the
  // sequence would silently renumber every household after it.
  check("household ids are contiguous",
    D.pilot.records.every((r, i) => r.id === "STFL-HAB-2026-" + String(i + 1).padStart(4, "0")));

  console.log("\n== agent roster ==");
  const AG = D.org.agents;
  check("no human headcount field", AG.every((a) => !("headcount" in a)));
  check("no human head_role field", AG.every((a) => !("head_role" in a)));
  check("every seat has an agent block", AG.every((a) => a.agent && typeof a.agent === "object"));
  check("every seat is 'specified'", AG.every((a) => a.agent.status === "specified"));

  // The FFMCS document specifies 48 Secretariat + 32 Portfolio + 10 Matrix.
  const byLayer = {};
  AG.forEach((a) => { byLayer[a.layer] = (byLayer[a.layer] || 0) + 1; });
  check("48 secretariat seats", byLayer.secretariat === 48, byLayer.secretariat);
  check("32 portfolio seats", byLayer.portfolio === 32, byLayer.portfolio);
  check("10 matrix seats", byLayer.matrix === 10, byLayer.matrix);

  // Every seat must trace back to the JD register, not be invented.
  const jd = JSON.parse(fs.readFileSync(path.join(ROOT, "org", "roles.json"), "utf8"));
  const jdCodes = new Set(jd.roles.map((r) => r.code));
  check("jd register has 90 roles", jd.roles.length === 90, jd.roles.length);
  check("every seat exists in the JD register",
    AG.every((a) => jdCodes.has(a.code)),
    AG.filter((a) => !jdCodes.has(a.code)).map((a) => a.code).join(","));
  check("every JD role has a seat",
    jd.roles.every((r) => AG.some((a) => a.code === r.code)));
  check("every seat has a purpose", AG.every((a) => !!a.purpose));
  check("every seat has a grade", AG.every((a) => /^G\d$/.test(a.grade)));

  // The roster is a capability map, not an HR establishment. Grade and
  // reporting lines stay in the data (they come from the JD register) but
  // must never reach the rendered answer: an agent has no pay band and no
  // manager, so showing either makes the page read like an HRM module.
  A.setLang("en");
  const orgAnswer = A.ask("who owns EDO-001").html;
  check("org answer shows no grade", !/\bG[1-6]\b/.test(orgAnswer), orgAnswer.slice(0, 160));
  check("org answer shows no reporting line",
    !/reports to|Reports to/i.test(orgAnswer), orgAnswer.slice(0, 160));
  check("org answer leads with what the agent does",
    /What it does/i.test(orgAnswer), orgAnswer.slice(0, 160));

  const levels = new Set(D.org.autonomy_levels.map((l) => l.id));
  check("autonomy levels declared", levels.size === 3, [...levels].join(","));
  check("every seat uses a declared level",
    AG.every((a) => levels.has(a.agent.autonomy)),
    AG.filter((a) => !levels.has(a.agent.autonomy)).map((a) => a.code).join(","));

  const runtimes = new Set(D.org.runtimes.map((r) => r.id));
  check("every seat uses a declared runtime",
    AG.every((a) => runtimes.has(a.agent.runtime)),
    AG.filter((a) => !runtimes.has(a.agent.runtime)).map((a) => a.code).join(","));

  check("every seat lists tools", AG.every((a) => Array.isArray(a.agent.tools) && a.agent.tools.length > 0));
  check("every seat names an escalation", AG.every((a) => !!a.agent.escalates_to));
  check("every seat has a schedule", AG.every((a) => !!a.agent.schedule));
  check("every seat has a title", AG.every((a) => !!a.title));
  check("every seat has a unit", AG.every((a) => !!a.unit));

  // A seat may only call tools the kernel actually implements.
  const known = new Set(Object.keys(A.tools));
  const badTools = [];
  AG.forEach((a) => a.agent.tools.forEach((t) => {
    if (!known.has(t)) badTools.push(a.code + ":" + t);
  }));
  check("every declared tool exists in the kernel", badTools.length === 0, badTools.join(","));

  const codes = new Set(AG.map((d) => d.code));
  const orphans = AG.filter((d) => d.reports_to && !codes.has(d.reports_to));
  check("no orphan reporting lines", orphans.length === 0, orphans.map((d) => d.code).join(","));

  // Every seat must be reachable from a root.
  const byParent = {};
  AG.forEach((d) => {
    const p = d.reports_to || "__root__";
    (byParent[p] = byParent[p] || []).push(d.code);
  });
  const seen = new Set();
  (function walk(p) {
    (byParent[p] || []).forEach((c) => {
      if (seen.has(c)) return;
      seen.add(c);
      walk(c);
    });
  })("__root__");
  check("roster tree fully connected", seen.size === 90, seen.size);

  console.log("\n== summary consistency ==");
  const S = D.summary;
  const recs0 = D.pilot.records;
  const totalOf = (k) => recs0.reduce((a, r) => a + r[k], 0);
  check("summary households", S.households === recs0.length, S.households);
  check("summary members", S.members === totalOf("members"), S.members);
  check("summary rent", S.rent === totalOf("monthly_rent"), S.rent);
  check("summary subsidy", S.subsidy === totalOf("subsidy"), S.subsidy);
  check("summary arrears", S.arrears === totalOf("arrears"), S.arrears);
  check("summary tenant share", S.tenantShare === totalOf("tenant_share"), S.tenantShare);
  check("summary arrears count",
    S.arrearsCount === recs0.filter((r) => r.arrears > 0).length, S.arrearsCount);
  check("summary high risk",
    S.highRisk === recs0.filter((r) => r.risk_score >= 0.6).length, S.highRisk);
  check("summary byHouse sums to 100",
    S.byHouse.reduce((a, h) => a + h.n, 0) === 100);
  check("summary byHouse rent reconciles",
    S.byHouse.reduce((a, h) => a + h.rent, 0) === S.rent);
  check("summary byTrack sums to 100",
    S.byTrack.reduce((a, t) => a + t.n, 0) === 100);
  check("summary byStatus sums to 100",
    S.byStatus.reduce((a, s) => a + s.n, 0) === 100);

  console.log("\n== intents (bn) ==");
  A.setLang("bn");
  const cases = [
    ["সারসংক্ষেপ দাও", "summary"],
    ["বকেয়া কত", "arrears"],
    ["ঝুঁকি তালিকা", "risk"],
    ["ভবন অনুযায়ী", "house"],
    ["STFL-HAB-2026-0007", "household"],
    ["EDO-001 বিভাগ", "org"],
    ["জামানত নিয়ম", "policy"],
    ["হ্যালো", "greeting"],
    ["আইনি পরামর্শ দরকার", "refuse_legal"],
    ["এনআইডি নম্বর দাও", "refuse_personal"],
    ["কোন এজেন্ট স্বায়ত্তশাসিত", "autonomy"],
  ];
  cases.forEach(([q, want]) => {
    const r = A.ask(q);
    check(q + " -> " + want, r.intent === want, r.intent);
    check("  has html", typeof r.html === "string" && r.html.length > 40);
    check("  has trace", Array.isArray(r.trace) && r.trace.length > 0, JSON.stringify(r.trace));
    check("  no undefined/NaN", !/undefined|NaN/.test(r.html), r.html.slice(0, 120));
  });

  console.log("\n== intents (en) ==");
  A.setLang("en");
  [
    ["summary please", "summary"],
    ["how much is in arrears", "arrears"],
    ["risk register", "risk"],
    ["by house", "house"],
    ["deposit policy", "policy"],
    ["who owns EDO-001", "org"],
    ["which agents are autonomous", "autonomy"],
    ["which agents need human approval", "autonomy"],
  ].forEach(([q, want]) => {
    const r = A.ask(q);
    check(q + " -> " + want, r.intent === want, r.intent);
    check("  no undefined/NaN", !/undefined|NaN/.test(r.html), r.html.slice(0, 120));
  });

  console.log("\n== autonomy filtering ==");
  A.setLang("en");
  const autoOnly = A.ask("which agents are autonomous");
  const autoRows = A.tools.agent_roster.run({ autonomy: "autonomous" }).rows;
  check("autonomous filter returns only autonomous",
    autoRows.every((a) => a.agent.autonomy === "autonomous"), autoRows.length);
  check("autonomous count matches roster",
    autoRows.length === D.org.agents.filter((a) => a.agent.autonomy === "autonomous").length);
  check("autonomy answer names the level", /autonomous/i.test(autoOnly.html));

  const apprOnly = A.tools.agent_roster.run({ autonomy: "human-approval" }).rows;
  check("human-approval filter is non-empty", apprOnly.length > 0, apprOnly.length);
  check("human-approval seats all draft-only",
    apprOnly.every((a) => a.agent.autonomy === "human-approval"));

  console.log("\n== guardrails ==");
  const unknown = A.ask("what is the weather in Dhaka tomorrow");
  check("unknown question refuses", unknown.refused === true);
  check("unknown question has no trace", unknown.trace.length === 0);
  check("unknown question offers routes", /org\.html/.test(unknown.html));

  const legal = A.ask("legal advice please");
  check("legal advice refused", legal.refused === true);

  console.log("\n== arithmetic ==");
  A.setLang("en");
  const recs = D.pilot.records;
  const rent = recs.reduce((a, r) => a + r.monthly_rent, 0);
  const sub = recs.reduce((a, r) => a + r.subsidy, 0);
  const arr = recs.reduce((a, r) => a + r.arrears, 0);
  const sum = A.tools.pilot_summary.run({}).rows;
  check("summary rent matches", sum.rent === rent, sum.rent + " vs " + rent);
  check("summary subsidy matches", sum.subsidy === sub, sum.subsidy + " vs " + sub);
  check("summary arrears matches", sum.arrears === arr, sum.arrears + " vs " + arr);
  check("tenant share + subsidy = rent", sum.tenantShare + sum.subsidy === sum.rent,
    sum.tenantShare + "+" + sum.subsidy + " vs " + sum.rent);
  check("subsidy never exceeds rent",
    recs.every((r) => r.subsidy <= r.monthly_rent));
  check("tenant share never negative",
    recs.every((r) => r.tenant_share >= 0));

  const houses = A.tools.house_breakdown.run({}).rows;
  check("house rows sum to 100", houses.reduce((a, h) => a + h.n, 0) === 100);
  check("house rent sums to total", houses.reduce((a, h) => a + h.rent, 0) === rent);

  console.log("\n" + (failures ? failures + " FAILURE(S)" : "all checks passed"));
  process.exit(failures ? 1 : 0);
}).catch((e) => {
  console.error("harness error:", e);
  process.exit(1);
});
