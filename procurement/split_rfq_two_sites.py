"""
Split the combined two-site RFQ workbook into two independent single-site RFQ
quotation workbooks.

Source : RFQ_Two_Elevated_Modular_Container_Homes_Two_Locations.xlsx
Outputs: RFQ_Site_A_Elevated_Modular_Container_Home.xlsx
         RFQ_Site_B_Elevated_Modular_Container_Home.xlsx

Each output keeps the original styling (fonts, fills, borders, widths, print
setup, logo) and carries only the columns / clauses / rows that belong to its
own site.
"""

import re
import shutil
from pathlib import Path

import openpyxl

SRC = Path(
    r"C:\Users\ShoebTahseen\Downloads"
    r"\RFQ_Two_Elevated_Modular_Container_Homes_Two_Locations.xlsx"
)
OUT_DIR = Path(r"C:\Users\ShoebTahseen\Downloads")

BN = {"A": "এ", "B": "বি"}

# --------------------------------------------------------------------------- #
# Per-site location data.
# Site A verified 22 Dec 2026: Google Maps place "Sector 10, Purbachal New Town
# Project, Bangladesh" -> 23.8427953 N, 90.4997973 E (OSM quarter node
# 23.8422909 N, 90.5010093 E; OSM "Road No. 107" in Sector 10 at 23.8407 N,
# 90.5023 E). Plot 013 / Road 107B itself is not individually mapped in either
# dataset, so the exact plot corner still has to be set out on site.
# --------------------------------------------------------------------------- #
SITES = {
    "A": {
        "confirmed": True,
        "address_en": (
            "Plot 013, Road 107B, Sector 10 (Hararbari), Purbachal New Town,\n"
            "Dhaka 1460, Bangladesh"
        ),
        "address_bn": "প্লট ০১৩, রাস্তা ১০৭বি, সেক্টর ১০, পূর্বাচল নতুন শহর, ঢাকা ১৪৬০",
        "coord": "23.8428° N, 90.4998° E (Sector 10 centroid — set-out plot corner)",
        "country": "Bangladesh",
        "district": "Dhaka District · Dhaka North City Corporation",
        "authority": "RAJUK (Rajdhani Unnayan Kartripakkha)",
        "currency": "BDT",
        "currency_name": "Bangladeshi Taka (BDT)",
        "numfmt": '"৳"#,##0.00',
        "code": "BNBC 2020 · RAJUK Building Rules",
        "code_bn": "BNBC ২০২০ ও রাজউক ভবন বিধি",
        "land": "Plot area per RAJUK allotment (confirm)",
        "offgrid": False,
    },
    # Site B verified 22 Dec 2026: Google Maps place "Barotopa Bazar"
    # (Mawna, Sreepur, Gazipur) -> 24.2108915 N, 90.3799331 E. OSM reverse
    # geocode of that point returns road Z3024, Sreepur Upazila, Gazipur
    # District. A second pin near 24.3176 N, 90.4380 E is labelled "kaoraid"
    # union and is NOT the Maona bazaar, so it was rejected.
    # 100 decimal = 4,356 sq ft x 100 = 1 acre = 4,046.86 m².
    "B": {
        "confirmed": True,
        "address_en": (
            "Land adjoining Barotopa Bazar, Mawna Union, Sreepur Upazila,\n"
            "Gazipur District, Bangladesh"
        ),
        "address_bn": "বারোতোপা বাজার সংলগ্ন, মাওনা ইউনিয়ন, শ্রীপুর উপজেলা, গাজীপুর জেলা",
        "coord": "24.2109° N, 90.3799° E (Barotopa Bazar — set-out plot corner)",
        "country": "Bangladesh",
        "district": "Gazipur District · Sreepur Upazila · Mawna Union",
        "authority": "Sreepur Upazila Parishad / Mawna Union Parishad (outside RAJUK area)",
        "currency": "BDT",
        "currency_name": "Bangladeshi Taka (BDT)",
        "numfmt": '"৳"#,##0.00',
        "code": "BNBC 2020 · local upazila building rules",
        "code_bn": "BNBC ২০২০ ও প্রযোজ্য স্থানীয় ভবন বিধি",
        "land": "100 decimal ≈ 4,047 m² (1 acre)",
        "offgrid": True,
    },
}

# Off-grid power and water scope items, inserted into the Site B BOQ.
OFFGRID_ITEMS = [
    ("J01", "Power — off-grid", "Per unit",
     "Solar PV array sized for the unit load; state panel count, rating and "
     "yield (kWh/day)", "unit"),
    ("J02", "Power — off-grid", "Per unit",
     "Battery bank, inverter/charger, charge controller and protection; state "
     "autonomy (days) and capacity (kWh)", "unit"),
    ("J03", "Power — off-grid", "Per unit",
     "Internal AC/DC distribution, earthing, surge protection and metering for "
     "the off-grid supply", "unit"),
    ("J04", "Water — off-grid", "Per unit",
     "On-site water source (tube well / borehole) with pump and yield test; "
     "state depth and yield (L/hr)", "unit"),
    ("J05", "Water — off-grid", "Per unit",
     "Water treatment (filtration / disinfection) sized to potable demand; "
     "state treatment train and quality standard", "unit"),
    ("J06", "Water — off-grid", "Per unit",
     "Overhead or ground storage tank, booster pump and distribution to the "
     "unit; state capacity (L) and pressure", "unit"),
    ("J07", "Water — off-grid", "Per unit",
     "Wastewater / septic and soakaway system serving the unit; state capacity "
     "and discharge arrangement", "unit"),
    ("J08", "Power — grid alternative", "Per site",
     "Alternative grid connection / net-metering option if available — state "
     "whether offered and the cost", "site"),
]

