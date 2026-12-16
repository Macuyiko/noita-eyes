"""Register N1211 for experiments/post_r3_screen."""
import csv, hashlib, io, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda b: hashlib.sha256(b).hexdigest()

L, M = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
before, manifest = L.read_bytes(), M.read_bytes()
rows = list(csv.DictReader(io.StringIO(before.decode("utf-8"), newline="")))
ev = "experiments/post_r3_screen/RESULTS.md"
assert not any(r["evidence"] == ev for r in rows)
nid = "N" + str(1 + max(int(r["id"][1:]) for r in rows if r["id"].startswith("N") and r["id"][1:].isdigit()))
rsha = sha((HERE / "result.json").read_bytes())
scope = (
    "Generative discriminator screen (no Eyes key fit), 9 reversible mechanisms x 16 continuous-prose "
    "Grimm plants (144 runs, all 100% inverse-decoded and body_lag1==0). ONLY omit-previous-output "
    "right-update models M3_OMIT_PREV_S1_K37, M4_OMIT_PREV_S37_K63 (IC34=0.01148, lags [0,7,6,8], "
    "16/16 E1/W1[37:50), 11..12/16 H5/W1S/H1/H3, E4/E5 kept 0.0) and M5_OMIT_PREV_S1_K63 PASS predeclared "
    "gate. swap(p,82)oR_s M7/M8 fail IC/lags/resync/N1132 (M7 lags [0,61,0,1], E4/E5 kept 1.0); two-trig "
    "M6a/M6b collapse E1/W1 resyncs 0/16; homophonic M1/M2 fail mid-word isomorphs (0..6/16, though M1 "
    f"hits L2<L3 13/16). ResultSHA256={rsha}"
)
revisit = (
    "Advance omit-previous-output right-update (M3/M4/M5) to direct target testing on data/corpus.json "
    "(structured/seeded decks up to K=64 and arbitrary S_83 decks on Cluster 1). Generative screen only; "
    "no Eyes exclusion."
)
buf = io.StringIO(newline="")
csv.writer(buf, lineterminator="\r\n" if b"\r\n" in before else "\n").writerow(
    [nid, "Post-R3 generative discriminator screen of nine reversible mechanisms", "OBSERVED", scope, ev, revisit]
)
after = before + buf.getvalue().encode("utf-8")
old_l, new_l = f"{sha(before)}  ledger.csv".encode(), f"{sha(after)}  ledger.csv".encode()
assert manifest.count(old_l) == 1 and L.read_bytes() == before and M.read_bytes() == manifest
(HERE / "ledger_before.bin").write_bytes(before)
(HERE / "manifest_before.bin").write_bytes(manifest)
L.write_bytes(after)
M.write_bytes(manifest.replace(old_l, new_l))
print("REGISTERED", nid)
