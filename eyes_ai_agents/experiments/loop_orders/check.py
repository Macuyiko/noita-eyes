import hashlib
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/loop_orders/result.json")
prior = load("experiments/commuting_panel_loops/result.json")["policies"]
rows = load("data/corpus.json")["full"]
for file, digest in report["hashes"].items():
    assert hashlib.sha256((root / file).read_bytes()).hexdigest() == digest
for name, answer in report["policies"].items():
    def verify(witness, closed):
        cards = witness["cards"]
        links = list(zip(cards, cards[1:]))
        if closed:
            links.append((cards[-1], cards[0]))
        for a, b in links:
            value, current = a, witness["panel"]
            for i in witness["path"]:
                edge = prior[name]["edges"][i]
                p, q, lo, hi, delta = edge["window"]
                pairs = [(rows[p][t], rows[q][t + delta]) for t in range(lo, hi)]
                if edge["reverse"]:
                    p, q = q, p
                    pairs = [(y, x) for x, y in pairs]
                assert current == p
                dest = edge["map"][str(value)]
                assert (value, dest) in pairs
                value, current = dest, q
            assert current == witness["panel"] and value == b
    assert answer["status"] == "COMPLETE" and answer["exponent_divisor"] == 1
    for length, witness in answer["cycles"].items():
        assert len(set(witness["cards"])) == int(length)
        verify(witness, True)
    verify(answer["longest"], False)
print("PASS: cycle and open-chain witnesses against raw card pairs")
