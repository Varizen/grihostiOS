#!/usr/bin/env python3
"""
Generate the গৃহস্থী ওএস Company pilot dataset.

Writes three JSON files into ../data/:
  pilot.json  — 100 synthetic habilitation-pilot records
  org.json    — department / governance structure (from departments.txt)
  kb.json     — policy knowledge base the agent kernel reads

ALL PERSON DATA IS SYNTHETIC. Names are drawn from common Bengali given names
and are not attached to any real person, NID, phone number or address. The
`synthetic` flag is carried on every record and surfaced in the UI.

Run:  python company/_tools/gen_data.py
"""
from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261218
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data"

GIVEN_M = ["রফিক", "কামাল", "সেলিম", "জসিম", "আনোয়ার", "মিজানুর", "শাহীন", "দেলোয়ার",
           "নাজমুল", "হাবিব", "সোহেল", "মাহবুব", "আক্তার", "ফরিদ", "ইমরান", "তানভীর",
           "রাশেদ", "সাইফুল", "মুস্তাফিজ", "আশরাফ"]
GIVEN_F = ["রেহানা", "সালমা", "নাসরিন", "ফরিদা", "শাহানা", "মমতাজ", "রুবিনা", "আয়েশা",
           "তাসলিমা", "জাহানারা", "সাবিনা", "রোকেয়া", "হাসিনা", "মরিয়ম", "নাজমা",
           "সুরাইয়া", "ফাতেমা", "কুলসুম", "রেজিয়া", "শিরিন"]
SURNAME = ["আক্তার", "বেগম", "ইসলাম", "হোসেন", "রহমান", "উদ্দিন", "মিয়া", "খাতুন",
           "সরকার", "চৌধুরী", "মোল্লা", "শেখ", "তালুকদার", "ভূঁইয়া", "মজুমদার"]

GIVEN_M_EN = ["Rafiq", "Kamal", "Selim", "Jasim", "Anwar", "Mizanur", "Shahin", "Delwar",
              "Nazmul", "Habib", "Sohel", "Mahbub", "Akter", "Farid", "Imran", "Tanvir",
              "Rashed", "Saiful", "Mustafiz", "Ashraf"]
GIVEN_F_EN = ["Rehana", "Salma", "Nasrin", "Farida", "Shahana", "Momtaz", "Rubina", "Ayesha",
              "Taslima", "Jahanara", "Sabina", "Rokeya", "Hasina", "Mariam", "Nazma",
              "Suraiya", "Fatema", "Kulsum", "Rezia", "Shirin"]
SURNAME_EN = ["Akter", "Begum", "Islam", "Hossain", "Rahman", "Uddin", "Mia", "Khatun",
              "Sarker", "Chowdhury", "Molla", "Sheikh", "Talukder", "Bhuiyan", "Mazumder"]

# house_id -> (zone_en, zone_bn, rent_band, capacity)
# Capacities sum to exactly 100 — the pilot target.
HOUSES = [
    ("dhanmondi-lakeview",   "Dhanmondi",      "ধানমন্ডি",        (14500, 16500), 18),
    ("banani-maker-loft",    "Banani-Gulshan", "বনানী-গুলশান",    (17500, 19500), 12),
    ("uttara-solar-villa",   "Uttara",         "উত্তরা",          (8200, 9800),  20),
    ("bashundhara-scholars", "Bashundhara",    "বসুন্ধরা",        (7800, 9000),  22),
    ("mirpur-botanical",     "Mirpur",         "মিরপুর",          (11500, 13200), 17),
    ("gazipur-permaculture", "Gazipur Retreat", "গাজীপুরের নিরিবিলি", (6500, 8200), 11),
]

TRACKS = [
    ("livelihood", "জীবিকা", "Livelihood"),
    ("skills",     "দক্ষতা", "Skills"),
    ("health",     "স্বাস্থ্য", "Health"),
    ("legal",      "আইনি সহায়তা", "Legal aid"),
    ("education",  "শিক্ষা", "Education"),
]

STATUSES = [
    ("active",     "সক্রিয়",        "Active",     0.62),
    ("onboarding", "অনবোর্ডিং",     "Onboarding", 0.14),
    ("review",     "পর্যালোচনাধীন", "Under review", 0.12),
    ("graduated",  "উত্তীর্ণ",       "Graduated",  0.09),
    ("paused",     "স্থগিত",        "Paused",     0.03),
]

DEPTS = ["OPS", "PMO", "MER", "FND", "FIN", "HR", "LGL", "IT", "COM", "GOV", "PRC", "MKT", "SCM", "HAB"]
CASE_WORKERS = [f"CW-{i:02d}" for i in range(1, 13)]

NOTES_BN = [
    "ভাড়ার কিস্তি নিয়মিত; দক্ষতা প্রশিক্ষণে উপস্থিতি ভালো।",
    "সন্তানের স্কুল ফি বকেয়া ছিল, কিস্তিতে পরিশোধ চলছে।",
    "স্বাস্থ্য সহায়তা কার্ড চালু হয়েছে; নিয়মিত চেকআপ চলছে।",
    "জমির দলিল যাচাই শেষ; আইনি পরামর্শ সেশন সম্পন্ন।",
    "পরিবারের আয় বেড়েছে; ভর্তুকি ধাপে ধাপে কমানোর প্রস্তাব।",
    "পানির চাপ সংক্রান্ত অভিযোগ নিষ্পত্তি হয়েছে।",
    "কর্মসংস্থান মেলা থেকে দুইজনের কাজের সুযোগ হয়েছে।",
    "পর্যালোচনা সভায় ভাড়া পুনঃনির্ধারণের অনুরোধ উঠেছে।",
]
NOTES_EN = [
    "Rent instalments regular; training attendance strong.",
    "Child's school fee was in arrears; being cleared in instalments.",
    "Health support card activated; routine check-ups continuing.",
    "Land title verification complete; legal counselling session done.",
    "Household income has risen; phased subsidy taper proposed.",
    "Water-pressure complaint resolved.",
    "Two household members placed through the job fair.",
    "Rent re-fixing request raised at the review meeting.",
]


