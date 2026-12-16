import hashlib
import itertools
import json
import time

from run import HERE, PARAM, pattern, replay, search


def reverse_query(word, n, d, s, k):
    return search(pattern(reversed(word)), n, (-d) % n, (-s) % n, k, 200000)


def forward_witness(word, reverse_heads, n, d, s, k):
    shift = (d + s) % n
    # Start with a deck whose labels identify positions in the reverse frame.
    deck = [(q - shift) % n for q in range(n)]
    for h in reverse_heads:
        deck = deck[s:] + deck[:s]
        j = (h + d) % n
        deck[h], deck[j] = deck[j], deck[h]
    heads = list(reversed(reverse_heads))
    assert all(0 <= h < k for h in heads)
    assert pattern(replay(deck, heads, n, d, s)) == tuple(word)
    return dict(key=deck, heads=heads)


def tiny():
    checks = 0
    n, d, s, k = 5, 2, 1, 2
    for length in range(2, 7):
        observed = {pattern(replay(range(n), w, n, d, s)) for w in itertools.product(range(k), repeat=length)}
        for word in {pattern(w) for w in itertools.product(range(n), repeat=length)}:
            result = reverse_query(word, n, d, s, k)
            assert (result["status"] == "WITNESS") == (word in observed)
            assert result["status"] != "UNKNOWN"
            if result["status"] == "WITNESS":
                forward_witness(word, result["heads"], n, d, s, k)
            checks += 1
    return checks


def main():
    assert not (HERE / "reverse.json").exists()
    forward = json.loads((HERE / "result.json").read_bytes())
    checks = tiny()
    outcomes = []
    for case in forward["cases"]:
        begin = time.perf_counter()
        results = []
        for record in case["results"]:
            if time.perf_counter() - begin >= 120:
                break
            if record["status"] != "UNKNOWN":
                continue
            word = record["pattern"]
            result = reverse_query(word, *PARAM)
            if result["status"] == "WITNESS":
                result["forward_witness"] = forward_witness(word, result["heads"], *PARAM)
            results.append(dict(pattern=word, intervals=record["intervals"], **result))
        outcomes.append(dict(results=results, seconds=time.perf_counter() - begin))
    hashes = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
              for name in ["result.json", "reverse.py", "REVERSE_PLAN.md"]}
    (HERE / "reverse.json").write_text(json.dumps(dict(tiny_checks=checks, cases=outcomes, hashes=hashes), indent=2))
    for case in outcomes:
        print([(r["status"], r["nodes"]) for r in case["results"]], flush=True)


if __name__ == "__main__":
    main()
