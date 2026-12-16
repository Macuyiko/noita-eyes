"""Register N1212 for experiments/omit_prev_r3."""
import csv, hashlib, io, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda b: hashlib.sha256(b).hexdigest()

L, M = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
before, manifest = L.read_bytes(), M.read_bytes()
rows = list(csv.DictReader(io.StringIO(before.decode("utf-8"), newline="")))
ev = "experiments/omit_prev_r3/RESULTS.md"
assert not any(r["evidence"] == ev for r in rows)
nid = "N" + str(1 + max(int(r["id"][1:]) for r in rows if r["id"].startswith("N") and r["id"][1:].isdigit()))
asha = sha((HERE / "audit.json").read_bytes())
p1sha = sha((HERE / "part1_result.json").read_bytes())
p2sha = sha((HERE / "part2_result.json").read_bytes())
scope = (
    "Full1036 loaded, exposed. Direct target test of N1211 winner OMIT_PREV right-update R3 "
    "(slot=p if p<pos(prev) else p+1; P<-P o (B if p==j else R_s)). "
    "Part1 (structured/seeded decks, zero alignment premises, j free, all 83 strides, up to K=64): "
    "12 tiers (~5.5e13 triples: all 6806 affine x 30298 ops K64 ord/ext, 1493 named core x 83 cuts K64 ord/ext, "
    "PM/MSVC/ANSI/MT seeded K64 ord & K42 ord/ext) -> 0 hits Eyes, 0 hits relabel control (best 132 vs 157 at K64). "
    "4/4 truncated brute-force checks exact; 8/8 full plants recovered incl s=1 K63 with 232..234 held-out. "
    "Part2 (arbitrary S_83 decks on Cluster-1 H5+W1S, 8 flagship triggers x all 82 strides at K27/K37): "
    "1308/1310 NO, 0 SAT, 2 CAP (REV_TAIL/piles3 s=1 K37 UNKNOWN). 4/4 arbitrary-deck plants exact fork; "
    f"100/100 exact status+node invariance. Part1SHA256={p1sha} Part2SHA256={p2sha} AuditSHA256={asha}"
)
revisit = (
    "Scoped to listed structured/seeded decks (K<=64) and Part2 Cluster-1 flagship rules (K<=37); "
    "arbitrary S_83 decks at K=42..82, the 2 capped s=1 K37 rules, unlisted triggers, and K=83 homophonic "
    "models remain open."
)
buf = io.StringIO(newline="")
csv.writer(buf, lineterminator="\r\n" if b"\r\n" in before else "\n").writerow(
    [nid, "Direct target screen of omit-previous-output right-update deck ciphers (structured K<=64 and arbitrary S_83)",
     "OBSERVED", scope, ev, revisit]
)
after = before + buf.getvalue().encode("utf-8")
old_l, new_l = f"{sha(before)}  ledger.csv".encode(), f"{sha(after)}  ledger.csv".encode()
assert manifest.count(old_l) == 1 and L.read_bytes() == before and M.read_bytes() == manifest
(HERE / "ledger_before.bin").write_bytes(before)
(HERE / "manifest_before.bin").write_bytes(manifest)
L.write_bytes(after)
M.write_bytes(manifest.replace(old_l, new_l))
print("REGISTERED", nid)
