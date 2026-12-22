"""Upload STFL-PRJ-2026-0004 into the private RFQ_PACKAGES KV namespace.

Same pattern as push_packages_kv.py: the zip lives only in KV, never in the
public repo. The meta entry is written from a JSON file (passing JSON inline
through PowerShell strips the quotes).
"""
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BATCH = Path(r"C:\Users\ShoebTahseen\Downloads\RFQ_Batch_3_Packages")
TMP = Path(r"C:\Temp\rfq_meta")
TMP.mkdir(parents=True, exist_ok=True)
NS = "6bb0a7cd5a35493cb69c41a806a8d2a2"

PID = "STFL-PRJ-2026-0004"
NAME = "গৃহস্থী ওএস Residential Rental Agentship 1278 SQFT"


def run(args):
    p = subprocess.run(args, capture_output=True, shell=True,
                       encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    out = "\n".join(l for l in out.splitlines() if "npm warn" not in l)
    return p.returncode, out.strip()


zips = list(BATCH.glob(f"{PID}_*.zip"))
if not zips:
    raise SystemExit(f"MISSING zip for {PID}")
z = zips[0]

print(f"-> package:{PID}  ({z.stat().st_size:,} bytes)")
rc, out = run(
    f'npx --yes wrangler@4.156.2 kv key put --namespace-id={NS} '
    f'"package:{PID}" --path="{z}" --remote'
)
print(f"   rc={rc}  {' | '.join(out.splitlines()[-3:])[:220]}")

meta = {"id": PID, "name": NAME, "file": z.name, "bytes": z.stat().st_size}
mf = TMP / f"{PID}_meta.json"
mf.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
rc, out = run(
    f'npx --yes wrangler@4.156.2 kv key put --namespace-id={NS} '
    f'"package:{PID}:meta" --path="{mf}" --remote'
)
print(f"   meta rc={rc}  {' | '.join(out.splitlines()[-2:])[:160]}")

print("\nverify:")
rc, out = run(
    f'npx --yes wrangler@4.156.2 kv key get "package:{PID}:meta" '
    f'--namespace-id={NS} --remote'
)
print("  ", out.splitlines()[-1][:200] if out else "(empty)")