# Fixed row numbers in the source Priced BOQ sheet.
BOQ_ROW_ITEMS = 5      # first item row
BOQ_ROW_LAST_ITEM = 39  # last item row
BOQ_ROW_SUBTOTAL = 40
BOQ_ROW_LAST_TOTAL = 44


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def unmerge_all(ws):
    for rng in list(ws.merged_cells.ranges):
        ws.unmerge_cells(str(rng))


def set_widths(ws, widths):
    for col in list(ws.column_dimensions.keys()):
        del ws.column_dimensions[col]
    for col, w in widths.items():
        ws.column_dimensions[col].width = w


def merge(ws, ref):
    ws.merge_cells(ref)


def copy_row_style(ws, src_row, dst_row, max_col):
    """Copy values-free cell styling (and row height) from one row to another."""
    from copy import copy
    for c in range(1, max_col + 1):
        s = ws.cell(row=src_row, column=c)
        d = ws.cell(row=dst_row, column=c)
        if s.has_style:
            d._style = copy(s._style)
    h = ws.row_dimensions[src_row].height
    if h is not None:
        ws.row_dimensions[dst_row].height = h


def shift_rows_down(ws, start_row, end_row, n, max_col):
    """Move rows [start_row..end_row] down by n, keeping values and styles."""
    from copy import copy
    for r in range(end_row, start_row - 1, -1):
        for c in range(1, max_col + 1):
            src = ws.cell(row=r, column=c)
            dst = ws.cell(row=r + n, column=c)
            dst.value = src.value
            if src.has_style:
                dst._style = copy(src._style)
            src.value = None
        h = ws.row_dimensions[r].height
        if h is not None:
            ws.row_dimensions[r + n].height = h


def renumber(ws, first_row, pattern, fmt):
    """Renumber column A sequentially for rows matching `pattern`."""
    n = 1
    r = first_row
    while True:
        val = ws.cell(row=r, column=1).value
        if val is None and ws.cell(row=r, column=2).value is None:
            break
        if isinstance(val, str) and re.match(pattern, val):
            ws.cell(row=r, column=1).value = fmt.format(n)
            n += 1
        r += 1


