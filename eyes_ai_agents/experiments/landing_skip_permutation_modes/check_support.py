import json

from check import HERE, LABELS, branch_maps, read, sha


def main():
    support_path = HERE / "support.json"
    result = read(support_path)
    base = HERE / "result.json"
    files = [base, HERE.parent / "suffix_ring_landing_skip/sources.json",
             HERE / "SUPPORT_PLAN.md", HERE / "support.py"]
    assert result["hashes"] == {p.name: sha(p) for p in files}
    prior = read(base)["cases"]
    count = 0
    for certificate, i, k in zip(result["cases"], (0, 1, 2, 2), (42, 42, 17, 37), strict=True):
        assert certificate["k"] == k and certificate["verdict"] == "SUPPORT_SAT"
        matrix = [set(row) for row in certificate["support"]]
        assert len(matrix) == len(LABELS)
        assert all(len(row) == k and row.issubset(LABELS) for row in matrix)
        assert all(sum(c in row for row in matrix) == k for c in LABELS)
        groups = prior[i]["cases"][1]["classes"]
        modes = [frozenset((int(a), b) for a, b in x.items()) for x in certificate["selected"]]
        for group, selected in zip(groups, modes, strict=True):
            assert selected in branch_maps(group)
            for a, b in selected:
                assert b in matrix[a]
            for a, b in selected:
                if a != b:
                    assert not any(x == b and c in matrix[a] for x, c in selected)
            count += 1
    audit = dict(status="PASS", selected_modes=count, support_sha256=sha(support_path),
                 mode_audit_sha256=sha(HERE / "audit.json"))
    (HERE / "support_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(audit)


if __name__ == "__main__":
    main()
