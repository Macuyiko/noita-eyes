"""Independent literal replays and ambiguity/frequency checks."""
import hashlib
import json
import math
import random
import re
from collections import Counter
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
GRAMMAR = ROOT / "experiments/natural_bpe/grammar.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    result_bytes = (HERE / "result.json").read_bytes()
    result = json.loads(result_bytes)
    for path in (CORPUS, GRAMMAR, PROSE, HERE / "run.py"):
        assert result["hashes"][path.name] == digest(path.read_bytes())
    grammar = json.loads(GRAMMAR.read_bytes())
    words = grammar["words"]
    translate = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "".join(map(chr, range(27))))

    def encode(text):
        word = text.translate(translate).encode("ascii")
        for a, b, c in grammar["rules"]:
            word = word.replace(bytes((a, b)), bytes((c,)))
        return word

    n = len(words)
    assert n == 83 and len(set(words)) == n
    assert all(encode(word) == bytes((i,)) for i, word in enumerate(words))
    labels = range(n)
    forbidden = {(a, b) for a, b in product(labels, repeat=2)
                 if encode(words[a] + words[b]) != bytes((a, b))}
    assert len(forbidden) == result["forbidden_count"] == 299
    classes = result["classes"]
    owner = {token: i for i, group in enumerate(classes) for token in group}
    assert sorted(t for group in classes for t in group) == list(labels)
    for a, b in combinations(labels, 2):
        equivalent = all(((a, x) in forbidden) == ((b, x) in forbidden) and
                         ((x, a) in forbidden) == ((x, b) in forbidden) for x in labels)
        assert equivalent == (owner[a] == owner[b])
    charts_per_fit = math.prod(math.factorial(len(group)) for group in classes)
    assert result["equivalent_keys_per_fit"] == charts_per_fit

    source = " ".join(re.findall("[A-Z]+", PROSE.read_text(encoding="utf-8").upper()))
    stream = encode(source)
    data = json.loads(CORPUS.read_bytes())
    assert data["names"] == ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
    assert [len(data["full"][p]) for p in data["names"]] == [99, 103, 118, 102, 137, 124, 119, 120, 114]

    def check_frequency(raw, recorded):
        count = Counter(raw)
        masses = sorted((count[i] / len(raw) for i in labels), reverse=True)
        expected = sorted(grammar["unigrams"], reverse=True)
        assert math.isclose(sum(expected), 1)
        entropy = -math.fsum(p * math.log(p) for p in masses if p)
        cross_entropy = -math.fsum(p * math.log(q) for p, q in zip(masses, expected, strict=True))
        assert math.isclose(cross_entropy - entropy, recorded, abs_tol=1e-13)

    checked = 0
    for cut, start in ((0, 55_000), (1, 95_000)):
        target = [data["full"][p][cut:] for p in data["names"]]
        total = 1036 - 9 * cut
        shuffled = list(labels)
        random.Random(112600 + cut).shuffle(shuffled)
        true_key = [shuffled.index(i) for i in labels]
        for family in ("eye", "plant"):
            case = result["cases"][f"{family}-{cut}"]
            rows = case["rows"]
            if family == "eye":
                assert rows == target and set(sum(rows, [])) == set(labels)
                assert case["true_key"] is None
                controls = case["natural_passages_kl"]
                assert len(controls) == 32
                for i, recorded in enumerate(controls):
                    check_frequency(stream[i*total:(i+1)*total], recorded)
            else:
                assert list(map(len, rows)) == list(map(len, target))
                assert sum(rows, []) == [shuffled[i] for i in stream[start:start+total]]
                assert case["true_key"] == true_key
                assert case["true_key_sha256"] == digest(bytes(true_key))
                for p in rows:
                    truth = bytes(true_key[x] for x in p)
                    assert encode("".join(words[t] for t in truth)) == truth
            check_frequency(sum(rows, []), case["optimal_unigram_kl"])
            for fit, fitted, reserve in (("train", rows[:7], rows[7:]), ("full", rows, [])):
                witnesses = case[fit]
                assert len(witnesses) == 2 and witnesses[0]["classes"] != witnesses[1]["classes"]
                for fit_result in witnesses:
                    key = fit_result["key"]
                    assert fit_result["status"] == "SAT" and sorted(key) == list(labels)
                    assert fit_result["key_sha256"] == digest(bytes(key))
                    assert [owner[t] for t in key] == fit_result["classes"]
                    for tag, tested in (("fitted", fitted), ("reserve", reserve)):
                        streams = [bytes(key[x] for x in row) for row in tested]
                        violations = sum(pair in forbidden for seq in streams for pair in zip(seq, seq[1:]))
                        canonical = sum(encode("".join(words[t] for t in seq)) == seq for seq in streams)
                        recorded = fit_result[tag]
                        assert recorded["violations"] == violations
                        assert recorded["canonical_panels"] == canonical
                        if tag == "fitted":
                            assert violations == 0 and canonical == len(tested)
                        if family == "plant":
                            assert recorded["exact_tokens"] == sum(key[x] == true_key[x] for p in tested for x in p)
                    checked += 1
    assert checked == 16
    receipt = dict(status="PASS", checked_witnesses=checked, grammar_pairs=n*n,
                   natural_passages=64, audit_sha256=digest(Path(__file__).read_bytes()),
                   result_sha256=digest(result_bytes), equivalent_keys_per_fit=charts_per_fit)
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
