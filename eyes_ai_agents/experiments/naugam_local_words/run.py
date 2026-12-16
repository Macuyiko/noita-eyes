import hashlib
import itertools
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARAM = (83, 33, 8, 41)


def pattern(row):
    classes = {}
    return tuple(classes.setdefault(c, len(classes)) for c in row)


def replay(key, heads, n, d, s):
    deck = list(key)
    out = []
    for h in heads:
        out.append(deck[h])
        j = (h + d) % n
        deck[h], deck[j] = deck[j], deck[h]
        if s:
            deck = deck[-s:] + deck[:-s]
    return out


def search(word, n, d, s, k, cap):
    origins = list(range(n))
    positions = list(range(n))
    selected = []
    used = [False] * n
    heads = []
    nodes = 0

    def visit(t):
        nonlocal nodes
        nodes += 1
        if len(word) == t:
            return tuple(heads)
        if nodes >= cap:
            raise TimeoutError
        code = word[t]
        fresh = code == len(selected)
        clock = (t * s) % n
        if fresh:
            choices = range(k)
        else:
            forced = (positions[selected[code]] + clock) % n
            choices = (forced,) if forced < k else ()
        for h in choices:
            q = (h - clock) % n
            j = (q + d) % n
            origin, partner = origins[q], origins[j]
            if fresh and used[origin]:
                continue
            if fresh:
                selected.append(origin)
                used[origin] = True
            heads.append(h)
            origins[q], origins[j] = partner, origin
            positions[origin], positions[partner] = j, q
            answer = visit(t + 1)
            if answer is not None:
                return answer
            origins[q], origins[j] = origin, partner
            positions[origin], positions[partner] = q, j
            heads.pop()
            if fresh:
                used[origin] = False
                selected.pop()
        return None

    try:
        heads = visit(0)
    except TimeoutError:
        return dict(status="UNKNOWN", nodes=nodes)
    if heads is None:
        return dict(status="EXHAUSTED", nodes=nodes)
    assert pattern(replay(range(n), heads, n, d, s)) == word
    return dict(status="WITNESS", nodes=nodes, heads=heads)


def tiny():
    checks = 0
    n, d, s, k = 5, 2, 1, 2
    for length in range(2, 7):
        observed = {pattern(replay(range(n), h, n, d, s)) for h in itertools.product(range(k), repeat=length)}
        patterns = {pattern(w) for w in itertools.product(range(n), repeat=length)}
        for word in patterns:
            r = search(word, n, d, s, k, 200000)
            assert r["status"] == ("WITNESS" if word in observed else "EXHAUSTED")
            checks += 1
    return checks


def screen(rows):
    windows = {}
    for panel, row in enumerate(rows):
        for length in range(5, 11):
            for start in range(1, len(row) - length + 1):
                word = pattern(row[start:start + length])
                if length - len(set(word)) >= 2:
                    windows.setdefault(word, []).append([panel, start, start + length])
    begin = time.perf_counter()
    results = []
    for word in sorted(windows, key=lambda w: (len(w), w)):
        if time.perf_counter() - begin >= 120:
            break
        results.append(dict(pattern=word, intervals=windows[word], **search(word, *PARAM, 200000)))
    return dict(selected_patterns=len(windows), selected_windows=sum(map(len, windows.values())),
                results=results, seconds=time.perf_counter() - begin)


def main():
    assert not (HERE / "result.json").exists()
    corpus_path = ROOT / "data/corpus.json"
    corpus = json.loads(corpus_path.read_bytes())
    actual = [corpus["full"][name] for name in corpus["names"]]
    assert sum(map(len, actual)) == 1036
    count = tiny()
    sources = [ROOT / f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    cases = []
    keys = []
    for file in sources:
        source = json.loads(file.read_bytes())
        assert sum(map(len, source["rows"])) == 1036
        for row, heads in zip(source["rows"], source["words"], strict=True):
            assert all(0 <= h < PARAM[3] for h in heads[1:])
            assert replay(source["key"], heads, *PARAM[:3]) == row
        keys.append(hashlib.sha256(bytes(source["key"])).hexdigest())
        cases.append(screen(source["rows"]))
        assert all(r["status"] != "EXHAUSTED" for r in cases[-1]["results"])
    cases.append(screen(actual))
    for case in cases:
        counts = {v: sum(r["status"] == v for r in case["results"]) for v in ("WITNESS", "EXHAUSTED", "UNKNOWN")}
        print(case["selected_patterns"], case["selected_windows"], counts, round(case["seconds"], 3), flush=True)
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sources + [corpus_path, HERE / "run.py", HERE / "PLAN.md"]}
    (HERE / "result.json").write_text(json.dumps(dict(tiny_checks=count, cases=cases, hashes=hashes,
        source_key_hashes=keys, parameter=PARAM, coordinates="zero-based/header-inclusive/half-open"), indent=2))


if __name__ == "__main__":
    main()
