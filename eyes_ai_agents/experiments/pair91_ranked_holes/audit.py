import hashlib
import itertools
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def pair_index(a, b, n, mode):
    if a > b:
        a, b = b, a
    if mode == "lex":
        return a * (2 * n - a - 1) // 2 + b - a - 1
    return b * (b - 1) // 2 + a


def control_replay(source, mode):
    initial = source["deck"]
    table = source["visible"]
    assert len(set(initial)) == 14 and len(table) == len(set(table)) == 83
    for row, inputs in zip(source["panels"], source["inputs"]):
        deck = initial[:]
        assert len(row) == len(inputs)
        for symbol, (i, j) in zip(row, inputs):
            assert 0 < i < j < len(deck)
            assert table[symbol] == pair_index(deck[i], deck[j], 14, mode)
            deck[0], deck[i], deck[j] = deck[i], deck[j], deck[0]


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    giant = json.loads((HERE / "result.json").read_bytes())
    local = json.loads((HERE / "local.json").read_bytes())
    fixed = json.loads((HERE / "fixed_deck.json").read_bytes())
    for receipt, code in ((giant, "run.py"), (local, "local_filter.py"), (fixed, "fixed_deck.py")):
        assert receipt["corpus_sha256"] == hashlib.sha256(data).hexdigest()
        assert receipt["code_sha256"] == hashlib.sha256((HERE / code).read_bytes()).hexdigest()
    for plant in giant["controls"]:
        control_replay(plant["source"], plant["mode"])
    assert (not giant["target"]) == (not all(c["exact_reserve"] for c in giant["controls"]))
    helper = ROOT / "experiments/pivot_local_order/run.py"
    assert local["helper_sha256"] == hashlib.sha256(helper.read_bytes()).hexdigest()
    functions = runpy.run_path(str(helper))
    for mode, tested in local["results"].items():
        pairs = sorted(itertools.combinations(range(14), 2), key=lambda p: pair_index(*p, 14, mode))
        chart = tested["chart"]
        assert chart == sorted(set(chart)) and len(chart) == 83
        for panel, start, end, window in local["windows"]:
            assert full[panel][start:end] == window
            word = functions["normalize"](pairs[chart[label]] for label in window)
            state = functions["feasible"](word)
            assert state is not None
            slot = {card: i for i, card in enumerate(state)}
            pivot = state[0]
            for a, b in word:
                a, b = sorted((a, b), key=slot.get)
                assert slot[a] > 0
                slot[pivot], slot[b], slot[a] = slot[b], slot[a], 0
                pivot = a
    for mode, cases in fixed["target"].items():
        pairs = sorted(itertools.combinations(range(14), 2), key=lambda p: pair_index(*p, 14, mode))
        control = fixed["controls"][mode]
        # Check returned charts across training and separate panel reserve.
        if control["returned"]["chart"] is not None:
            assert control["exact"] == (control["returned"]["chart"] == control["true_chart"])
        for case in cases:
            chart = case["chart"]
            if chart is None:
                continue
            assert chart == sorted(set(chart)) and len(chart) == 83
            for target in full.values():
                state = case["deck"][:]
                for label in target[1:]:
                    a, b = pairs[chart[label]]
                    i, j = sorted((state.index(a), state.index(b)))
                    assert 0 < i < j
                    state[0], state[i], state[j] = state[i], state[j], state[0]
    print("PASS. Plant traces, local rank charts, coordinates, and any full replay checked.")


if __name__ == "__main__":
    main()