# --------------------------------------------------------------------------- #
# sheet builders
# --------------------------------------------------------------------------- #
def build_summary(ws, site):
    unmerge_all(ws)
    ws.delete_cols(5, 2)  # drop Site B + Combined columns
    set_widths(ws, {"A": 34, "B": 26, "C": 26, "D": 34})

    L, LB = site, BN[site]
    S = SITES[site]

    ws["A1"] = (
        f"RFQ Summary — Elevated Modular Container Home · Site {L}\n"
        f"উঁচুতে স্থাপিত মডুলার কনটেইনার বাসা — দরপত্রের সারসংক্ষেপ · সাইট {LB}"
    )
    if S["confirmed"]:
        ws["A2"] = (
            f"One 40 ft High Cube unit · Site {L} · preliminary elevation 1.0 m · "
            f"{S['currency']} pricing basis · {S['authority']}\n"
            f"একটি ৪০ ফুট হাই-কিউব ইউনিট · সাইট {LB} · প্রাথমিক উচ্চতা ১.০ মিটার · "
            f"{S['currency']} মুদ্রা · {S['authority']}"
        )
    else:
        ws["A2"] = (
            f"One 40 ft High Cube unit · Site {L} · preliminary elevation 1.0 m · "
            f"RM pricing basis (jurisdiction to confirm)\n"
            f"একটি ৪০ ফুট হাই-কিউব ইউনিট · সাইট {LB} · প্রাথমিক উচ্চতা ১.০ মিটার · "
            f"RM মুদ্রা (অধিক্ষেত্র নিশ্চিত করতে হবে)"
        )

    # --- project information block: A/B = package, C/D = this site ----------
    ws["A4"] = "Project information\nপ্রকল্পের তথ্য"
    ws["B4"] = "Value\nমান"
    ws["C4"] = "Site information\nসাইটের তথ্য"
    ws["D4"] = "Value\nমান"

    loc_en = S["address_en"].replace("\n", " ")
    if S["offgrid"]:
        pkg = "1 elevated modular home\n1 off-grid (100% self-sufficient) home\nএকটি উঁচু মডুলার বাসা"
        utilities = "Off-grid — 100% self-sufficient power & water\nসম্পূর্ণ স্বনির্ভর বিদ্যুৎ ও পানি"
    else:
        pkg = "1 elevated modular home\nএকটি উঁচু মডুলার বাসা"
        utilities = "TBC on site visit\nসাইট পরিদর্শনে নিশ্চিত হবে"
    info = [
        ("Package", pkg, "Site", f"Site {L} · {loc_en}"),
        ("Module", "40 ft High Cube",
         "Coordinates (GPS)", S["coord"]),
        ("Occupancy", "1–3 persons",
         "Local authority", S["authority"]),
        ("Elevation", "Approx. 1.0 m above ground",
         "Design code", S["code"]),
        ("Land area", S["land"],
         "Floor area", "Approx. 29.7 m²"),
        ("Currency", S["currency_name"],
         "Power / water", utilities),
    ]
    for i, (a, b, c, d) in enumerate(info):
        r = 5 + i
        ws.cell(row=r, column=1).value = a
        ws.cell(row=r, column=2).value = b
        ws.cell(row=r, column=3).value = c
        ws.cell(row=r, column=4).value = d
    ws.row_dimensions[5].height = 44
    ws.row_dimensions[7].height = 28
    ws.row_dimensions[9].height = 28

    # --- commercial comparison (single site) --------------------------------
    ws["A12"] = "Cost summary\nখরচের সারাংশ"
    ws["B12"] = f"Site {L} ({S['currency']})"
    ws["C12"] = "Bidder response"
    ws["D12"] = "Notes"

    ws["A13"] = "Subtotal before contingency"
    ws["B13"] = "='Priced BOQ'!H40"
    ws["C13"] = None
    ws["D13"] = None

    ws["A14"] = "Contingency"
    ws["B14"] = "Bidder to enter"
    ws["C14"] = "State percentage"
    ws["A15"] = "Taxes / duties"
    ws["B15"] = "Bidder to enter"
    ws["C15"] = "Separate line"
    ws["A16"] = "Permits / statutory fees"
    ws["B16"] = "Bidder to enter"
    ws["C16"] = "State included / excluded"
    ws["A17"] = "Grand total"
    ws["B17"] = "Bidder to enter"
    ws["C17"] = "Firm offer"

    # --- bidder declarations -------------------------------------------------
    ws["A21"] = f"Site {L} completion period"
    ws["A22"] = "Foundation / sub-structure period"
    ws["B22"] = "_____ calendar days"
    ws["A28"] = "Quotation reference / date"
    ws["B28"] = "________________________________"

    if S["confirmed"]:
        ws["A29"] = (
            f"RFQ issue for Site {L} is preliminary and for obtaining comparable "
            f"quotations. Site: {loc_en} — jurisdiction and local authority "
            f"({S['authority']}) confirmed; plot boundaries, soil data, utility "
            f"availability and statutory approvals remain to be verified. Final "
            f"award and construction release require approved site-specific "
            f"drawings and engineering to {S['code']}.\n"
            f"সাইট {LB}-এর জন্য এই RFQ তুলনাযোগ্য দর সংগ্রহের জন্য প্রাথমিক। সাইট: "
            f"{S['address_bn']} — অধিক্ষেত্র ও স্থানীয় কর্তৃপক্ষ ({S['authority']}) "
            f"নিশ্চিত; প্লটের সীমানা, মাটির তথ্য, ইউটিলিটি ও বিধিবদ্ধ অনুমোদন যাচাই করা "
            f"বাকি। চূড়ান্ত কাজ প্রদান ও নির্মাণ শুরুর আগে {S['code']} অনুযায়ী "
            f"সাইটভিত্তিক অনুমোদিত ড্রয়িং ও প্রকৌশল নকশা লাগবে।"
        )
    else:
        ws["A29"] = (
            f"RFQ issue for Site {L} is preliminary and for obtaining comparable "
            "quotations. Site address, jurisdiction, soil data, utility availability "
            "and statutory requirements remain to be confirmed. Final award and "
            "construction release require approved site-specific drawings and "
            "engineering.\n"
            f"সাইট {LB}-এর জন্য এই RFQ তুলনাযোগ্য দর সংগ্রহের জন্য প্রাথমিক। সাইটের ঠিকানা, "
            "অধিক্ষেত্র, মাটির তথ্য, ইউটিলিটি ও বিধিবদ্ধ শর্ত নিশ্চিত করা বাকি। চূড়ান্ত কাজ "
            "প্রদান ও নির্মাণ শুরুর আগে সাইটভিত্তিক অনুমোদিত ড্রয়িং ও প্রকৌশল নকশা লাগবে।"
        )

    for ref in ["A1:D1", "A2:D2", "A11:D11", "A19:D19", "A29:D30",
                "B20:D20", "B21:D21", "B22:D22", "B23:D23", "B24:D24",
                "B25:D25", "B26:D26", "B27:D27", "B28:D28"]:
        merge(ws, ref)

    ws.print_area = "A1:D30"


