import hashlib
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signature(word):
    return tuple(word.index(x) for x in word)


def physical(key, heads):
    locations = {card: position for position, card in enumerate(key)}
    outputs = []
    for h in heads:
        assert 0 <= h < 41
        cards = {position: card for card, position in locations.items()}
        j = (h + 33) % 83
        outputs.append(cards[h])
        locations[cards[h]], locations[cards[j]] = j, h
        locations = {card: (position + 8) % 83 for card, position in locations.items()}
    return signature(outputs)


def main():
    forward, reverse = (read(HERE / name) for name in ("result.json", "reverse.json"))
    for base, data in [(ROOT, forward), (HERE, reverse)]:
        for name, sha in data["hashes"].items():
            assert digest(base / name) == sha
    target = read(ROOT / "data/corpus.json")
    rows = [read(ROOT / f"experiments/naugam_frequency_tempering/source{i}.json")["rows"] for i in range(2)]
    rows.append([target["full"][name] for name in target["names"]])
    verified = []
    for panels, case, second in zip(rows, forward["cases"], reverse["cases"], strict=True):
        assert sum(map(len, panels)) == 1036
        expected = defaultdict(list)
        for i, panel in enumerate(panels):
            for width in range(5, 11):
                for last in range(width, len(panel)):
                    start = last - width + 1
                    word = panel[start:last + 1]
                    if len(set(word)) <= width - 2:
                        expected[signature(word)].append([i, start, last + 1])
        remaining = {signature(r["pattern"]): r for r in second["results"]}
        count = dict(patterns=0, windows=0, reverse_witnesses=0)
        for entry in case["results"]:
            word = signature(entry["pattern"])
            assert sorted(entry["intervals"]) == sorted(expected.pop(word))
            if entry["status"] == "UNKNOWN":
                assert entry["nodes"] == 200000
                reverse_entry = remaining.pop(word)
                assert reverse_entry["status"] == "WITNESS" and reverse_entry["intervals"] == entry["intervals"]
                candidate = reverse_entry["forward_witness"]
                key, heads = candidate["key"], candidate["heads"]
                count["reverse_witnesses"] += 1
            else:
                assert entry["status"] == "WITNESS"
                key, heads = list(range(83)), entry["heads"]
            assert sorted(key) == list(range(83))
            assert physical(key, heads) == word
            count["patterns"] += 1
            count["windows"] += len(entry["intervals"])
        assert not expected and not remaining
        assert count["patterns"] == case["selected_patterns"] and count["windows"] == case["selected_windows"]
        verified.append(count)
    result = dict(status="PASS", verified=verified, forward_sha256=digest(HERE / "result.json"),
                  reverse_sha256=digest(HERE / "reverse.json"), checker_sha256=digest(HERE / "check.py"))
    (HERE / "audit.json").write_text(json.dumps(result, indent=2))
    print(result)


if __name__ == "__main__":
    main()
