import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(key, heads):
    assert sorted(key) == list(range(83))
    slots = {card: q for q, card in enumerate(key)}
    output = []
    for h in heads:
        assert 0 <= h < 41
        labels = {q: card for card, q in slots.items()}
        j = (h + 33) % 83
        output.append(labels[h])
        slots[labels[h]], slots[labels[j]] = j, h
        slots = {c: (q + 8) % 83 for c, q in slots.items()}
    return output


def main():
    data = read(HERE / "result.json")
    for name, h in data["hashes"].items():
        assert sha(ROOT / name) == h
    raw = read(ROOT / "data/corpus.json")
    datasets = [read(ROOT / f"experiments/naugam_frequency_tempering/source{i}.json")["rows"] for i in range(2)]
    datasets.append([raw["full"][name] for name in raw["names"]])
    summaries = []
    for rows, arms in zip(datasets, data["cases"], strict=True):
        expected = []
        for i, row in enumerate(rows):
            for width in [16, 24, 32, len(row) - 1]:
                windows = [(len(set(row[end-width:end])), end-width, end) for end in range(width + 1, len(row) + 1)]
                _, start, end = min(windows)
                expected.append([i, start, end])
        outcomes = []
        for arm, group in enumerate(arms):
            assert [r["interval"] for r in group["answers"]] == expected
            solved = set()
            for i, record in enumerate(group["answers"]):
                panel, start, end = record["interval"]
                cut = record["cut"] - start
                left = right = cut
                order = record["order"]
                assert len(order) == end - start and sorted(order) == list(range(end - start))
                if arm == 0:
                    assert cut == 0 and order == sorted(order)
                if arm == 1:
                    assert cut == end - start and order == sorted(order, reverse=True)
                for t in order:
                    if t == left - 1:
                        left -= 1
                    else:
                        assert t == right
                        right += 1
                assert left == 0 and right == end - start
                if record["status"] == "WITNESS":
                    assert record["nodes"] <= 100000
                    assert replay(record["key"], record["heads"]) == rows[panel][start:end]
                    solved.add(i)
                else:
                    assert record["status"] == "UNKNOWN" and record["nodes"] == 100000
            outcomes.append(solved)
        union = set.union(*outcomes)
        summaries.append(dict(witness_counts=[len(x) for x in outcomes],
             widths=[[sum(i % 4 == j for i in x) for j in range(4)] for x in outcomes],
             union=len(union), whole_bodies=sum(i % 4 == 3 for i in union),
             center_only=[expected[i] for i in sorted(outcomes[2] - outcomes[0] - outcomes[1])]))
    out = dict(status="PASS", result_sha256=sha(HERE / "result.json"), checker_sha256=sha(HERE / "check.py"),
               summaries=summaries)
    (HERE / "audit.json").write_text(json.dumps(out, indent=2))
    print(out)


if __name__ == "__main__":
    main()