def build_terms(ws, site):
    L, LB = site, BN[site]

    ws["A1"] = (
        f"REQUEST FOR QUOTATION (RFQ) — ELEVATED MODULAR CONTAINER HOME · SITE {L}\n"
        f"দরপত্র আহ্বান — মাটি থেকে উঁচুতে স্থাপিত মডুলার কনটেইনার বাসা · সাইট {LB}"
    )
    ws["A2"] = (
        f"One turnkey residential unit · Site {L} · 40 ft High Cube · "
        "Preliminary procurement issue\n"
        f"একটি পূর্ণাঙ্গ আবাসিক ইউনিট · সাইট {LB} · ৪০ ফুট হাই-কিউব · প্রাথমিক দরপত্র"
    )

    def setc(row, text):
        ws.cell(row=row, column=3).value = text

    setc(5, (
        f"Turnkey design, supply, fabrication/modification, delivery, foundation, "
        f"installation, testing and handover for one complete elevated modular home "
        f"at Site {L}.\n"
        f"সাইট {LB}-তে একটি সম্পূর্ণ উঁচুতে স্থাপিত মডুলার বাসার নকশা, সরবরাহ, "
        "তৈরি/পরিবর্তন, পরিবহন, ভিত্তি, স্থাপন, পরীক্ষা ও হস্তান্তর একক টার্নকি "
        "চুক্তির আওতায়।"
    ))
    setc(6, (
        f"One 40 ft High Cube residential module at Site {L}, intended for 1–3 "
        "occupants with one bedroom, bathroom, kitchenette and living/dining space.\n"
        f"সাইট {LB}-তে একটি ৪০ ফুট হাই-কিউব আবাসিক মডিউল; ১–৩ জনের জন্য; একটি "
        "শয়নকক্ষ, বাথরুম, ছোট রান্নাঘর ও বসার/খাওয়ার স্থান।"
    ))
    setc(8, (
        f"Submit one priced schedule for Site {L}. Show quantities, unit rates, "
        "taxes, transport, craneage, permits, utilities and exclusions separately.\n"
        f"সাইট {LB}-এর একটি দরসূচি দিতে হবে। পরিমাণ, একক দর, কর, পরিবহন, ক্রেন, "
        "অনুমতি, ইউটিলিটি ও বাদ থাকা খরচ আলাদা দেখাতে হবে।"
    ))
    setc(16, (
        f"A bidder shall inspect Site {L} before final pricing, verify access for "
        "trucks/cranes, ground levels, drainage, utilities, setbacks and working "
        "space. Record site-specific assumptions in the offer.\n"
        f"চূড়ান্ত দর দেওয়ার আগে সাইট {LB} পরিদর্শন করে ট্রাক/ক্রেন প্রবেশ, ভূমির স্তর, "
        "ড্রেনেজ, ইউটিলিটি, সেটব্যাক ও কাজের জায়গা যাচাই করতে হবে।"
    ))
    setc(17, (
        "Submit one technical proposal and one commercial proposal, with the "
        f"Site {L} pricing schedule. State offer validity, completion period, "
        "proposed payment milestones and warranty terms.\n"
        f"একটি কারিগরি ও একটি বাণিজ্যিক প্রস্তাব দিন; সাইট {LB}-এর দরসূচি থাকবে। দর "
        "কার্যকারিতা, কাজের সময়, প্রস্তাবিত পেমেন্ট ধাপ ও ওয়ারেন্টি উল্লেখ করুন।"
    ))

    ws["B20"] = "Award\nকাজ প্রদান"
    setc(20, (
        "The Employer reserves the right to omit an item, seek clarification or "
        "reject any/all offers in accordance with applicable procurement rules.\n"
        "প্রযোজ্য ক্রয়বিধি অনুযায়ী প্রতিষ্ঠান কোনো আইটেম বাদ দিতে, ব্যাখ্যা চাইতে বা "
        "দর বাতিল করতে পারবে।"
    ))

    S = SITES[site]
    if S["confirmed"]:
        setc(24, (
            "Pricing currency for this issue is Bangladeshi Taka (BDT). Prices are "
            f"exclusive of VAT and taxes unless stated; quote VAT, source tax and "
            "any other applicable tax separately and state whether each rate "
            "includes delivery and installation.\n"
            "এই RFQ-তে মুদ্রা বাংলাদেশি টাকা (BDT)। উল্লেখ না থাকলে দর মূল্য সংযোজন কর "
            "ও কর ছাড়া; ভ্যাট, উৎস কর ও প্রযোজ্য অন্যান্য কর আলাদা দেখান এবং দরে "
            "পরিবহন/স্থাপন অন্তর্ভুক্ত কি না জানান।"
        ))
        if S["offgrid"]:
            site_text = (
                "The site is land adjoining Barotopa Bazar, Mawna Union, Sreepur "
                "Upazila, Gazipur District — 100 decimal (about 4,047 m² / 1 acre) "
                "of land developed as a single container home plot. The unit shall be "
                "100% self-sufficient in power and water: on-site solar PV with "
                "battery storage and inverter, and an on-site water source (tube well "
                "or borehole) with treatment, storage and pump. Confirm grid "
                "availability and net-metering options before pricing; the off-grid "
                "scope is the base requirement.\n"
                "সাইটটি বারোতোপা বাজার সংলগ্ন, মাওনা ইউনিয়ন, শ্রীপুর উপজেলা, গাজীপুর জেলা — "
                "১০০ ডেসিমেল (প্রায় ৪,০৪৭ বর্গমিটার / ১ একর) জমির ওপর একটি কন্টেইনার হাউস "
                "প্লট। ইউনিটটি বিদ্যুৎ ও পানিতে ১০০% স্বনির্ভর হতে হবে: সাইটে সোলার পিভি "
                "সহ ব্যাটারি স্টোরেজ ও ইনভার্টার, এবং সাইটে পানির উৎস (টিউবওয়েল বা "
                "বোরহোল) সঙ্গে পরিশোধন, সঞ্চয় ও পাম্প। দর দেওয়ার আগে গ্রিড সংযোগ ও "
                "নেট-মিটারিং সুবিধা যাচাই করুন; অফ-গ্রিড পরিধিই মূল শর্ত।"
            )
        else:
            site_text = (
                "The site is Plot 013, Road 107B, Sector 10 (Hararbari), Purbachal New "
                "Town, Dhaka 1460, Bangladesh — a RAJUK-planned township with a 30 ft "
                "(9.14 m) internal road network."
            )
        setc(25, (
            f"{site_text} Soil conditions, plot boundaries, access, utility points and "
            "authority requirements are not yet supplied. Bidder shall identify "
            "information required and avoid treating provisional quantities as final "
            "engineering quantities. Design to BNBC 2020 and applicable local "
            "building rules.\n"
            f"{S['address_bn']} — মাটির অবস্থা, প্লটের সীমানা, প্রবেশপথ, ইউটিলিটি পয়েন্ট ও "
            "কর্তৃপক্ষের শর্ত এখনো দেওয়া হয়নি। প্রয়োজনীয় তথ্য চিহ্নিত করুন; প্রাথমিক "
            "পরিমাণকে চূড়ান্ত প্রকৌশলগত পরিমাণ ভাববেন না। BNBC ২০২০ ও প্রযোজ্য স্থানীয় "
            "ভবন বিধি অনুযায়ী নকশা করতে হবে।"
        ))
    else:
        setc(24, (
            "Pricing currency for this issue is Malaysian Ringgit (RM), subject to "
            f"confirmation of the Site {L} jurisdiction. Quote taxes separately and "
            "state whether each rate includes delivery and installation.\n"
            f"এই RFQ-তে মুদ্রা মালয়েশিয়ান রিঙ্গিত (RM), তবে সাইট {LB}-এর দেশ/অধিক্ষেত্র "
            "নিশ্চিত করতে হবে। কর আলাদা দেখান এবং দরে পরিবহন/স্থাপন অন্তর্ভুক্ত কি না জানান।"
        ))
        setc(25, (
            f"Site {L} address, soil conditions, access, utility points and local "
            "authority requirements are not yet supplied. Bidder shall identify "
            "information required and avoid treating provisional quantities as final "
            "engineering quantities.\n"
            f"সাইট {LB}-এর ঠিকানা, মাটির অবস্থা, প্রবেশপথ, ইউটিলিটি পয়েন্ট ও স্থানীয় "
            "কর্তৃপক্ষের শর্ত এখনো দেওয়া হয়নি। প্রয়োজনীয় তথ্য চিহ্নিত করুন; প্রাথমিক "
            "পরিমাণকে চূড়ান্ত প্রকৌশলগত পরিমাণ ভাববেন না।"
        ))

    ws["A29"] = (
        f"RFQ status (Site {L}): For quotation only. Final scope and construction "
        "release are subject to site data, statutory approvals and "
        "engineer-signed construction documents.\n"
        f"RFQ অবস্থা (সাইট {LB}): কেবল দর আহ্বানের জন্য। চূড়ান্ত কাজের পরিধি ও নির্মাণ "
        "অনুমতি সাইটের তথ্য, সরকারি অনুমোদন এবং ইঞ্জিনিয়ারের স্বাক্ষরিত নির্মাণ নথির "
        "ওপর নির্ভরশীল।"
    )


