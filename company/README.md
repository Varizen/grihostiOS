# `company/` — the agent-operated company section

The গৃহস্থী ওএস product site shows what the platform *does*. This section shows
the **company that runs it**: SohaelTasneem Foundation's habilitation pilot of
100 households, the **90 agents that hold every seat**, and an agent that
answers questions about both from the pilot's own data.

> **There are no human staff in this model.** Every one of the 90 roles in the
> Foundation's own job-description register is held by an agent. Each seat
> declares its runtime, schedule, autonomy level, tool list and escalation
> path.
>
> **The roster is not invented.** It is parsed from
> `org/STFL_Individual_Job_Descriptions_All_90_Roles.docx` — the Foundation's
> actual establishment — by `_tools/parse_jd.py`. The 48 / 32 / 10 split across
> Secretariat, Portfolio and Matrix layers comes from `org/ffmcs.txt`.
>
> **All 100 household records are synthetic.** Every record carries
> `"synthetic": true`. No real person's name, NID, phone number or address is
> present anywhere in this folder. The UI states this on every page.

## Pages

| File | What it is |
|---|---|
| `index.html` | Pilot overview — KPIs, five tracks, six buildings, which agent runs what |
| `register.html` | The 100-household register: filter, sort, detail panel, CSV export |
| `org.html` | The capability map — what each of the 90 agents does, where it runs, what it may not do alone |
| `agent.html` | The agent console |

## The capability map

`data/org.json` is the roster. Each seat carries the position fields from the
JD register plus an `agent` block:

| Field | Meaning |
|---|---|
| `code` | Position code from the JD register, e.g. `P01-003` |
| `title` | Position title, verbatim from the JD |
| `unit` | The unit the seat sits in, e.g. `Finance & Accounts` |
| `grade` | Proposed grade `G1`–`G6` |
| `layer` | `secretariat`, `portfolio` or `matrix` |
| `division` | The division the unit reports up through |
| `reports_to` | The seat above it in the tree |
| `purpose` | The role's purpose statement, from the JD |
| `agent.status` | Always `specified` — this is the design, not a live deployment |
| `agent.runtime` | `cloudflare-worker` or `github-actions` |
| `agent.schedule` | `continuous`, `hourly`, `daily`, `weekly`, `monthly`, `on-commit`, `on-demand` |
| `agent.autonomy` | `autonomous`, `supervised` or `human-approval` |
| `agent.tools` | The only kernel tools the seat may call |
| `agent.escalates_to` | Where it hands off, e.g. `human:finance-director` |

**The three layers** (48 / 32 / 10, per `org/ffmcs.txt`):

- `secretariat` — 48 seats. EDO, GOV, SPO, FIN, PPL, LEG, TDI, COM, MEI, PRO, PAR.
- `portfolio` — 32 seats. P01–P06, six portfolios of 5–6 seats each.
- `matrix` — 10 seats. Cross-cutting roles that report into EDO.

**Autonomy is the load-bearing field:**

- `autonomous` — acts, then reports. No human in the loop. (25 seats)
- `supervised` — acts, but a human reviews the batch within 24h. (47 seats)
- `human-approval` — drafts only; nothing happens until a human approves. (18 seats)

Autonomy is derived from grade: G1–G2 → `human-approval`, G3–G4 → `supervised`,
G5–G6 → `autonomous`. Runtime is derived from unit: money, law, governance and
executive seats run on `github-actions` (auditable commit trail); everything
else runs on `cloudflare-worker`.

`test_agent.js` asserts that every seat's `tools` list is a subset of the tools
the kernel actually implements, so a seat can never declare a capability that
does not exist. It also asserts that every seat in `org.json` exists in
`org/roles.json` and vice versa — the roster cannot drift from the source.

### Why the page is not a staff directory

`grade` and `reports_to` stay in the data because they come from the JD
register, but **neither is rendered**. An agent has no pay band and no manager,
so showing either makes the page read like an HRM module rather than an
agent-operated company. The page answers three questions per agent and nothing
else:

1. **What does it do?** — the purpose statement from the JD.
2. **Where does it run?** — runtime and schedule.
3. **What may it not do alone?** — the autonomy level, explained once in a
   legend above the grid and reduced to one line on each card.

The source job title is kept, but as a small caption above the purpose: the
work is the headline, not the post. The full JD sits behind a
`<details>` disclosure on each card, so `roles.json` (133 KB) is fetched only
when someone actually asks for the evidence.

`test_agent.js` enforces this: it fails if a rendered answer contains a grade
(`G1`–`G6`) or a reporting line.

## The agent

`js/agent.js` is a **deterministic tool-calling agent**, not a language model.
It has no generator, so it cannot invent a figure. Every number it prints comes
from a tool that read a JSON file, and every answer renders the tool trace and
the source document underneath it.

That is a deliberate trade: it runs on Cloudflare Pages with no server, no API
key and no token cost, and it refuses rather than guesses when it has no tool.

### Tools

| Tool | Reads | Answers |
|---|---|---|
| `pilot_summary` | `pilot.json` | Totals: households, members, rent, subsidy, arrears, risk |
| `pilot_query` | `pilot.json` | Filter by status / house / track / arrears / risk |
| `household_lookup` | `pilot.json` | One household by ID, name or unit |
| `house_breakdown` | `pilot.json` | Per-building households, rent, subsidy, arrears |
| `risk_register` | `pilot.json` | Highest-risk households |
| `arrears_register` | `pilot.json` | Households in arrears and the total owed |
| `org_lookup` | `org.json` | One agent seat, or a search across all 90 |
| `org_chart` | `org.json` | The full roster and reporting structure |
| `agent_roster` | `org.json` | Filter seats by autonomy, runtime, layer or grade |
| `policy_lookup` | `kb.json` | Published policy — fees, deposit, lease, payment, KYC |

