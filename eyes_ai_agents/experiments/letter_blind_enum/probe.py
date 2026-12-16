"""Throughput probe on a globally relabelled copy of the Eyes (no target key search)."""
import json
import random
import sys

import harness
import ref

rows, _ = ref.load_corpus()
perm = random.Random(990001).sample(range(83), 83)
harness.write_corpus([[perm[v] for v in r] for r in rows], "control.txt")
meta = json.loads((harness.HERE / "ops.json").read_text())
ncore, nall = meta["ncore"], meta["n"]
threads = int(sys.argv[1]) if len(sys.argv) > 1 else 4
cases = [
    ("B pm core ord K42", dict(mode="B", gen="pm", shuf="df,if", seed_lo=1, seed_hi=2000001, tn=ncore, ext=0, K=42)),
    ("B pm core ext K42", dict(mode="B", gen="pm", shuf="df,if", seed_lo=1, seed_hi=100001, tn=ncore, ext=1, K=42)),
    ("B pm full ord K42", dict(mode="B", gen="pm", shuf="df,if", seed_lo=1, seed_hi=1000001, tn=nall, ext=0, K=42)),
    ("B pm full ext K42", dict(mode="B", gen="pm", shuf="df,if", seed_lo=1, seed_hi=20001, tn=nall, ext=1, K=42)),
    ("B pm core ord K59", dict(mode="B", gen="pm", shuf="df,if", seed_lo=1, seed_hi=200001, tn=ncore, ext=0, K=59)),
    ("A affine x 40 op clocks full K42 ext", dict(mode="A", decks="affine", clocks="ops", nc=39, tn=nall, ext=1, K=42)),
    ("A affine x 40 op clocks full K59 ext", dict(mode="A", decks="affine", clocks="ops", nc=39, tn=nall, ext=1, K=59)),
    ("A affine x 40 op clocks full K59 ord", dict(mode="A", decks="affine", clocks="ops", nc=39, tn=nall, ext=0, K=59)),
    ("A opsdecks x 2 strides full K42 ext", dict(mode="A", decks="opsdecks", clocks="rot", clock_list="29,37", tn=nall, ext=1, K=42)),
]
for label, kw in cases:
    harness.engine(corpus="control.txt", out="probe_hits.txt", threads=threads, **kw)
    hits, stats, best = harness.parse_hits("probe_hits.txt")
    per = stats["seconds"] * threads / max(1, stats["decks"]) * 1e6
    print(f"{label}: {stats['seconds']}s decks={stats['decks']} pass={stats['deckPass']} pairs={stats['pairs']} "
          f"hyps={stats['hyps']} dispatch={stats['dispatch']} verifies={stats['verifies']} hits={stats['hits']} "
          f"best={stats['best']} core-us/deck={per:.3f}", flush=True)
