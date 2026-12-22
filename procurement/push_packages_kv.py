"""Upload the three RFQ zips into the private RFQ_PACKAGES KV namespace.

The zips must NOT live in the public GitHub repo, because the Pages deploy
copies the whole repo tree to the edge — anyone could guess the path and
download without registering. KV is private and served only through the
Pages Function that checks the verified-email token.
"""
import subprocess
from pathlib import Path

BATCH = Path(r"C:\Users\ShoebTahseen\Downloads\RFQ_Batch_3_Packages")
NS = "6bb0a7cd5a35493cb69c41a806a8d2a2"

# key -> (zip file name, display name, project id)
PACKAGES = [
    ("STFL-PRJ-2026-0001", "Storefront Ullon Road 828 SQFT"),
    ("STFL-PRJ-2026-0002", "Kit House Purbachal 160 SQFT"),
    ("STFL-PRJ-2026-0003", "Flatpack Offgrid Mawna 160 SQFT"),
]

def run(args):
    p = subprocess.run(args, capture_output=True, shell=True,
                       encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    out = "\n".join(l for l in out.splitlines() if "npm warn" not in l)
    return p.returncode, out.strip()

for pid, name in PACKAGES:
    zips = list(BATCH.glob(f"{pid}_*.zip"))
    if not zips:
        print(f"  MISSING zip for {pid}")
        continue
    z = zips[0]
    key = f"package:{pid}"
    print(f"-> {key}  ({z.stat().st_size:,} bytes)")
    rc, out = run(
        f'npx --yes wrangler@4.156.2 kv key put --namespace-id={NS} '
        f'"{key}" --path="{z}" --remote'
    )
    tail = " | ".join(out.splitlines()[-3:])
    print(f"   rc={rc}  {tail[:220]}")
    # also store a small JSON manifest entry for the function to list
    rc, out = run(
        f'npx --yes wrangler@4.156.2 kv key put --namespace-id={NS} '
        f'"package:{pid}:meta" \'{{"id":"{pid}","name":"{name}",'
        f'"file":"{z.name}","bytes":{z.stat().st_size}}}\' --remote'
    )
    print(f"   meta rc={rc}  {' | '.join(out.splitlines()[-2:])[:160]}")

print("\nKV listing:")
rc, out = run(f'npx --yes wrangler@4.156.2 kv key list --namespace-id={NS} --remote')
print(out[:1500])