def build_boq(ws, site):
    L, LB = site, BN[site]

    unmerge_all(ws)
    ws.delete_cols(9, 4)   # drop Site B qty/rate/amount + Combined
    ws.delete_cols(10, 20)  # drop empty trailing columns beyond the notes column
    set_widths(ws, {"A": 9, "B": 21, "C": 19, "D": 58, "E": 12,
                    "F": 13, "G": 16, "H": 17, "I": 34})

    ws["A1"] = (
        f"Priced Bill of Quantities — Elevated Modular Container Home · Site {L}\n"
        f"উঁচুতে স্থাপিত মডুলার কনটেইনার বাসার দরসহ কাজের হিসাব · সাইট {LB}"
    )
    S = SITES[site]
    CUR = S["currency"]
    if S["confirmed"]:
        ws["A2"] = (
            f"One 40 ft High Cube unit at Site {L} · planning elevation approx. 1.0 m · "
            f"Currency: {CUR} · Design code: {S['code']}\n"
            f"সাইট {LB}-তে একটি ৪০ ফুট হাই-কিউব ইউনিট · প্রাথমিক উচ্চতা প্রায় ১.০ মিটার · "
        f"মুদ্রা: {CUR} · নকশা বিধি: {S['code_bn']}"
    )
    else:
        ws["A2"] = (
            f"One 40 ft High Cube unit at Site {L} · planning elevation approx. 1.0 m · "
            "Currency: RM (confirm jurisdiction)\n"
            f"সাইট {LB}-তে একটি ৪০ ফুট হাই-কিউব ইউনিট · প্রাথমিক উচ্চতা প্রায় ১.০ মিটার · "
            "মুদ্রা: RM (অধিক্ষেত্র নিশ্চিত করুন)"
        )

    ws["F4"] = "Qty\nপরিমাণ"
    ws["G4"] = f"Rate ({CUR})\nদর"
    ws["H4"] = f"Amount ({CUR})\nটাকা"
    ws["I4"] = "Bidder notes / exclusions\nদরদাতার মন্তব্য / বাদ"

    # ------------------------------------------------------------------ #
    # Site B: insert the off-grid power and water items
    # ------------------------------------------------------------------ #
    n_new = len(OFFGRID_ITEMS) if S["offgrid"] else 0
    if n_new:
        # push programme item + totals + footer down
        shift_rows_down(ws, BOQ_ROW_LAST_ITEM, BOQ_ROW_LAST_TOTAL, n_new, 9)
        # caption for the new section
        ws["A2"] = (
            f"One 40 ft High Cube unit at Site {L} · planning elevation approx. 1.0 m · "
            f"off-grid power & water (100% self-sufficient) · Currency: {CUR} · "
            f"Design code: {S['code']}\n"
            f"সাইট {LB}-তে একটি ৪০ ফুট হাই-কিউব ইউনিট · প্রাথমিক উচ্চতা প্রায় ১.০ মিটার · "
            f"সম্পূর্ণ স্বনির্ভর বিদ্যুৎ ও পানি · মুদ্রা: {CUR} · নকশা বিধি: {S['code_bn']}"
        )
        for i, (code, section, basis, desc, unit) in enumerate(OFFGRID_ITEMS):
            r = BOQ_ROW_LAST_ITEM + i          # rows 39..46
            copy_row_style(ws, BOQ_ROW_LAST_ITEM - 1, r, 9)   # style from row 38
            ws.cell(row=r, column=1).value = code
            ws.cell(row=r, column=2).value = section
            ws.cell(row=r, column=3).value = basis
            ws.cell(row=r, column=4).value = desc
            ws.cell(row=r, column=5).value = unit
            ws.cell(row=r, column=6).value = 1
            ws.cell(row=r, column=7).value = None
            ws.cell(row=r, column=8).value = (
                f'=IF(OR(F{r}="",G{r}=""),"",F{r}*G{r})'
            )
            ws.cell(row=r, column=9).value = None

        # the shifted Programme row still points at the old row number
        prog_row = BOQ_ROW_LAST_ITEM + n_new          # 47
        ws.cell(row=prog_row, column=8).value = (
            f'=IF(OR(F{prog_row}="",G{prog_row}=""),"",F{prog_row}*G{prog_row})'
        )

    # currency number format across the priced columns (includes formula cells)
    nf = S["numfmt"]
    last_item_row = BOQ_ROW_LAST_ITEM + n_new
    for r in range(BOQ_ROW_ITEMS, last_item_row + 1):
        for col in (7, 8):
            ws.cell(row=r, column=col).number_format = nf

    # subtotal / contingency / grand total rows
    sub_row = BOQ_ROW_SUBTOTAL + n_new
    ws.cell(row=sub_row, column=1).value = "Subtotal before contingency"
    ws.cell(row=sub_row, column=6).value = None
    ws.cell(row=sub_row, column=7).value = None
    ws.cell(row=sub_row, column=8).value = f"=SUM(H5:H{last_item_row})"

    ws.cell(row=sub_row + 1, column=1).value = (
        "Contingency allowance (show % in bidder offer)"
    )
    ws.cell(row=sub_row + 1, column=6).value = None
    ws.cell(row=sub_row + 1, column=7).value = None
    ws.cell(row=sub_row + 1, column=8).value = "Bidder to state"

    ws.cell(row=sub_row + 2, column=1).value = (
        "Grand total including contingency and taxes"
    )
    ws.cell(row=sub_row + 2, column=6).value = None
    ws.cell(row=sub_row + 2, column=7).value = None
    ws.cell(row=sub_row + 2, column=8).value = f"=H{sub_row}"

    note_row = sub_row + 4
    ws.cell(row=note_row, column=1).value = (
        f"Important: Site {L} quantities are provisional. Bidder shall verify "
        "dimensions, access, soil, flood level, wind exposure, utilities and local "
        "code at the site. Structural member sizes, footing sizes, anchorage and "
        "bracing must be engineer-designed. Enter rates against every item; do not "
        "leave exclusions hidden.\n"
        f"গুরুত্বপূর্ণ: সাইট {LB}-এর কাজের পরিমাণ প্রাথমিক। মাপ, প্রবেশপথ, মাটি, বন্যার "
        "স্তর, বাতাস, ইউটিলিটি ও স্থানীয় বিধি যাচাই করুন। স্ট্রাকচারাল সদস্য, ফুটিং, "
        "অ্যাঙ্করেজ ও ব্রেসিং ইঞ্জিনিয়ার নকশা করবেন। প্রতিটি আইটেমে দর দিন; বাদ থাকা "
        "কাজ গোপন করবেন না।"
    )

    for ref in [f"A1:I1", f"A2:I2",
                f"A{sub_row}:G{sub_row}",
                f"A{sub_row + 1}:G{sub_row + 1}",
                f"A{sub_row + 2}:G{sub_row + 2}",
                f"A{note_row}:I{note_row}"]:
        merge(ws, ref)

    ws.auto_filter.ref = f"A4:I{last_item_row}"
    ws.freeze_panes = "F5"
    ws.print_area = f"A1:I{note_row}"
    ws.print_title_rows = "4:4"
    ws.data_validations.dataValidation = []   # was pointing at a hidden list

    return sub_row   # caller needs the new subtotal row for the summary link


