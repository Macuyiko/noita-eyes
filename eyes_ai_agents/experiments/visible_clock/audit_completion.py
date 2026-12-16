"""Replay all inputs, inverse transitions, and observed passage equalities."""

import hashlib
import json
from pathlib import Path

from run import CORPUS, HERE, sha


def main():
    data = HERE/"completion.json"
    receipt = json.loads(data.read_bytes())
    phase = json.loads((HERE/"result.json").read_bytes())
    checks = json.loads((HERE/"audit.json").read_bytes())
    assert checks["status"] == "PASS" and checks["result_sha256"] == sha(HERE/"result.json")
    assert all(not c["auxiliary"] for c in checks["conditions"])
    assert receipt["phase_result_sha256"] == sha(HERE/"result.json")
    assert receipt["source_sha256"] == sha(HERE/"complete.py")
    assert receipt["corpus_sha256"] == sha(CORPUS)
    rows = json.loads(CORPUS.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    reports = []
    for fit in receipt["fits"]:
        start, trim, phases, table = (fit[k] for k in ("start","trim","phases","table"))
        case, = [r for r in phase["cases"] if r["period"] == 2 and r["depth"] == 1
                 and r["start"] == start and r["trim"] == trim]
        assert phases == case["examples"][2][0]
        assert len(table) == 2 and all(len(matchings) == 37 for matchings in table)
        reverse_table = []
        for matchings in table:
            for u in range(37):
                assert sorted(matchings[u]) == list(range(83))
                assert all(i != b for i,b in enumerate(matchings[u]))
            reverse_table.append([{b:a for a,b in enumerate(m)} for m in matchings])
            for a in range(83):
                assert len({matchings[u][a] for u in range(37)}) == 37
        codes = {}
        for panel, (name, row) in enumerate(rows.items()):
            for t in range(start+1, len(row)):
                now = (t+phases[panel]) % 2
                a,b = row[t-1:t+1]
                u, = [u for u, m in enumerate(table[now]) if m[a] == b]
                assert reverse_table[now][u][b] == a
                codes[name,t] = u
        assert set(codes.values()) == set(range(37))
        ties = 0
        for p,a,q,b,n in phase["spans"]:
            for i in range(trim, n):
                assert codes[p,a+i] == codes[q,b+i]
                ties += 1
        assert ties == (236 if trim == 0 else 228)
        assert len(codes) == 1036-9*(start+1)
        payload = json.dumps([phases, table],separators=(",", ":")).encode()
        reports.append(dict(start=start, trim=trim, symbols=len(codes), ties=ties, states=166,
                            table_entries=2*37*83, key_sha256=hashlib.sha256(payload).hexdigest()))
    assert len(reports) == 4
    summary = dict(status="PASS", fits=reports, completion_sha256=sha(data),
                   phase_audit_sha256=sha(HERE/"audit.json"), audit_sha256=sha(Path(__file__)))
    (HERE/"verified.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
