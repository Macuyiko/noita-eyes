"""Cross-check the period lower bounds using explicit sets of phase offsets."""
import hashlib
import json
from collections import Counter
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data/corpus.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def audit_periods(rows, record):
    pair_diffs = {}
    for i, j in combinations(range(len(rows)), 2):
        pair_diffs[i, j] = {t-s for s, a in enumerate(rows[i])
                            for t, b in enumerate(rows[j]) if a == b}
    last = record["first_fit"]
    assert len(record["outcomes"]) == last
    for period, outcome in enumerate(record["outcomes"], 1):
        phases = [set((x, t % period) for t, x in enumerate(row)) for row in rows]
        local = any(any((x, (t+1) % period) in seen for x, t in seen) for seen in phases)
        if local:
            assert outcome["status"] == "local"
            i, x, a, b = outcome["collision"]
            assert rows[i][a] == x == rows[i][b]
            assert (a-b) % period in (1 % period, (-1) % period)
            continue
        blocked = {(i, j): {(d+step) % period for d in diffs for step in (-1, 1)}
                   for (i, j), diffs in pair_diffs.items()}
        blocked.update({(j, i): {(-x) % period for x in bad}
                        for (i, j), bad in list(blocked.items())})
        if outcome["status"] == "pair":
            assert len(blocked[tuple(outcome["pair"])]) == period
            continue
        if period == last:
            assert outcome["status"] == "fit"
            offsets = outcome["offsets"]
            combined = {(x, (t+offset) % period) for offset, row in zip(offsets, rows, strict=True)
                        for t, x in enumerate(row)}
            assert all((x, (t+1) % period) not in combined for x, t in combined)
            assert max(Counter(t for _, t in combined).values()) == record["max_observed_palette"]
            continue
        assert outcome["status"] == "exhausted"

        def exists(domains):
            if not domains:
                return True
            i, choices = min(domains.items(), key=lambda p: (len(p[1]), -p[0]))
            for value in sorted(choices, reverse=True):
                reduced = {}
                for j, domain in domains.items():
                    if j != i:
                        revised = {x for x in domain if (value-x) % period not in blocked[i, j]}
                        if not revised:
                            break
                        reduced[j] = revised
                else:
                    if exists(reduced):
                        return True
            return False

        # Anchor the last panel, a separate choice of phase origin.
        anchor = len(rows) - 1
        assert not exists({i: set(range(period)) - blocked[i, anchor] for i in range(anchor)})
    return last


def physical(rows, fixture):
    key, inputs = fixture["key"], fixture["inputs"]
    assert sha(json.dumps(key, sort_keys=True).encode()) == fixture["key_sha256"]
    palettes, offsets = key["palettes"], key["offsets"]
    assert all(len(p) == len(set(p)) == 37 for p in palettes)
    assert all(not set(a) & set(b) for a, b in zip(palettes, palettes[1:] + palettes[:1]))
    for start, row, word in zip(offsets, rows, inputs, strict=True):
        clock = start
        inverse = []
        encrypted = []
        for code, cipher in zip(word, row, strict=True):
            palette = palettes[clock]
            encrypted.append(palette[code])
            inverse.append(palette.index(cipher))
            clock = (clock + 1) % len(palettes)
        assert encrypted == row and inverse == word
    return sum(map(len, rows))


def main():
    raw = (HERE / "result.json").read_bytes()
    raw_fills = (HERE / "fills.json").read_bytes()
    result, fills = json.loads(raw), json.loads(raw_fills)
    assert result["producer_sha256"] == sha((HERE / "run.py").read_bytes())
    assert result["corpus_sha256"] == sha(CORPUS.read_bytes())
    assert fills["producer_sha256"] == sha((HERE / "fill.py").read_bytes())
    assert fills["result_sha256"] == sha(raw)
    corpus = json.loads(CORPUS.read_bytes())
    target = [corpus["full"][name] for name in corpus["names"]]
    assert corpus["names"] == ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
    assert list(map(len, target)) == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    periods = 0
    replays = 0
    log_hashes = {}
    for name, case in result["cases"].items():
        cut = int(name.split("-")[1])
        rows = case["rows"]
        scope = [row[cut:] for row in target]
        assert list(map(len, rows)) == list(map(len, scope))
        if name.startswith("eyes"):
            assert rows == scope
            i, j, t, x = case["common_reset_collision"]
            assert t >= cut and target[i][t] == x == target[j][t+1]
            fixture = fills["cases"][str(cut)]
            assert fixture["status"] in ("OPTIMAL", "FEASIBLE")
            assert len(fixture["key"]["palettes"]) == case["full"]["first_fit"]
            assert fixture["key"]["offsets"] == case["full"]["outcomes"][-1]["offsets"]
            replays += physical(rows, fixture)
            log = (HERE / f"fill-{cut}.log").read_bytes()
            assert b"Starting search" in log and b"16 workers" in log
            log_hashes[str(cut)] = sha(log)
        elif name.startswith("euler"):
            for a, b in zip(scope, rows, strict=True):
                assert a[:3-cut] == b[:3-cut] and a[-1] == b[-1]
                assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
        else:
            periods += audit_periods(rows[:7], case["train"])
            replays += physical(rows, case)
        periods += audit_periods(rows, case["full"])
    receipt = dict(status="PASS", period_checks=periods, reversible_cells=replays,
                   result_sha256=sha(raw), fill_sha256=sha(raw_fills), logs=log_hashes,
                   audit_sha256=sha(Path(__file__).read_bytes()), plan_sha256=sha((HERE / "PLAN.md").read_bytes()))
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
