import hashlib
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "naugam_center_windows"
producer = runpy.run_path(str(HERE / "run.py"))
prepare, PARAM = producer["prepare"], producer["PARAM"]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def physical(key, heads, nonce=False):
    board = dict(enumerate(key))
    trajectory = [board]
    outputs = []
    for i, h in enumerate(heads):
        assert 0 <= h < (83 if nonce and i == 0 else 41)
        j = (h + 33) % 83
        outputs.append(board[h])
        next_board = {(q + 8) % 83: c for q, c in board.items()}
        next_board[(h + 8) % 83], next_board[(j + 8) % 83] = board[j], board[h]
        board = next_board
        trajectory.append(board)
    return outputs, trajectory


def check_retention(source, rows, baseline):
    count = 0
    trajectories = [physical(source["key"], heads, True) for heads in source["words"]]
    for old in baseline:
        panel, start, end = old["interval"]
        outputs, trajectory = trajectories[panel]
        assert outputs == rows[panel]
        cut = old["cut"]
        _, sides, tables = prepare(outputs[start:end], PARAM, cut - start, old["order"])
        for side, steps in enumerate(sides):
            for i, (offset, _, _, _) in enumerate(steps):
                t = start + offset + (side == 0)
                for physical_slot, card in trajectory[t].items():
                    if card in tables[side][i]:
                        stationary = (physical_slot - 8 * (t - cut)) % 83
                        assert tables[side][i][card] >> stationary & 1
                        count += 1
    return count


def main():
    result = read(HERE / "result.json")
    for filename, expected in result["hashes"].items():
        assert digest(ROOT / filename) == expected
    prior = read(PREV / "result.json")
    sources = [read(ROOT / f"experiments/naugam_frequency_tempering/source{i}.json") for i in range(2)]
    raw = read(ROOT / "data/corpus.json")
    datasets = [source["rows"] for source in sources] + [[raw["full"][name] for name in raw["names"]]]
    assert result["tiny_checks"] > 828
    summaries = []
    retention = []
    for i, (case, old, rows) in enumerate(zip(result["cases"], prior["cases"], datasets, strict=True)):
        if i < 2:
            retention.append(check_retention(sources[i], rows, old[2]["answers"]))
        witnesses = []
        prior_union = {tuple(a["interval"]) for branch in old for a in branch["answers"] if a["status"] == "WITNESS"}
        total_tables = total_rejected = total_nodes_saved = 0
        assert len(case["answers"]) == 36
        for r, b in zip(case["answers"], old[2]["answers"], strict=True):
            assert r["interval"] == b["interval"]
            panel, start, end = r["interval"]
            word = rows[panel][start:end]
            assert r["table_checks"] == len(word) * len(set(word))
            assert 0 <= r["rejected"] <= r["candidates"]
            total_tables += r["table_checks"]
            total_rejected += r["rejected"]
            if r["status"] == "WITNESS":
                assert sorted(r["key"]) == list(range(83))
                actual, _ = physical(r["key"], r["heads"])
                assert actual == word
                witnesses.append(tuple(r["interval"]))
                if b["status"] == "WITNESS":
                    assert r["key"] == b["key"] and r["heads"] == b["heads"]
            else:
                assert r["status"] == "UNKNOWN" and r["nodes"] == 100000
                assert b["status"] != "WITNESS"
            total_nodes_saved += b["nodes"] - r["nodes"]
        summaries.append(dict(witnesses=len(witnesses), added_beyond_union=sorted(set(witnesses) - prior_union),
                              whole_bodies=sum(j == 1 and k == len(rows[p]) for p, j, k in witnesses),
                              table_checks=total_tables, rejected=total_rejected, nodes_saved=total_nodes_saved))
    out = dict(status="PASS", summaries=summaries, planted_retention_checks=retention,
               result_sha256=digest(HERE / "result.json"), checker_sha256=digest(HERE / "check.py"))
    (HERE / "audit.json").write_text(json.dumps(out, indent=2))
    print(out)


if __name__ == "__main__":
    main()