def build_submittals(ws, site):
    L, LB = site, BN[site]

    ws["A1"] = (
        f"Contractor Submittals — Elevated Modular Container Home · Site {L}\n"
        f"ঠিকাদারকে জমা দিতে হবে — উঁচু মডুলার কনটেইনার বাসা · সাইট {LB}"
    )
    ws["A2"] = (
        f"Mandatory documents by stage · submit the site-specific documents for "
        f"Site {L}\n"
        f"ধাপ অনুযায়ী প্রয়োজনীয় নথি · সাইট {LB}-এর সাইটভিত্তিক নথি জমা দিন"
    )
    ws["C13"] = f"Site {L} visit report with photographs"
    ws["D13"] = f"সাইট {LB} পরিদর্শন প্রতিবেদন ও ছবি"
    ws["C22"] = f"Priced BOQ for Site {L}"
    ws["D22"] = f"সাইট {LB}-এর দরসহ BOQ"


def build_samples(ws, site):
    L, LB = site, BN[site]
    ws["A2"] = (
        "Submit physical samples / technical data with the technical proposal or "
        f"before procurement as stated · Site {L}\n"
        "কারিগরি প্রস্তাবের সঙ্গে বা ক্রয়ের আগে নির্ধারিত সময়ে নমুনা/প্রযুক্তিগত তথ্য "
        f"জমা দিন · সাইট {LB}"
    )