### Guardrails

- No legal or financial advice — the refusal text is itself data (`kb.refusals`).
- No personal data. The dataset has no NID or phone field at all.
- No number that is not in a data file.
- No tool for the question → it says so and offers the routes it does have.

### Adding an intent

1. Add a tool to `TOOLS` in `js/agent.js` if the data is new.
2. Add an entry to `INTENTS` with `kw` (keywords) and a `run(tr, text)` that
   **must** call `tr.call(...)` at least once.
3. Add a case to `_tools/test_agent.js` and run it.

Latin keywords match on word boundaries; Bengali keywords match as substrings.
This matters: plain substring matching made `"summary please"` hit the `"lease"`
keyword.

## Data

Generated by `_tools/gen_data.py` (seed `20261218`, so it is reproducible):

```
python company/_tools/gen_data.py
```

| File | Size | Contents |
|---|---|---|
| `data/pilot.json` | 18 KB | 100 household records, column-encoded |
| `data/summary.json` | 1.9 KB | Pre-computed aggregates for the overview page |
| `data/org.json` | 48 KB | 90 agent seats, from `org/roles.json` |
| `data/kb.json` | 6.8 KB | 15 policy facts, each with its source document |
| `org/roles.json` | 133 KB | The parsed JD register — fetched only when a row is clicked |

### The roster source

```
python company/_tools/parse_jd.py
```

`parse_jd.py` unzips `org/STFL_Individual_Job_Descriptions_All_90_Roles.docx`,
reads `word/document.xml`, and splits the text into 90 role blocks on the
`NN. Title` heading pattern. Each block is then cut into sections A–J
(purpose, responsibilities, deliverables, authority, boundaries, KPIs,
capability, reporting, grade, conditions) and written to `org/roles.json`.

`org.json` carries only what the roster table and the agent need. The full JD
text stays in `roles.json` and is fetched on demand by `org.html`, so the
roster page does not pay 133 KB to render a table.

### Why `pilot.json` is column-encoded

The first version was 113 KB. Three things were costing most of it:

1. **Bilingual labels repeated per record.** There are 5 statuses, 5 tracks,
   6 zones and 8 case notes, but each was written out 100 times. Bengali is
   3 bytes per character in UTF-8, so `notes_bn` alone was 14 KB.
2. **Derivable fields.** `id` and `household` are positional, so they are not
   stored — the hydrator in `js/agent.js` rebuilds them from the row index.
3. **Pretty-printing** added ~17%.

Labels now live once in `lookups`; records are positional arrays named by
`cols`. `hydratePilot()` expands a row back into the object shape every tool
expects, so nothing downstream knows about the encoding. Result: 113 KB → 18 KB.

`summary.json` exists so `index.html` does not download 100 records to add up
six numbers. It is generated from the same records in the same run, and
`test_agent.js` asserts every figure in it reconciles against `pilot.json`.

### Per-page loading

`load()` takes a manifest, so each page fetches only what it renders:

| Page | Fetches |
|---|---|
| `index.html` | `summary.json` |
| `register.html` | `pilot.json` |
| `org.html` | `org.json` |
| `agent.html` | all three |

`kb.json` only contains facts that already exist elsewhere in this repository —
`study/22_DOC_04_CHATBOT_FLOW.md`, `study/05_RULES_02_BUSINESS_RULES_BD.md`,
`cfe/db/schema.sql` and the site footer. Nothing was invented for the agent.

## Tests

```
node company/_tools/test_agent.js
```

70+ checks: dataset shape, the 48/32/10 layer split, roster-to-JD-register
parity, org-tree connectivity, every intent in both languages, guardrail
refusals, and arithmetic (subsidy + tenant share = rent, per-building totals
reconcile to the grand total).

## Conventions

- **The design language is stflbd.org's**, not grihosti's. `css/company.css`
  was rebuilt from zero against the Foundation's own site: the same ink
  `#081F2D`, navy `#0B2B43`, snow `#FAFAF8`, stone `#E7E7E2` and accent
  `#FF6B35`; the same Mukta / Hind Siliguri stack; the same 12px card radius
  and 1px hairline; the same uppercase accent eyebrow over a tight-tracked
  heading. Every value was read off stflbd.org's computed styles — nothing is
  invented, and no new hex is introduced.
- **One stylesheet.** `css/agent.css` was folded into `css/company.css` and
  deleted, so there is a single place where the design lives.
- **The palette bar is gone.** The eight grihosti colour standards were a
  grihosti feature; the Foundation's site has one identity, so the section
  does too. `shell.js` still builds the bar if `#paletteBar` exists, so
  removing the element was enough.
- **Bangla numerals** in `bn` mode via a local `bnNum()`.
- **Language and theme** persist in `localStorage` under `grihosti_company_*`
  and are independent of the main site's keys.
- **Cache:** `_headers` forces `max-age=0, must-revalidate` on
  `/company/data/*`, `/company/js/*`, `/company/css/*` and
  `/company/org/roles.json`. Without it Cloudflare serves a 4-hour stale copy
  and a deploy looks like it did not ship.
