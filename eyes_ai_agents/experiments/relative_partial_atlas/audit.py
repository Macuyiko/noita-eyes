"""Independently certify all partial-atlas contradictions and replay controls."""

import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.relative_rank_feedback.audit import chartset

Q = 83
INV = [0]+[pow(a, Q-2, Q) for a in range(1, Q)]
BOOKS = {"en": "experiments/english_grimm_source/raw_2591.txt",
         "fi": "experiments/lumikki_rank_source/raw_collection.txt"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_text(locale, mode):
    lines = (ROOT/BOOKS[locale]).read_text(encoding="utf-8-sig").splitlines()
    anchors = [i for i, line in enumerate(lines)
               if re.match(r"^\*\*\* (START|END) OF THE PROJECT GUTENBERG EBOOK", line)]
    body = unicodedata.normalize("NFC", "\n".join(lines[anchors[0]+1:anchors[1]]).casefold())
    if mode == "letters":
        return "".join(c for c in body if c.isalpha())
    return " ".join("".join(c if c.isalpha() else " " for c in body).split())


def verify_sources(rows, cases):
    patterns = defaultdict(set)
    for row in rows:
        for i in range(4, len(row)):
            a, b, c = row[i-2:i+1]
            patterns[(a, b, c) if a != c else (-1,)].add(i-4)
    assert [sorted(v) for v in patterns.values() if len(v) > 1] == [[19, 24, 25, 74, 92]]
    equal_times = sorted(patterns[(-1,)])
    control_sources = {}
    for locale in BOOKS:
        for mode in ("letters", "spaces"):
            name = f"{locale}-{mode}"
            source = source_text(locale, mode)
            control_sources[name] = source
            expected = [i for i in range(len(source)-max(map(len, rows))+5)
                        if all(source[i+x] == source[i+equal_times[0]] for x in equal_times[1:])]
            subset = [c for c in cases if c["profile"] == name]
            assert [c["offsets"] for c in subset] == [[i]*9 for i in expected]
            for case in subset:
                i = case["offsets"][0]
                assert case["text"] == [source[i:i+n-4] for n in map(len, rows)]
    return control_sources


def records(rows):
    return [(*row[t-2:t+1], p, t-4) for p, row in enumerate(rows)
            for t in range(4, len(row))]


def ratio(chart, a, b, c):
    return (chart[c]-chart[b])*INV[(chart[b]-chart[a]) % Q] % Q


def root_audit(entries, mask, charts, cases, fit):
    mask = set(mask)
    covered = [row for row in entries if set(row[:3]) <= mask]
    assert len(covered) == fit["pinned_cells"]
    meaning = np.array([[ord(case["text"][p][t]) for a, b, c, p, t in covered] for case in cases])
    accepted = np.empty((len(charts), len(cases)), dtype=bool)
    for i, chart in enumerate(charts):
        values = [ratio(chart, a, b, c) for a, b, c, _, _ in covered]
        first = {}
        rep = [first.setdefault(code, j) for j, code in enumerate(values)]
        accepted[i] = np.all(meaning == meaning[:, rep], axis=1)
    assert sha(accepted.tobytes()) == fit["root_matrix_sha256"]
    assert len(fit["completion"]) == int(accepted.sum()) == fit["root_survivors"]
    assert set(map(tuple, np.argwhere(accepted))) == {
        (entry["atlas_index"], entry["source"]) for entry in fit["completion"]
    }
    return accepted.size


def train_events(entries, case):
    return {(a, b, c, case["text"][p][t]) for a, b, c, p, t in entries if p < 7}


def consistent(events, chart, base=None):
    mapping = {} if base is None else base.copy()
    for a, b, c, letter in events:
        code = ratio(chart, a, b, c)
        if mapping.setdefault(code, letter) != letter:
            return None
    return mapping


def empty_domain(mask, q, events):
    """Return a label and all free ranks checked against its newly closed triples."""
    known = set(mask)
    chart = {x: q[x] for x in known}
    mapping = consistent([e for e in events if set(e[:3]) <= known], chart)
    assert mapping is not None
    unused = sorted(set(range(Q))-set(chart.values()))
    pending = defaultdict(list)
    for event in events:
        missing = set(event[:3])-known
        if len(missing) == 1:
            pending[next(iter(missing))].append(event)
    for eye in sorted(pending, key=lambda a: (-len(pending[a]), a)):
        for y in unused:
            chart[eye] = y
            if consistent(pending[eye], chart, mapping) is not None:
                break
        else:
            return eye, len(unused)
        del chart[eye]
    raise AssertionError("No independent empty domain")


def replay_control(control, source, charts, mask):
    entries = records(control["rows"])
    case = control["case"]
    assert case["text"] == [source[i:i+len(row)-4]
                            for i, row in zip(case["offsets"], control["rows"], strict=True)]
    checks = root_audit([e for e in entries if e[-2] < 7], mask, charts, [case], control["fit"])
    returned = control["fit"]["completion"]
    assert len(returned) == 1 and returned[0]["status"] == "UNIQUE"
    q = control["chart"]
    assert returned[0]["charts"] == [q]
    assert returned[0]["atlas_index"] == control["atlas_index"]
    assert sorted(q) == list(range(Q)) and tuple(q) not in charts
    assert [q[k] for k in mask] == [charts[control["atlas_index"]][k] for k in mask]
    meaning = consistent(train_events(entries, case), q)
    assert meaning is not None
    codes = [(ratio(q, a, b, c), case["text"][p][t]) for a, b, c, p, t in entries if p >= 7]
    covered = [meaning[code] == letter for code, letter in codes if code in meaning]
    assert all(covered) and len(codes) == 226
    assert returned[0]["reserve"] == [
        dict(covered=len(covered), correct=len(covered), chart_sha256=sha(bytes(q)),
             train_table_sha256=sha(json.dumps(sorted(meaning.items())).encode()))
    ]
    return checks, len(covered)


def main():
    raw = (HERE/"result.json").read_bytes()
    result = json.loads(raw)
    for path, digest in result["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == digest
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = [corpus["full"][n] for n in corpus["names"]]
    charts = chartset()
    assert len(charts) == 443
    assert sha(bytes(v for chart in charts for v in chart)) == result["charts_sha256"]
    sources = verify_sources(rows, result["sources"])
    train_entries = [r for r in records(rows) if r[-2] < 7]
    masks = {f"raw-{i}": list(range(i, i+32)) for i in (0, 26, 51)}
    present = set(range(Q))
    triples = {tuple(r[:3]) for r in train_entries}
    while len(present) > 32:
        erase = min(present, key=lambda k: (sum(k in t and set(t) <= present for t in triples), -k))
        present.remove(erase)
    masks["dense"] = sorted(present)
    assert masks == result["masks"]
    checks = 0
    certificates = []
    coverage = []
    for control in result["controls"]:
        n, covered = replay_control(control, sources["en-spaces"], charts, masks[control["mask"]])
        checks += n
        coverage.append(covered)
    assert result["gate"] and len(coverage) == 2
    prepared = [train_events(train_entries, case) for case in result["sources"]]
    for name, mask in masks.items():
        fit = result["target"][name]
        checks += root_audit(train_entries, mask, charts, result["sources"], fit)
        for entry in fit["completion"]:
            i, j = entry["atlas_index"], entry["source"]
            label, verified = empty_domain(mask, charts[i], prepared[j])
            assert (entry["status"], entry["nodes"], entry["charts"]) == ("EMPTY", 1, [])
            certificates.append([name, i, j, label, verified])
    payload = dict(status="PASS", result_sha256=sha(raw), code_sha256=sha(Path(__file__).read_bytes()),
                   pinned_table_checks=checks, control_coverage=coverage,
                   empty_domains=certificates)
    (HERE/"audit.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(checks, len(certificates), coverage)


if __name__ == "__main__":
    main()