def build_drawings(ws, site):
    L, LB = site, BN[site]
    ws["A1"] = (
        f"Engineering Drawings — Register · Site {L}\n"
        f"ইঞ্জিনিয়ারিং অঙ্কন — তালিকা · সাইট {LB}"
    )
    ws["A2"] = (
        f"Bidder to develop site-specific drawings for Site {L} · preliminary RFQ "
        "information is not for construction\n"
        f"দরদাতা সাইট {LB}-এর জন্য পৃথক ড্রয়িং তৈরি করবেন · প্রাথমিক RFQ তথ্য "
        "নির্মাণের জন্য নয়"
    )
    # rows: 8 = RFQ-MH-S-01 (Site A), 9 = RFQ-MH-S-02 (Site B)
    if site == "A":
        ws.delete_rows(9, 1)
    else:
        ws.delete_rows(8, 1)

    ws.print_area = f"A1:F{ws.max_row}"
    ws.print_title_rows = "4:4"


def build_design_basis(ws, site):
    L, LB = site, BN[site]
    S = SITES[site]
    ws["A2"] = (
        "Preliminary RFQ basis only · contractor and qualified engineers must "
        f"verify Site {L} before final design and construction\n"
        "শুধু প্রাথমিক RFQ ভিত্তি · চূড়ান্ত নকশা ও নির্মাণের আগে ঠিকাদার ও যোগ্য "
        f"ইঞ্জিনিয়ারকে সাইট {LB} যাচাই করতে হবে"
    )
    ws["B5"] = f"One unit at Site {L}"

    if S["confirmed"]:
        loc = S["address_en"].replace("\n", " ")
        if S["offgrid"]:
            ws["B5"] = f"One unit at Site {L}; land 100 decimal ≈ 4,047 m² (1 acre)"
            ws["B6"] = (
                "40 ft High Cube; approx. 12.19 m × 2.44 m external footprint. "
                f"Site: {loc} — 100 decimal plot, outside the RAJUK planning area. "
                "Road access and truck/crane route to be verified."
            )
            ws["B13"] = (
                "Site-specific wind exposure and uplift to be assessed. Design wind "
                "actions to BNBC 2020 (confirm basic wind speed for Gazipur at "
                "design stage). Exposed rural site — allow for full wind uplift on "
                "the container tie-downs and the elevated frame."
            )
            ws["B14"] = (
                "Flood level and surface drainage at this Gazipur plot unknown; "
                "verify historical flood level, local drainage and ponding, and set "
                "finished floor elevation accordingly."
            )
            ws["B17"] = (
                "Internal distribution, lighting, sockets, earthing and testing "
                "included. Power is 100% off-grid: solar PV, battery bank, inverter "
                "and charge controller. Confirm load schedule and autonomy."
            )
            ws["B18"] = (
                "Internal water and wastewater system included. Water is 100% "
                "off-grid: on-site tube well / borehole, treatment, storage and "
                "pump. Confirm yield, quality and storage capacity."
            )
            ws["B21"] = (
                "Sreepur Upazila Parishad / Mawna Union Parishad building and "
                "land-use clearance; not assumed included unless priced and "
                "assigned. Confirm whether a container home needs a local permit "
                "and what setbacks apply to a 100-decimal plot."
            )
            ws["B22"] = (
                "BDT (Bangladeshi Taka); VAT and taxes shown separately. Jurisdiction "
                "confirmed as Bangladesh (Gazipur District, Sreepur Upazila, Mawna "
                "Union)."
            )
        else:
            ws["B6"] = (
                "40 ft High Cube; approx. 12.19 m × 2.44 m external footprint. "
                "Site: Plot 013, Road 107B, Sector 10 (Hararbari), Purbachal New Town, "
                "Dhaka 1460 — RAJUK township, 30 ft (9.14 m) internal roads."
            )
            ws["B13"] = (
                "Site-specific wind exposure and uplift to be assessed. Design wind "
                "actions to BNBC 2020; basic wind speed for Dhaka per BNBC 2020 "
                "Table 6.2.8 (confirm at design stage)."
            )
            ws["B14"] = (
                "Flood level and surface drainage at this Purbachal plot unknown; the "
                "township sits between the Shitalakshya and Balu rivers. Verify "
                "historical flood level and set finished floor accordingly."
            )
            ws["B21"] = (
                "RAJUK building permit and local authority requirements; not assumed "
                "included unless priced and assigned. Confirm whether container "
                "placement needs a RAJUK permit and what setbacks apply."
            )
            ws["B22"] = (
                "BDT (Bangladeshi Taka); VAT and taxes shown separately. Jurisdiction "
                "confirmed as Bangladesh (Dhaka District, Dhaka North City Corporation)."
            )
    else:
        ws["B14"] = "Flood level and surface drainage unknown at this site"


