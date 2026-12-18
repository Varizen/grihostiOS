#!/usr/bin/env python3
"""
Parse STFL_Individual_Job_Descriptions_All_90_Roles.docx into structured JSON.

The docx is the authoritative source for the 90-role FFMCS establishment. This
script extracts each role's code, title, unit, grade, purpose, responsibilities,
deliverables, authority, boundaries, KPIs and capability requirements, and
writes company/org/roles.json.

Run:  python company/_tools/parse_jd.py
"""
from __future__ import annotations

import html
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "org" / "STFL_Individual_Job_Descriptions_All_90_Roles.docx"
OUT = ROOT / "org" / "roles.json"

# Section headings inside each role block, in document order.
SECTIONS = [
    ("purpose", "A. Position purpose"),
    ("reporting", "B. Reporting and working relationships"),
    ("responsibilities", "C. Key responsibilities"),
    ("deliverables", "D. Expected deliverables and records"),
    ("authority", "E. Decision-making authority"),
    ("boundaries", "F. Role boundaries and matters requiring approval"),
    ("kpis", "G. Performance measures and evidence"),
    ("capability", "H. Minimum capability requirements"),
    ("conditions", "I. Employer-provided conditions and dependencies"),
    ("acceptance", "J. Review and mutual acceptance"),
]

# "01. Executive Director / Chief Executive" starts a role block.
ROLE_HEAD = re.compile(r"^(\d{2})\.\s+(.+)$")
# "Position code: EDO-001   |   Unit: Executive Office   |   Proposed grade: G1"
META = re.compile(
    r"Position code:\s*(?P<code>[A-Z0-9-]+)\s*\|\s*Unit:\s*(?P<unit>[^|]+?)\s*"
    r"\|\s*Proposed grade:\s*(?P<grade>[A-Z0-9]+)"
)


def docx_lines(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    # Paragraph and line breaks become newlines; strip every remaining tag.
    text = re.sub(r"</w:p>", "\n", xml)
    text = re.sub(r"<w:br[^>]*/>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return [ln.strip() for ln in text.split("\n") if ln.strip()]


def split_sections(body: list[str]) -> dict[str, str]:
    """Slice a role body into its lettered sections."""
    marks = []
    for key, heading in SECTIONS:
        for i, ln in enumerate(body):
            if ln.startswith(heading):
                marks.append((i, key))
                break
    marks.sort()

    out = {}
    for n, (i, key) in enumerate(marks):
        end = marks[n + 1][0] if n + 1 < len(marks) else len(body)
        # Drop the heading line itself.
        chunk = body[i + 1:end]
        out[key] = " ".join(chunk).strip()
    return out


def parse() -> dict:
    lines = docx_lines(DOCX)

    # The role register starts after the position index; find the first block.
    start = None
    for i, ln in enumerate(lines):
        if ROLE_HEAD.match(ln) and i + 1 < len(lines) and lines[i + 1].startswith("Position code:"):
            start = i
            break
    if start is None:
        raise SystemExit("could not find the first role block")

    # Collect block boundaries.
    heads = []
    for i in range(start, len(lines)):
        m = ROLE_HEAD.match(lines[i])
        if m and i + 1 < len(lines) and lines[i + 1].startswith("Position code:"):
            heads.append((i, int(m.group(1)), m.group(2).strip()))

    roles = []
    for n, (i, num, title) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        body = lines[i + 1:end]

        meta = META.search(" ".join(body[:3]))
        if not meta:
            continue

        secs = split_sections(body)
        roles.append({
            "n": num,
            "code": meta.group("code"),
            "title": title,
            "unit": meta.group("unit").strip(),
            "grade": meta.group("grade"),
            "purpose": secs.get("purpose", ""),
            "responsibilities": secs.get("responsibilities", ""),
            "deliverables": secs.get("deliverables", ""),
            "authority": secs.get("authority", ""),
            "boundaries": secs.get("boundaries", ""),
            "kpis": secs.get("kpis", ""),
            "capability": secs.get("capability", ""),
        })

    return {
        "source": DOCX.name,
        "document_id": "STFL-HR-JD-001",
        "version": "1.0",
        "count": len(roles),
        "roles": roles,
    }


def main() -> None:
    data = parse()
    OUT.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"parsed {data['count']} roles -> {OUT.relative_to(ROOT.parent)} "
          f"({OUT.stat().st_size:,} bytes)")

    # Sanity: the document claims 48 + 32 + 10.
    from collections import Counter
    pref = Counter(r["code"].split("-")[0] for r in data["roles"])
    print("by prefix:", dict(sorted(pref.items())))
    missing = [r["code"] for r in data["roles"] if not r["purpose"]]
    if missing:
        print("WARNING: no purpose extracted for:", missing)


if __name__ == "__main__":
    main()