def bn_name(rng: random.Random, female: bool) -> tuple[str, str]:
    i = rng.randrange(20)
    s = rng.randrange(len(SURNAME))
    if female:
        return f"{GIVEN_F[i]} {SURNAME[s]}", f"{GIVEN_F_EN[i]} {SURNAME_EN[s]}"
    return f"{GIVEN_M[i]} {SURNAME[s]}", f"{GIVEN_M_EN[i]} {SURNAME_EN[s]}"


def weighted(rng: random.Random, pairs):
    total = sum(p[3] for p in pairs)
    r = rng.random() * total
    acc = 0.0
    for p in pairs:
        acc += p[3]
        if r <= acc:
            return p
    return pairs[-1]


def build_pilot() -> dict:
    rng = random.Random(SEED)
    records = []
    start = date(2026, 7, 1)

    # Distribute 100 records across houses by capacity weight.
    slots = []
    for hid, zen, zbn, band, cap in HOUSES:
        slots.extend([(hid, zen, zbn, band)] * cap)
    rng.shuffle(slots)
    slots = slots[:100]

    for n, (hid, zen, zbn, band) in enumerate(slots, start=1):
        female = rng.random() < 0.52
        name_bn, name_en = bn_name(rng, female)
        status = weighted(rng, STATUSES)
        track = TRACKS[rng.randrange(len(TRACKS))]
        rent = rng.randrange(band[0], band[1] + 1, 100)
        # Subsidy is a share of rent, 0 for graduated households.
        if status[0] == "graduated":
            subsidy = 0
        else:
            subsidy = int(round(rent * rng.choice([0.0, 0.15, 0.25, 0.3, 0.35, 0.4]) / 100.0)) * 100
        tenant_share = rent - subsidy
        deposit = 0 if rng.random() < 0.35 else rent
        arrears = 0
        if status[0] in ("active", "review") and rng.random() < 0.22:
            arrears = rng.choice([rent // 2, rent, rent * 2])
        risk = round(min(0.97, max(0.03, rng.gauss(0.34, 0.19))), 2)
        if arrears:
            risk = round(min(0.97, risk + 0.18), 2)
        if status[0] == "graduated":
            risk = round(max(0.03, risk - 0.22), 2)

        started = start + timedelta(days=rng.randrange(0, 150))
        review = started + timedelta(days=rng.choice([90, 120, 180]))
        note_i = rng.randrange(len(NOTES_BN))

        records.append({
            "id": f"STFL-HAB-2026-{n:04d}",
            "household": f"HH-{n:03d}",
            "head_name_bn": name_bn,
            "head_name_en": name_en,
            "house_id": hid,
            "zone_en": zen,
            "zone_bn": zbn,
            "unit": f"RM-{rng.randrange(1, 13):02d}",
            "status": status[0],
            "status_bn": status[1],
            "status_en": status[2],
            "cohort": "2026-Q4",
            "track": track[0],
            "track_bn": track[1],
            "track_en": track[2],
            "members": rng.randrange(1, 8),
            "monthly_rent": rent,
            "subsidy": subsidy,
            "tenant_share": tenant_share,
            "deposit_held": deposit,
            "arrears": arrears,
            "risk_score": risk,
            "case_worker": CASE_WORKERS[rng.randrange(len(CASE_WORKERS))],
            "department": rng.choice(["OPS", "OPS", "OPS", "PMO", "MER", "HAB"]),
            "started": started.isoformat(),
            "review_due": review.isoformat(),
            "milestones": {
                "income": rng.randrange(0, 5),
                "training": rng.randrange(0, 5),
                "health": rng.randrange(0, 4),
                "legal": rng.randrange(0, 4),
            },
            "notes_bn": NOTES_BN[note_i],
            "notes_en": NOTES_EN[note_i],
            "synthetic": True,
        })

    return {
        "generated": "2026-12-18",
        "seed": SEED,
        "synthetic": True,
        "notice_bn": "এই ১০০টি রেকর্ড পাইলটের নমুনা — কোনো বাস্তব ব্যক্তির নাম, এনআইডি বা ঠিকানা নেই।",
        "notice_en": "These 100 records are pilot samples — no real person's name, NID or address is used.",
        "programme": {
            "code": "STFL-HAB-PILOT-2026",
            "name_bn": "সোহেলতাসনীম ফাউন্ডেশন — হ্যাবিলিটেশন পাইলট",
            "name_en": "SohaelTasneem Foundation — Habilitation Pilot",
            "legal_entity": "SohaelTasneem Foundation",
            "entity_type": "non-profit company",
            "country": "Bangladesh",
            "cohort": "2026-Q4",
            "target": 100,
            "started": "2026-07-01",
            "review_cycle_days": 180,
        },
        "records": records,
    }


def build_roster() -> dict:
    """The 90-role FFMCS establishment, each seat held by an agent.

    Source of truth is company/org/roles.json, parsed from
    STFL_Individual_Job_Descriptions_All_90_Roles.docx by parse_jd.py. Nothing
    here invents a role: codes, titles, units, grades, purposes, KPIs and
    boundaries all come from the register.

    What this function adds is the agent layer — the part the JD register does
    not describe, because it was written for human post-holders: which runtime
    executes the seat, on what schedule, at what autonomy, with which tools,
    and where it escalates.
    """
    src = json.loads((ROOT / "org" / "roles.json").read_text(encoding="utf-8"))
    roles = src["roles"]

    # --- unit -> layer, and the reporting parent ---------------------------
    # Secretariat units report up through their head to the Executive Office.
    SECRETARIAT = {
        "EDO": ("secretariat", "Executive Office"),
        "GOV": ("secretariat", "EDO"),
        "SPO": ("secretariat", "EDO"),
        "FIN": ("secretariat", "EDO"),
        "PPL": ("secretariat", "EDO"),
        "LEG": ("secretariat", "EDO"),
        "TDI": ("secretariat", "EDO"),
        "COM": ("secretariat", "EDO"),
        "MEI": ("secretariat", "EDO"),
        "PRO": ("secretariat", "EDO"),
        "PAR": ("secretariat", "EDO"),
    }
    # Portfolio divisions report to the Executive Office via their director.
    PORTFOLIO = {
        "P01": ("portfolio", "Human Development & Social Ecosystem"),
        "P02": ("portfolio", "Education & Workforce Development"),
        "P03": ("portfolio", "Financial Inclusion & Economic Opportunity"),
        "P04": ("portfolio", "Digital Innovation & Technology"),
        "P05": ("portfolio", "Healthcare & Wellbeing"),
        "P06": ("portfolio", "Knowledge, Research & Enterprise Development"),
    }
    # Matrix capability leads are cross-cutting; they report to the ED.
    MATRIX = ("matrix", "EDO")

    # --- autonomy by grade ------------------------------------------------
    # G1/G2 are the seats that commit the institution, so they draft and a
    # human approves. G5/G6 are execution seats that can act and report.
    AUTONOMY_BY_GRADE = {
        "G1": "human-approval",
        "G2": "human-approval",
        "G3": "supervised",
        "G4": "supervised",
        "G5": "autonomous",
        "G6": "autonomous",
    }

    # --- runtime by unit --------------------------------------------------
    # Anything that touches money, law or the board runs where it can be
    # audited and gated: GitHub Actions. Everything else runs at the edge.
    GATED = {"FIN", "LEG", "GOV", "PRO", "EDO", "SPO", "MEI", "PAR"}
    RUNTIME_BY_UNIT = {u: ("github-actions" if u in GATED else "cloudflare-worker")
                       for u in list(SECRETARIAT) + list(PORTFOLIO) + ["MAT"]}

    # --- schedule by unit -------------------------------------------------
    SCHEDULE_BY_UNIT = {
        "EDO": "daily", "GOV": "on-commit", "SPO": "weekly", "FIN": "daily 02:00",
        "PPL": "on-commit", "LEG": "on-demand", "TDI": "continuous",
        "COM": "weekly", "MEI": "weekly", "PRO": "on-demand", "PAR": "monthly",
        "P01": "hourly", "P02": "daily", "P03": "daily", "P04": "daily",
        "P05": "daily", "P06": "weekly", "MAT": "on-demand",
    }

    # --- tools by unit ----------------------------------------------------
    # A seat may only call tools the kernel implements; test_agent.js enforces
    # this. Finance and legal seats deliberately get no household-level tool.
    TOOLS_BY_UNIT = {
        "EDO": ["pilot_summary", "risk_register", "org_chart", "agent_roster"],
        "GOV": ["policy_lookup", "org_chart", "agent_roster"],
        "SPO": ["pilot_summary", "org_chart", "agent_roster", "risk_register"],
        "FIN": ["pilot_summary", "arrears_register", "policy_lookup"],
        "PPL": ["org_chart", "agent_roster", "org_lookup"],
        "LEG": ["policy_lookup", "org_lookup"],
        "TDI": ["org_chart", "policy_lookup"],
        "COM": ["pilot_summary", "policy_lookup"],
        "MEI": ["pilot_summary", "risk_register", "pilot_query"],
        "PRO": ["policy_lookup", "org_lookup"],
        "PAR": ["pilot_summary", "policy_lookup"],
        "P01": ["pilot_query", "household_lookup", "arrears_register", "risk_register"],
        "P02": ["pilot_summary", "house_breakdown"],
        "P03": ["pilot_summary", "arrears_register"],
        "P04": ["pilot_summary", "house_breakdown"],
        "P05": ["pilot_query", "household_lookup"],
        "P06": ["pilot_summary", "policy_lookup"],
        "MAT": ["pilot_summary", "org_chart", "agent_roster"],
    }

    agents = []
    for r in roles:
        prefix = r["code"].split("-")[0]
        if prefix in SECRETARIAT:
            layer, division = SECRETARIAT[prefix]
        elif prefix in PORTFOLIO:
            layer, division = PORTFOLIO[prefix]
        else:
            layer, division = MATRIX

        # Reporting: the -001 seat in a unit is its head and reports to EDO;
        # every other seat in the unit reports to that head.
        if r["code"].endswith("-001"):
            reports_to = "EDO-001" if r["code"] != "EDO-001" else None
        else:
            reports_to = prefix + "-001"

        # The roster carries only what the roster page and the agent need.
        # The full JD text (responsibilities, KPIs, boundaries, capability) is
        # 130 KB across 90 seats and is fetched on demand from roles.json by
        # the detail panel, so it never blocks the roster view.
        agents.append({
            "code": r["code"],
            "title": r["title"],
            "unit": r["unit"],
            "grade": r["grade"],
            "layer": layer,
            "division": division,
            "reports_to": reports_to,
            "purpose": r["purpose"],
            "agent": {
                "status": "specified",
                "runtime": RUNTIME_BY_UNIT.get(prefix, "cloudflare-worker"),
                "schedule": SCHEDULE_BY_UNIT.get(prefix, "on-demand"),
                "autonomy": AUTONOMY_BY_GRADE.get(r["grade"], "supervised"),
                "tools": TOOLS_BY_UNIT.get(prefix, ["org_chart"]),
                "escalates_to": "human:executive-director" if r["grade"] in ("G1", "G2")
                                else "human:" + prefix.lower() + "-head",
            },
        })

    return {
        "generated": "2026-12-18",
        "source": "STFL_Individual_Job_Descriptions_All_90_Roles.docx (STFL-HR-JD-001 v1.0)",
        "model": "FFMCS — Federated Flat Matrix Corporate Structure",
        "notice_en": "All 90 seats come from the STFL job-description register. Each is held by "
                     "an agent rather than a human post-holder. Status is 'specified' throughout: "
                     "this is the roster design, not a live deployment.",
        "notice_bn": "৯০টি আসনই এসটিএফএল জব-ডেসক্রিপশন রেজিস্টার থেকে নেওয়া। প্রতিটি আসন একজন "
                     "মানুষের বদলে একটি এজেন্টের অধীনে। সবগুলোর স্ট্যাটাস 'নির্ধারিত' — এটি "
                     "রোস্টারের নকশা, চালু অবস্থা নয়।",
        "entity": {
            "legal_name": "SohaelTasneem Foundation",
            "legal_name_bn": "সোহেলতাসনীম ফাউন্ডেশন",
            "type": "non-profit company",
            "country": "Bangladesh",
            "project_id": "STFL-PRJ-2026-0001",
            "product": "গৃহস্থী ওএস",
            "domain": "grihosti.xyz",
        },
        "layers": [
            {"id": "secretariat", "en": "Foundation Secretariat", "bn": "ফাউন্ডেশন সচিবালয়",
             "note_en": "Permanent institutional functions and shared services.",
             "note_bn": "স্থায়ী প্রাতিষ্ঠানিক কার্যাবলি ও শেয়ার্ড সেবা।"},
            {"id": "portfolio", "en": "Strategic Portfolio Divisions", "bn": "কৌশলগত পোর্টফোলিও বিভাগ",
             "note_en": "Autonomous project groupings, each with its own P&L and delivery.",
             "note_bn": "স্বায়ত্তশাসিত প্রকল্প গোষ্ঠী, প্রতিটির নিজস্ব হিসাব ও বিতরণ।"},
            {"id": "matrix", "en": "Shared Matrix Capabilities", "bn": "শেয়ার্ড ম্যাট্রিক্স সক্ষমতা",
             "note_en": "Cross-cutting specialists who serve every portfolio.",
             "note_bn": "সব পোর্টফোলিওতে সেবা দেওয়া আন্তঃবিভাগীয় বিশেষজ্ঞ।"},
        ],
        "runtimes": [
            {"id": "cloudflare-worker", "en": "Cloudflare Worker", "bn": "ক্লাউডফ্লেয়ার ওয়ার্কার",
             "note_en": "Runs at the edge, on a schedule or on request.",
             "note_bn": "এজে চলে, সময়সূচি বা অনুরোধে।"},
            {"id": "github-actions", "en": "GitHub Actions", "bn": "গিটহাব অ্যাকশনস",
             "note_en": "Runs on commit or cron, with the repo as its workspace. Used for "
                        "seats that touch money, law or the board, where an auditable gate matters.",
             "note_bn": "কমিট বা ক্রনে চলে, রিপোই তার কর্মক্ষেত্র। যেসব আসন অর্থ, আইন বা বোর্ড "
                        "স্পর্শ করে সেগুলোর জন্য, যেখানে অডিটযোগ্য গেট দরকার।"},
        ],
        "autonomy_levels": [
            {"id": "autonomous", "en": "Autonomous", "bn": "স্বায়ত্তশাসিত",
             "note_en": "Acts, then reports. No human in the loop.",
             "note_bn": "কাজ করে, পরে জানায়। কোনো মানুষ মাঝখানে নেই।"},
            {"id": "supervised", "en": "Supervised", "bn": "তত্ত্বাবধানে",
             "note_en": "Acts, but a human reviews the batch within 24 hours.",
             "note_bn": "কাজ করে, তবে ২৪ ঘণ্টার মধ্যে একজন মানুষ ব্যাচ পর্যালোচনা করেন।"},
            {"id": "human-approval", "en": "Human approval", "bn": "মানুষের অনুমোদন",
             "note_en": "Drafts only. Nothing happens until a human approves.",
             "note_bn": "শুধু খসড়া করে। মানুষ অনুমোদন না দিলে কিছু হয় না।"},
        ],
        "agents": agents,
    }


def build_org() -> dict:
    """The agent roster.

    Every seat in departments.txt is held by an agent, not a person. Each entry
    therefore carries the operational metadata an agent needs and a human
    department does not: which runtime executes it, on what schedule, which
    tools it may call, how much it may do unsupervised, and where it escalates.

    `autonomy` is the important field:
      autonomous      acts and reports afterwards
      supervised      acts, but a human reviews the batch within 24h
      human-approval  drafts only; a human must approve before anything happens

    Nothing here claims an agent is running. `status` is "specified" for every
    seat — this is the design of the roster, not a live deployment.
    """
    # code, en, bn, type, reports_to, kpi_en, kpi_bn, scope,
    # runtime, schedule, autonomy, tools, escalates_to, replaces
    d = [
        ("BOD", "Board of Directors / Trustees", "পরিচালনা পর্ষদ", "governance", None,
         "Quarterly board pack assembled and signed; statutory filings on time",
         "ত্রৈমাসিক বোর্ড প্যাক প্রস্তুত ও স্বাক্ষরিত; বিধিগত দাখিল সময়মতো",
         "Assembles the board pack and enforces the governance calendar",
         "cloudflare-worker", "quarterly", "human-approval",
         ["policy_lookup", "pilot_summary", "org_chart"], "human:trustee",
         "Chairperson, Company Secretary"),

        ("CHM", "Chairman's Office", "চেয়ারম্যানের কার্যালয়", "governance", "BOD",
         "Governance calendar held; no unresolved audit finding",
         "গভর্ন্যান্স ক্যালেন্ডার রক্ষিত; অমীমাংসিত অডিট ফাইন্ডিং নেই",
         "Prepares sign-off packs for the pilot charter",
         "cloudflare-worker", "on-demand", "human-approval",
         ["policy_lookup", "org_chart"], "human:chairman",
         "Chairman's executive assistant"),

        ("SEC", "Company Secretary", "কোম্পানি সচিব", "governance", "BOD",
         "Register of members and minutes current",
         "সদস্য রেজিস্টার ও কার্যবিবরণী হালনাগাদ",
         "Maintains the resolution register and minute trail",
         "github-actions", "on-commit", "supervised",
         ["policy_lookup", "org_chart"], "human:company-secretary",
         "Company secretary"),

        ("CEO", "Executive Director's Office", "নির্বাহী পরিচালকের কার্যালয়", "governance", "BOD",
         "Annual operating plan delivered within budget",
         "বার্ষিক পরিচালন পরিকল্পনা বাজেটের মধ্যে সম্পন্ন",
         "Owns the 100-household pilot target and the operating plan",
         "cloudflare-worker", "daily", "supervised",
         ["pilot_summary", "risk_register", "arrears_register", "org_chart"], "human:board",
         "Executive Director"),

        ("CFO", "Chief Financial Officer", "প্রধান আর্থিক কর্মকর্তা", "governance", "CEO",
         "Unqualified audit opinion; cash runway >= 12 months",
         "অযোগ্যতা-মুক্ত অডিট মতামত; নগদ রানওয়ে ১২ মাস+",
         "Controls the subsidy pool and the escrow ring-fence",
         "cloudflare-worker", "daily", "human-approval",
         ["pilot_summary", "arrears_register", "policy_lookup"], "human:board",
         "Chief Financial Officer"),

        ("CPO", "Chief Program Officer", "প্রধান কর্মসূচি কর্মকর্তা", "governance", "CEO",
         "Programme portfolio on track against logframe",
         "লগফ্রেম অনুযায়ী কর্মসূচি পোর্টফোলিও সঠিক পথে",
         "Chairs the habilitation review board",
         "cloudflare-worker", "weekly", "supervised",
         ["pilot_summary", "risk_register", "org_chart"], "human:ceo",
         "Chief Program Officer"),

        ("FIN", "Finance & Grant Accounting", "অর্থ ও অনুদান হিসাব", "support", "CFO",
         "Books close by day 5; grant burn within 5% of plan",
         "৫ দিনের মধ্যে হিসাব বন্ধ; অনুদান ব্যয় পরিকল্পনার ৫% মধ্যে",
         "Posts the CFE ledger, TDS and VAT entries for the pilot",
         "cloudflare-worker", "daily 02:00", "supervised",
         ["pilot_summary", "arrears_register", "policy_lookup"], "human:cfo",
         "Accounts team (6)"),

        ("HR", "People & Agent Operations", "জনবল ও এজেন্ট পরিচালনা", "support", "CEO",
         "Every agent seat has an owner and a passing eval",
         "প্রতিটি এজেন্ট আসনের মালিক ও উত্তীর্ণ মূল্যায়ন আছে",
         "Provisions agent seats, tracks eval scores, retires failing agents",
         "github-actions", "on-commit", "supervised",
         ["org_chart", "org_lookup"], "human:ceo",
         "HR team (4)"),

        ("IT", "Platform & Agent Runtime", "প্ল্যাটফর্ম ও এজেন্ট রানটাইম", "support", "CEO",
         "Platform uptime >= 99.5%; no open critical CVE",
         "প্ল্যাটফর্ম আপটাইম >= ৯৯.৫%; খোলা ক্রিটিক্যাল সিভিই নেই",
         "Operates grihosti.xyz, the Workers and the agent kernel",
         "cloudflare-worker", "continuous", "autonomous",
         ["org_chart", "policy_lookup"], "human:cto",
         "IT team (5)"),

        ("PRC", "Procurement", "ক্রয়", "support", "CFO",
         "100% of above-threshold buys through RFQ",
         "সীমার ঊর্ধ্বে সব ক্রয় আরএফকিউ-এর মাধ্যমে",
         "Runs RFQ scoring and the vendor portal",
         "cloudflare-worker", "on-demand", "human-approval",
         ["policy_lookup", "org_lookup"], "human:cfo",
         "Procurement team (3)"),

        ("SCM", "Supply Chain & Aid Logistics", "সরবরাহ শৃঙ্খল ও সহায়তা লজিস্টিকস", "support", "CPO",
         "In-kind distribution reconciled within 48 hours",
         "কাঠামো বিতরণ ৪৮ ঘণ্টায় মিলানো",
         "Reconciles in-kind habilitation kits",
         "cloudflare-worker", "daily", "supervised",
         ["pilot_summary", "house_breakdown"], "human:cpo",
         "Logistics team (3)"),

        ("LGL", "Legal & Governance Compliance", "আইন ও গভর্ন্যান্স কমপ্লায়েন্স", "support", "SEC",
         "Zero unresolved statutory notices",
         "শূন্য অমীমাংসিত বিধিগত নোটিশ",
         "Checks agreements against the BD rule corpus; never gives advice",
         "cloudflare-worker", "on-demand", "human-approval",
         ["policy_lookup", "org_lookup"], "human:counsel",
         "Legal team (3)"),

        ("COM", "Corporate Communications", "কর্পোরেট যোগাযোগ", "support", "CEO",
         "All public claims carry a source",
         "সব প্রকাশ্য দাবির সূত্র থাকে",
         "Drafts the transparency report; every claim must cite a file",
         "cloudflare-worker", "monthly", "human-approval",
         ["pilot_summary", "policy_lookup"], "human:ceo",
         "Communications team (2)"),

        ("GOV", "Government & Institutional Relations", "সরকার ও প্রাতিষ্ঠানিক সম্পর্ক", "support", "CEO",
         "Active MoU / registration renewals current",
         "সক্রিয় সমঝোতা স্মারক / নিবন্ধন হালনাগাদ",
         "Tracks MoU and registration renewal dates",
         "github-actions", "weekly", "supervised",
         ["policy_lookup", "org_chart"], "human:ceo",
         "Government relations (2)"),

        ("MKT", "Marketing & Public Advocacy", "বাজারজাতকরণ ও জনসমর্থন", "support", "CEO",
         "Cost per qualified applicant within plan",
         "যোগ্য আবেদনপ্রতি ব্যয় পরিকল্পনার মধ্যে",
         "Runs the applicant funnel for the pilot",
         "cloudflare-worker", "daily", "supervised",
         ["pilot_summary", "house_breakdown"], "human:ceo",
         "Marketing team (3)"),

        ("OPS", "Program Operations", "কর্মসূচি পরিচালনা", "mission", "CPO",
         "Household visit completed within SLA; arrears < 8% of billed",
         "এসএলএর মধ্যে পরিবার পরিদর্শন; বকেয়া বিলের ৮% এর নিচে",
         "Day-to-day owner of all 100 households",
         "cloudflare-worker", "hourly", "supervised",
         ["pilot_query", "household_lookup", "arrears_register", "risk_register"], "human:case-worker",
         "Operations team (9)"),

        ("PMO", "Project Management Office", "প্রকল্প ব্যবস্থাপনা কার্যালয়", "mission", "CPO",
         "Milestone slippage <= 10 days",
         "মাইলস্টোন বিলম্ব <= ১০ দিন",
         "Tracks the 30-day MVP and pilot milestones",
         "github-actions", "daily", "autonomous",
         ["org_chart", "pilot_summary"], "human:cpo",
         "PMO (3)"),

        ("FND", "Fundraising & Donor Relations", "অনুদান ও দাতা সম্পর্ক", "mission", "CEO",
         "Donor reporting submitted before deadline",
         "দাতা প্রতিবেদন সময়সীমার আগে দাখিল",
         "Assembles donor reports from the ledger",
         "cloudflare-worker", "monthly", "human-approval",
         ["pilot_summary", "policy_lookup"], "human:ceo",
         "Fundraising team (3)"),

        ("MER", "Monitoring, Evaluation & Research", "পরিবীক্ষণ, মূল্যায়ন ও গবেষণা", "mission", "CPO",
         "Indicator data verified monthly; evaluation on schedule",
         "সূচক তথ্য মাসিক যাচাই; মূল্যায়ন সময়সূচি অনুযায়ী",
         "Verifies graduation and recomputes risk scores",
         "cloudflare-worker", "weekly", "supervised",
         ["pilot_summary", "risk_register", "pilot_query"], "human:cpo",
         "M&E team (4)"),

        ("HAB", "Habilitation Programme Unit", "হ্যাবিলিটেশন কর্মসূচি ইউনিট", "mission", "CPO",
         "Household habilitation plan active for 100% of enrolled",
         "নিবন্ধিত ১০০% পরিবারের সক্রিয় হ্যাবিলিটেশন পরিকল্পনা",
         "Designs the five habilitation tracks and per-household plans",
         "cloudflare-worker", "weekly", "human-approval",
         ["pilot_query", "household_lookup", "policy_lookup"], "human:cpo",
         "Programme unit (6)"),
    ]

    agents = []
    for (code, en, bn, typ, parent, kpi_en, kpi_bn, scope,
         runtime, schedule, autonomy, tools, escalates, replaces) in d:
        agents.append({
            "code": code,
            "name_en": en,
            "name_bn": bn,
            "type": typ,
            "reports_to": parent,
            "kpi_en": kpi_en,
            "kpi_bn": kpi_bn,
            "pilot_scope": scope,
            "agent": {
                "status": "specified",
                "runtime": runtime,
                "schedule": schedule,
                "autonomy": autonomy,
                "tools": tools,
                "escalates_to": escalates,
                "replaces": replaces,
            },
        })

    return {
        "generated": "2026-12-18",
        "source": "departments.txt — Non-Profit Hierarchy, restructured as an agent roster",
        "model": "agent-operated",
        "notice_en": "Every seat is held by an agent. No human staff are modelled. "
                     "Status is 'specified' throughout: this is the roster design, not a live deployment.",
        "notice_bn": "প্রতিটি আসন একটি এজেন্টের অধীনে। কোনো মানবকর্মী মডেল করা হয়নি। "
                     "সবগুলোর স্ট্যাটাস 'নির্ধারিত' — এটি রোস্টারের নকশা, চালু অবস্থা নয়।",
        "entity": {
            "legal_name": "SohaelTasneem Foundation",
            "legal_name_bn": "সোহেলতাসনীম ফাউন্ডেশন",
            "type": "non-profit company",
            "country": "Bangladesh",
            "project_id": "STFL-PRJ-2026-0001",
            "product": "গৃহস্থী ওএস",
            "domain": "grihosti.xyz",
        },
        "runtimes": [
            {"id": "cloudflare-worker", "en": "Cloudflare Worker", "bn": "ক্লাউডফ্লেয়ার ওয়ার্কার",
             "note_en": "Runs at the edge, on a schedule or on request.",
             "note_bn": "এজে চলে, সময়সূচি বা অনুরোধে।"},
            {"id": "github-actions", "en": "GitHub Actions", "bn": "গিটহাব অ্যাকশনস",
             "note_en": "Runs on commit or on a cron, with the repo as its workspace.",
             "note_bn": "কমিট বা ক্রনে চলে, রিপোই তার কর্মক্ষেত্র।"},
            {"id": "local-kernel", "en": "Local kernel", "bn": "লোকাল কার্নেল",
             "note_en": "The in-browser tool-calling kernel on this site.",
             "note_bn": "এই সাইটের ব্রাউজার-ভিত্তিক টুল-কলিং কার্নেল।"},
        ],
        "autonomy_levels": [
            {"id": "autonomous", "en": "Autonomous", "bn": "স্বায়ত্তশাসিত",
             "note_en": "Acts, then reports. No human in the loop.",
             "note_bn": "কাজ করে, পরে জানায়। কোনো মানুষ মাঝখানে নেই।"},
            {"id": "supervised", "en": "Supervised", "bn": "তত্ত্বাবধানে",
             "note_en": "Acts, but a human reviews the batch within 24 hours.",
             "note_bn": "কাজ করে, তবে ২৪ ঘণ্টার মধ্যে একজন মানুষ ব্যাচ পর্যালোচনা করেন।"},
            {"id": "human-approval", "en": "Human approval", "bn": "মানুষের অনুমোদন",
             "note_en": "Drafts only. Nothing happens until a human approves.",
             "note_bn": "শুধু খসড়া করে। মানুষ অনুমোদন না দিলে কিছু হয় না।"},
        ],
        "agents": agents,
    }


def build_kb() -> dict:
    """Policy facts the agent may cite. Every entry traces to a repo document."""
    return {
        "generated": "2026-12-18",
        "note": "Only facts that already exist in this repository. The agent must not invent policy.",
        "facts": [
            {"id": "FEE-01", "topic": "service_fee", "bn": "প্ল্যাটফর্ম সার্ভিস চার্জ মাসিক ভাড়ার ১২%। এতে চুক্তি, রসিদ, সাপোর্ট ও পেমেন্ট অন্তর্ভুক্ত।", "en": "Platform service fee is 12% of monthly rent, covering contracts, receipts, support and payments.", "source": "study/22_DOC_04_CHATBOT_FLOW.md"},
            {"id": "DEP-01", "topic": "deposit", "bn": "জামানত সাধারণত এক মাসের ভাড়া; কিছু বাড়িওয়ালা জামানত ছাড়াও দেন।", "en": "Deposit is usually one month's rent; some landlords offer zero-deposit units.", "source": "study/22_DOC_04_CHATBOT_FLOW.md"},
            {"id": "DEP-02", "topic": "escrow", "bn": "জামানত ১৪ দিনের মধ্যে ফেরত দেওয়ার এসক্রো নিয়ম প্রযোজ্য।", "en": "A 14-day escrow refund rule applies to deposits.", "source": "index.html footer / cfe/db/schema.sql"},
            {"id": "TRM-01", "topic": "lease_term", "bn": "চুক্তির মেয়াদ ১, ৩, ৬ বা ১২ মাস; কম মেয়াদে মাসিক ভাড়া কিছুটা বেশি হতে পারে।", "en": "Lease terms are 1, 3, 6 or 12 months; shorter terms may cost slightly more.", "source": "study/22_DOC_04_CHATBOT_FLOW.md"},
            {"id": "PAY-01", "topic": "payment", "bn": "বিকাশ, নগদ অথবা যেকোনো কার্ডে পেমেন্ট করা যায়।", "en": "Payment by bKash, Nagad or any card.", "source": "study/22_DOC_04_CHATBOT_FLOW.md"},
            {"id": "NOT-01", "topic": "notice", "bn": "৩০ দিনের নোটিশ সুরক্ষা প্রযোজ্য।", "en": "30-day notice protection applies.", "source": "index.html footer"},
            {"id": "UTL-01", "topic": "utilities", "bn": "ডিপিডিসি / ওয়াসা ট্যারিফ লক — সরকারি ট্যারিফেই বিল।", "en": "DPDC / WASA tariff lock — bills follow the official tariff.", "source": "index.html footer"},
            {"id": "KYC-01", "topic": "kyc", "bn": "প্রতিটি পক্ষকে এনআইডি দিয়ে যাচাই করতে হয়; বাড়িওয়ালাকে ই-পর্চা বা মিউটেশন দিয়ে মালিকানা প্রমাণ করতে হয়।", "en": "Every party verifies with NID; a landlord proves title via e-Porcha or mutation record.", "source": "study/05_RULES_02_BUSINESS_RULES_BD.md (BD-KYC-01, BD-KYC-04)"},
            {"id": "PLT-01", "topic": "platform_role", "bn": "গৃহস্থী একটি নিয়ন্ত্রিত মার্কেটপ্লেস ও রেকর্ড-রক্ষক — ভাড়ার পক্ষ নয়, দালাল বা বীমাকারীও নয়।", "en": "গৃহস্থী ওএস is a governed marketplace and record-keeper — not a party to the tenancy, not a broker or insurer.", "source": "study/05_RULES_02_BUSINESS_RULES_BD.md (BD-PLT-01, BD-PLT-02)"},
            {"id": "PLT-02", "topic": "grievance", "bn": "ডিজিটাল কমার্স অপারেশন গাইডলাইন ২০২১ অনুযায়ী অভিযোগ কর্মকর্তার নাম, যোগাযোগ ও সাড়া দেওয়ার সময়সীমা প্রকাশ করতে হয়।", "en": "Per the Digital Commerce Operation Guidelines 2021, a grievance officer's name, contact and response SLA must be published.", "source": "study/05_RULES_02_BUSINESS_RULES_BD.md (BD-PLT-08)"},
            {"id": "LAW-01", "topic": "governing_law", "bn": "প্রযোজ্য আইন বাংলাদেশ; বিরোধে বাংলাদেশের আদালতের একচেটিয়া এখতিয়ার, তবে আরবিট্রেশন আইন ২০০১ অনুযায়ী সালিশি বেছে নেওয়া যায়।", "en": "Governing law is Bangladesh; courts have exclusive jurisdiction unless arbitration under the Arbitration Act 2001 is elected.", "source": "study/05_RULES_02_BUSINESS_RULES_BD.md (BD-PLT-05, BD-PLT-06)"},
            {"id": "LAW-02", "topic": "rent_law", "bn": "প্রিমাইস রেন্ট কন্ট্রোল অ্যাক্ট ১৯৯১ ও আইসিটি অ্যাক্ট ২০০৬ অনুসরণ করা হয়।", "en": "The site states compliance with the Premises Rent Control Act 1991 and the ICT Act 2006.", "source": "index.html footer"},
            {"id": "HAB-01", "topic": "habilitation", "bn": "হ্যাবিলিটেশন পাইলটে পাঁচটি ট্র্যাক: জীবিকা, দক্ষতা, স্বাস্থ্য, আইনি সহায়তা ও শিক্ষা।", "en": "The habilitation pilot runs five tracks: livelihood, skills, health, legal aid and education.", "source": "company/data/pilot.json"},
            {"id": "HAB-02", "topic": "habilitation", "bn": "প্রতি পরিবারের ১৮০ দিনে একবার পর্যালোচনা হয়; ভর্তুকি ধাপে ধাপে কমানো হয়।", "en": "Each household is reviewed every 180 days; subsidy is tapered in steps.", "source": "company/data/pilot.json"},
            {"id": "HAB-03", "topic": "habilitation", "bn": "কেস-ওয়ার্কার প্রতি সর্বোচ্চ ১২টি পরিবার দেখেন (এইচআর সূচক)।", "en": "A case worker handles at most 12 households (HR KPI).", "source": "company/data/org.json"},
        ],
        "refusals": [
            {"topic": "legal_advice", "bn": "আমি আইনি পরামর্শ দিতে পারি না। আইনি সনদ পাতায় টেমপ্লেট আছে, আর জটিল বিষয়ে LGL বিভাগের সাথে কথা বলুন।", "en": "I cannot give legal advice. The Legal Certificates page has templates; for complex matters speak to the LGL department."},
            {"topic": "personal_data", "bn": "আমি কোনো ব্যক্তির এনআইডি, ফোন নম্বর বা ঠিকানা প্রকাশ করি না।", "en": "I do not disclose any person's NID, phone number or address."},
            {"topic": "money_advice", "bn": "আমি বিনিয়োগ বা আর্থিক পরামর্শ দিই না; শুধু প্ল্যাটফর্মের প্রকাশিত নিয়ম জানাই।", "en": "I do not give investment or financial advice; I only state the platform's published rules."},
        ],
    }


def _uniq(seq):
    """Ordered de-duplication. Keeps the first occurrence."""
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


# Column order for the compact record rows. The hydrator in js/agent.js reads
# this list from the file, so the two can never drift apart.
COLS = [
    "house", "head_bn", "head_en", "unit", "status", "track", "members",
    "rent", "subsidy", "share", "deposit", "arrears", "risk", "worker",
    "dept", "started", "review", "milestones", "notes",
]


def compact_pilot(pilot: dict) -> dict:
    """Normalise the pilot into a compact, self-describing form.

    Three things were costing most of the file:

      * Bilingual labels repeated on every record. There are 5 statuses, 5
        tracks, 6 zones and 8 case notes, but each was written out 100 times.
        Bengali is 3 bytes per character in UTF-8, so `notes_bn` alone was
        14 KB of the 112 KB.
      * `id` and `household` are derivable from position, so they are not
        stored at all.
      * Pretty-printing (indent=1) added ~17%.

    Labels now live once in `lookups` and records reference them by index.
    """
    recs = pilot["records"]

    houses = _uniq((r["house_id"], r["zone_bn"], r["zone_en"]) for r in recs)
    statuses = _uniq((r["status"], r["status_bn"], r["status_en"]) for r in recs)
    tracks = _uniq((r["track"], r["track_bn"], r["track_en"]) for r in recs)
    notes = _uniq((r["notes_bn"], r["notes_en"]) for r in recs)
    depts = _uniq(r["department"] for r in recs)

    h_ix = {h[0]: i for i, h in enumerate(houses)}
    s_ix = {s[0]: i for i, s in enumerate(statuses)}
    t_ix = {t[0]: i for i, t in enumerate(tracks)}
    n_ix = {(n[0], n[1]): i for i, n in enumerate(notes)}
    d_ix = {d: i for i, d in enumerate(depts)}

    rows = []
    for r in recs:
        m = r["milestones"]
        rows.append([
            h_ix[r["house_id"]],
            r["head_name_bn"],
            r["head_name_en"],
            r["unit"],
            s_ix[r["status"]],
            t_ix[r["track"]],
            r["members"],
            r["monthly_rent"],
            r["subsidy"],
            r["tenant_share"],
            r["deposit_held"],
            r["arrears"],
            r["risk_score"],
            r["case_worker"],
            d_ix[r["department"]],
            r["started"],
            r["review_due"],
            [m["income"], m["training"], m["health"], m["legal"]],
            n_ix[(r["notes_bn"], r["notes_en"])],
        ])

    return {
        "v": 2,
        "generated": pilot["generated"],
        "synthetic": True,
        "notice_bn": pilot["notice_bn"],
        "notice_en": pilot["notice_en"],
        "programme": pilot["programme"],
        "cols": COLS,
        "lookups": {
            "houses": [{"id": h[0], "bn": h[1], "en": h[2]} for h in houses],
            "statuses": [{"k": s[0], "bn": s[1], "en": s[2]} for s in statuses],
            "tracks": [{"k": t[0], "bn": t[1], "en": t[2]} for t in tracks],
            "notes": [{"bn": n[0], "en": n[1]} for n in notes],
            "departments": depts,
        },
        "records": rows,
    }


def build_summary(pilot: dict) -> dict:
    """Pre-computed aggregates for the overview page.

    index.html only ever shows totals, so it should not download 100 records
    to add them up. This file is ~2 KB and is generated from the same records
    in the same run, so it cannot drift; test_agent.js asserts it matches.
    """
    recs = pilot["records"]

    def total(key):
        return sum(r[key] for r in recs)

    def group(key):
        out = {}
        for r in recs:
            out.setdefault(r[key], []).append(r)
        return out

    by_status = group("status")
    by_house = group("house_id")
    by_track = group("track")

    return {
        "generated": pilot["generated"],
        "households": len(recs),
        "members": total("members"),
        "rent": total("monthly_rent"),
        "subsidy": total("subsidy"),
        "tenantShare": total("tenant_share"),
        "arrears": total("arrears"),
        "deposit": total("deposit_held"),
        "arrearsCount": sum(1 for r in recs if r["arrears"] > 0),
        "highRisk": sum(1 for r in recs if r["risk_score"] >= 0.6),
        "avgRisk": round(sum(r["risk_score"] for r in recs) / len(recs), 4),
        "byStatus": [
            {"k": k, "bn": v[0]["status_bn"], "en": v[0]["status_en"], "n": len(v)}
            for k, v in by_status.items()
        ],
        "byHouse": [
            {
                "id": k, "bn": v[0]["zone_bn"], "en": v[0]["zone_en"], "n": len(v),
                "members": sum(r["members"] for r in v),
                "rent": sum(r["monthly_rent"] for r in v),
                "subsidy": sum(r["subsidy"] for r in v),
                "arrears": sum(r["arrears"] for r in v),
            }
            for k, v in sorted(by_house.items(), key=lambda kv: -len(kv[1]))
        ],
        "byTrack": [
            {
                "k": k, "bn": v[0]["track_bn"], "en": v[0]["track_en"], "n": len(v),
                "members": sum(r["members"] for r in v),
            }
            for k, v in by_track.items()
        ],
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pilot = build_pilot()

    payloads = (
        ("pilot.json", compact_pilot(pilot)),
        ("summary.json", build_summary(pilot)),
        ("org.json", build_roster()),
        ("kb.json", build_kb()),
    )

    total = 0
    for name, payload in payloads:
        p = OUT / name
        # Minified: no indent, no spaces. The generator is the readable source.
        text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        p.write_text(text + "\n", encoding="utf-8")
        size = p.stat().st_size
        total += size
        print(f"wrote {str(p.relative_to(OUT.parent.parent)):28} {size:>8,} bytes")
    print(f"{'total':28} {total:>8,} bytes")


if __name__ == "__main__":
    main()
