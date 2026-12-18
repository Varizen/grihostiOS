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
    if (!store[key]) return Promise.reject(new Error("404 " + url));
    return Promise.resolve({ json: () => Promise.resolve(store[key]) });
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

A.load().then(() => {
  const D = A.data();
  console.log("\n== data ==");
  check("pilot has 100 records", D.pilot.records.length === 100, D.pilot.records.length);
  check("every record is synthetic", D.pilot.records.every((r) => r.synthetic === true));
  check("org has 20 units", D.org.departments.length === 20, D.org.departments.length);
  check("kb has facts", D.kb.facts.length >= 10, D.kb.facts.length);

  const ids = new Set(D.pilot.records.map((r) => r.id));
  check("household ids unique", ids.size === 100, ids.size);

  const codes = new Set(D.org.departments.map((d) => d.code));
  const orphans = D.org.departments.filter((d) => d.reports_to && !codes.has(d.reports_to));
  check("no orphan reporting lines", orphans.length === 0, orphans.map((d) => d.code).join(","));

  // Every department must be reachable from a root.
  const byParent = {};
  D.org.departments.forEach((d) => {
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
  check("org tree fully connected", seen.size === 20, seen.size);

  console.log("\n== intents (bn) ==");
  A.setLang("bn");
  const cases = [
    ["সারসংক্ষেপ দাও", "summary"],
    ["বকেয়া কত", "arrears"],
    ["ঝুঁকি তালিকা", "risk"],
    ["ভবন অনুযায়ী", "house"],
    ["STFL-HAB-2026-0007", "household"],
    ["OPS বিভাগ", "org"],
    ["জামানত নিয়ম", "policy"],
    ["হ্যালো", "greeting"],
    ["আইনি পরামর্শ দরকার", "refuse_legal"],
    ["এনআইডি নম্বর দাও", "refuse_personal"],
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
    ["who owns OPS", "org"],
  ].forEach(([q, want]) => {
    const r = A.ask(q);
    check(q + " -> " + want, r.intent === want, r.intent);
    check("  no undefined/NaN", !/undefined|NaN/.test(r.html), r.html.slice(0, 120));
  });

  console.log("\n== guardrails ==");
  const unknown = A.ask("what is the weather in Dhaka tomorrow");
  check("unknown question refuses", unknown.refused === true);
  check("unknown question has no trace", unknown.trace.length === 0);
  check("unknown question offers routes", /Account Center|অ্যাকাউন্ট কেন্দ্র/.test(unknown.html));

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