def build_reference(ws, site):
    L, LB = site, BN[site]
    ws["A2"] = (
        "Use this register for site data, authority requirements, assumptions and "
        f"written RFQ clarifications · Site {L}\n"
        "সাইটের তথ্য, কর্তৃপক্ষের শর্ত, অনুমান ও লিখিত ব্যাখ্যার জন্য এই তালিকা "
        f"ব্যবহার করুন · সাইট {LB}"
    )
    # 5 = R-01 Site A address, 6 = R-02 Site B address,
    # 7 = R-03 Site A soil,    8 = R-04 Site B soil
    if site == "A":
        ws.delete_rows(8, 1)
        ws.delete_rows(6, 1)
    else:
        ws.delete_rows(7, 1)
        ws.delete_rows(5, 1)

    # R-09 currency line still says "both sites"
    S = SITES[site]
    for r in range(5, ws.max_row + 1):
        v = ws.cell(row=r, column=4).value
        if isinstance(v, str) and "both sites" in v:
            if S["confirmed"]:
                ws.cell(row=r, column=4).value = (
                    "Confirmed: site is in Bangladesh — use BDT. "
                    "Confirm VAT treatment and quote tax separately."
                )
            else:
                ws.cell(row=r, column=4).value = (
                    f"Confirm whether Site {L} is in Malaysia and whether RM is "
                    "correct; quote tax separately"
                )

    renumber(ws, 5, r"^R-\d+$", "R-{:02d}")

    if S["confirmed"]:
        loc = S["address_en"].replace("\n", " ")
        for r in range(5, ws.max_row + 1):
            topic = ws.cell(row=r, column=2).value
            if not isinstance(topic, str):
                continue
            if topic.startswith(f"Site {L} address and land jurisdiction"):
                ws.cell(row=r, column=2).value = f"Site {L} address — {loc}"
                ws.cell(row=r, column=3).value = "Confirmed (22 Dec 2026)"
                if S["offgrid"]:
                    ws.cell(row=r, column=4).value = (
                        "Address confirmed as land adjoining Barotopa Bazar, Mawna "
                        "Union, Sreepur, Gazipur. Obtain the deed / khatian, "
                        "mutation, land survey (amin) plan and boundary "
                        "identification for the 100-decimal plot; verify ownership, "
                        "dimensions, orientation and road access."
                    )
                else:
                    ws.cell(row=r, column=4).value = (
                        "Address confirmed. Obtain RAJUK plot file / boundary survey, "
                        "allotment letter and mutation record to verify ownership, "
                        "plot dimensions, orientation and access."
                    )
            elif topic.startswith(f"Site {L} soil / flood / drainage"):
                if S["offgrid"]:
                    ws.cell(row=r, column=4).value = (
                        "Geotechnical investigation, flood history, ground level and "
                        "drainage at the Mawna plot. Also confirm water table depth "
                        "and yield for the on-site tube well / borehole."
                    )
                else:
                    ws.cell(row=r, column=4).value = (
                        "Geotechnical investigation, flood history, ground level and "
                        "drainage at Plot 013; Purbachal lies between the Shitalakshya "
                        "and Balu rivers."
                    )
            elif topic.startswith("Planning and building approvals"):
                ws.cell(row=r, column=4).value = (
                    "Sreepur Upazila Parishad / Mawna Union Parishad clearance for "
                    "modular/container residential occupancy; confirm local permit "
                    "and setback requirements for a 100-decimal plot."
                    if S["offgrid"] else
                    "RAJUK permit requirements for modular/container residential "
                    "occupancy; confirm setbacks under RAJUK Building Rules."
                )
            elif S["offgrid"] and topic.startswith("Utilities"):
                ws.cell(row=r, column=4).value = (
                    "Confirmed off-grid: 100% self-sufficient power (solar PV, "
                    "battery, inverter) and water (tube well/borehole, treatment, "
                    "storage, pump). Confirm whether any grid or PDB connection "
                    "exists as an alternative."
                )

    ws.print_area = f"A1:F{ws.max_row}"
    ws.print_title_rows = "4:4"


# --------------------------------------------------------------------------- #
# driver
# --------------------------------------------------------------------------- #
def build(site):
    wb = openpyxl.load_workbook(SRC)

    # BOQ first: it may insert extra rows (off-grid items) and returns the
    # subtotal row the summary has to link to.
    sub_row = build_boq(wb["Priced BOQ"], site)

    sheets = {
        "RFQ Summary": build_summary,
        "Terms & Conditions": build_terms,
        "Submittals": build_submittals,
        "Material Samples": build_samples,
        "Drawing Register": build_drawings,
        "Design Basis & Assumptions": build_design_basis,
        "Reference & Clarifications": build_reference,
    }
    for name, fn in sheets.items():
        fn(wb[name], site)

    # repoint the summary subtotal at the correct BOQ row
    wb["RFQ Summary"]["B13"] = f"='Priced BOQ'!H{sub_row}"

    wb.properties.title = (
        f"RFQ - Elevated Modular Container Home - Site {site}"
    )
    wb.properties.creator = "SohaelTasneem Foundation / STFL"

    out = OUT_DIR / f"RFQ_Site_{site}_Elevated_Modular_Container_Home.xlsx"
    wb.save(out)
    print("written:", out)
    return out


if __name__ == "__main__":
    for s in ("A", "B"):
        build(s)
