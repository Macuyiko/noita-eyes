import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(file):
    return json.loads((ROOT / file).read_bytes())


def decode(row, answer, active, active_noops=False):
    hidden = answer["hidden"]
    position = list(range(83))
    output = []
    for card in row:
        head = position[card]
        if head not in active:
            break
        a, b = answer["extra"][head]
        assert 0 <= a <= b < 83
        if not (active_noops and a == b and head not in answer["used"]):
            assert not {a, b} & {head, hidden}
        output.append(head)
        permutation = list(range(83))
        permutation[head], permutation[hidden] = hidden, head
        if a != b:
            permutation[a], permutation[b] = b, a
        position = [permutation[old] for old in position]
    return output


def main():
    report = load("experiments/two_swap_recovery/result.json")
    for file, digest in report["hashes"].items():
        assert hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == digest
    rows = {n: row[1:] for n, row in load("data/corpus.json")["full"].items()}
    groups = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]["groups"]
    for key, answer in [(k, report[k]) for k in ("prefix", "full")]:
        if answer["status"] != "sat":
            print(key, answer["status"], answer.get("reason"))
            continue
        used = set(answer["used"])
        assert answer["hidden"] not in used
        assert used == {head for word in answer["word"].values() for head in word}
        body = {n: row[:18] if key == "prefix" else row for n, row in rows.items()}
        result = {n: decode(row, answer, used) for n, row in body.items()}
        assert result == answer["word"]
        assert all(len(result[n]) == len(row) for n, row in body.items())
        for group in groups:
            assert len({result[n][t] for n, t in group if t < len(result[n])}) <= 1
        coverage = {n: len(decode(row, answer, used)) for n, row in rows.items()}
        print(key, len(used), "active-head coverage", coverage)
        if key == "prefix":
            extended = {n: decode(row, answer, set(range(83)) - {answer["hidden"]}, active_noops=True)
                        for n, row in rows.items()}
            violations = sum(len({extended[n][t] for n, t in group if t < len(extended[n])}) > 1
                             for group in groups)
            print("no-op padded full replay, violated groups", violations)
            receipt = {"active_head_coverage": coverage, "padded_group_violations": violations,
                       "result_sha256": hashlib.sha256(
                (HERE / "result.json").read_bytes()).hexdigest()}
            (HERE / "replay_result.json").write_text(json.dumps(receipt) + "\n")


if __name__ == "__main__":
    main()
