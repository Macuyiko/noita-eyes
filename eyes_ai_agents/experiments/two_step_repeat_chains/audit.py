import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def check_chain(full, pair, width, proof):
    panel, c, ticks, mask_trace = proof
    assert all(full[panel][i] == c for i in ticks)
    possible = set(range(width))
    assert mask_trace[0] == (1 << width) - 1
    for i, claimed in enumerate(mask_trace[1:]):
        gap = ticks[i + 1] - ticks[i]
        steps = {0}
        for _ in range(gap):
            steps = {(before + s) % Q for before in steps for s in pair}
        possible = {candidate for candidate in range(width)
                    if any((before - candidate) % Q in steps for before in possible)}
        assert sum(1 << v for v in possible) == claimed
    assert not possible


def window_order(full, ordered, skip):
    keys = {}
    for panel in ordered:
        row = full[panel]
        for i in range(skip, len(row) - 11):
            word = row[i:i + 12]
            norm = {label: index for index, label in enumerate(dict.fromkeys(word))}
            word = [norm[label] for label in word]
            repeats = [(a, b, word[a]) for a, b in itertools.combinations(range(12), 2) if word[a] == word[b]]
            if any(max(a, c) < min(b, d) and v != w
                   for (a, b, v), (c, d, w) in itertools.combinations(repeats, 2)):
                keys.setdefault(tuple(word), {"panel": panel, "raw": i, "word": word})
    return list(keys.values())


def possible_word(word, pair, width):
    slots = [{(x + j) % Q for j in range(width)} for x in range(Q)]

    def injective(domains):
        base = {}
        def assign(label, tried):
            for x in domains[label] - tried:
                tried.add(x)
                if x not in base or assign(base[x], tried):
                    base[x] = label
                    return True
            return False
        return all(assign(label, set()) for label in sorted(domains, key=lambda k: len(domains[k])))

    # Full nonrecursive step-profile enumeration, with no subtree cache,
    # verifies the finite exclusions from the compiled DFS.
    for steps in itertools.product(pair, repeat=len(word) - 1):
        possible = {word[0]: slots[0]}
        x = 0
        for step, symbol in zip(steps, word[1:]):
            x = (x + step) % Q
            candidate = slots[x] if symbol not in possible else possible[symbol] & slots[x]
            if not candidate:
                break
            possible[symbol] = candidate
        else:
            if injective(possible):
                return True
    return False


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)
    raw_chains = (HERE / "result.json").read_bytes()
    raw_windows = (HERE / "windows.json").read_bytes()
    chains, windows = json.loads(raw_chains), json.loads(raw_windows)
    assert chains["corpus_sha256"] == windows["corpus_sha256"] == sha(data)
    assert chains["source_sha256"] == sha((HERE / "run.py").read_bytes())
    assert windows["prior_sha256"] == sha(raw_chains)
    assert windows["code_sha256"] == sha((HERE / "Windows.cs").read_bytes())
    assert windows["driver_sha256"] == sha((HERE / "windows.ps1").read_bytes())
    lag = (ROOT / "experiments/small_hidden_two_steps/lag.json").read_bytes()
    assert chains["prior_sha256"] == sha(lag)
    assert windows["physical_control_windows"] == sum(len(c[3]) - 11 for c in chains["controls"])
    summary = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        old = {tuple(row[:2]): row[2:4] for row in json.loads(lag)["frames"][framing]["candidates"]}
        frame = chains["frames"][framing]
        accounted = set()
        for a, b, low, high, proof in frame["excluded"]:
            assert [low, high] == old[a, b]
            check_chain(full["full"], (a, b), high, proof)
            accounted.add((a, b))
        tightened = 0
        for a, b, low, high, new, proof in frame["retained"]:
            assert [low, high] == old[a, b] and low <= new <= high
            if new > low:
                assert proof is not None
                check_chain(full["full"], (a, b), new - 1, proof)
                tightened += 1
            accounted.add((a, b))
        assert accounted == old.keys()
        window_frame = windows["frames"][framing]
        assert window_frame["windows"] == window_order(full["full"], full["names"], skip)
        exclusions, later_tightening = 0, 0
        for answer, base in zip(window_frame["outcomes"], frame["retained"], strict=True):
            assert answer["pair"] == base[:2]
            assert answer["maximum"] == base[3]
            assert answer["minimum"] >= base[4]
            if answer["minimum"] > base[4]:
                fault = answer["failure"]
                assert fault["width"] == answer["minimum"] - 1
                tested = window_frame["windows"][fault["window"]]["word"]
                assert not possible_word(tested, answer["pair"], fault["width"])
                exclusions += answer["minimum"] > answer["maximum"]
                later_tightening += answer["minimum"] <= answer["maximum"]
        summary[framing] = {"chain_excluded": len(frame["excluded"]), "chain_tightened": tightened,
                            "window_excluded": exclusions, "window_tightened": later_tightening}
        print(framing, summary[framing], flush=True)
    verdict = {"corpus_sha256": sha(data), "chain_sha256": sha(raw_chains), "window_sha256": sha(raw_windows),
               "code_sha256": sha(Path(__file__).read_bytes()), "summary": summary,
               "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(verdict, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
