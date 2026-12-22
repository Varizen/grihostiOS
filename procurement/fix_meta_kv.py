"""Rewrite the package:<ID>:meta KV entries as real JSON.

The first upload went through a PowerShell command line that stripped the
JSON double quotes, so the value is no longer parseable. Write the JSON to a
temp file and let wrangler read it with --path instead of passing it inline.
"""
import json
import subprocess
from pathlib import Path

BATCH = Path(r"C:\Users\ShoebTahseen\Downloads\RFQ_Batch_3_Packages")
TMP = Path(r"C:\Temp\rfq_meta")
TMP.mkdir(parents=True, exist_ok=True)
NS = "6bb0a7cd5a35493cb69c41a806a8d2a2"

PACKAGES = [
    ("STFL-PRJ-2026-0001", "Storefront Ullon Road 828 SQFT"),
    ("STFL-PRJ-2026-0002", "Kit House Purbachal 160 SQFT"),
    ("STFL-PRJ-2026-0003", "Flatpack Offgrid Mawna 160 SQFT"),
]


def run(args):
    p = subprocess.run(args, capture_output=True, shell=True,
                       encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, "\n".join(
        l for l in out.splitlines() if "npm warn" not in l).strip()


for pid, name in PACKAGES:
    zips = list(BATCH.glob(f"{pid}_*.zip"))
    if not zips:
        print(f"  MISSING {pid}")
        continue
    z = zips[0]
    meta = {"id": pid, "name": name, "file": z.name, "bytes": z.stat().st_size}
    mf = TMP / f"{pid}_meta.json"
    mf.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    rc, out = run(
        f'npx --yes wrangler@4.156.2 kv key put --namespace-id={NS} '
        f'"package:{pid}:meta" --path="{mf}" --remote'
    )
    print(f"{pid}: bytes={z.stat().st_size}  rc={rc}  {out.splitlines()[-1][:120] if out else ''}")

print("\nverify:")
for pid, _ in PACKAGES:
    rc, out = run(
        f'npx --yes wrangler@4.156.2 kv key get "package:{pid}:meta" '
        f'--namespace-id={NS} --remote'
    )
    print(f"  {pid}: {out.splitlines()[-1][:160] if out else '(empty)'}")
