import gzip
import hashlib
import itertools
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from run import BACKBONES, CHECKER, CORPUS, HERE, ROOT, SOURCE, WINDOW, encode, read, sha


def signature(chart):
    children = [[] for _ in range(4)]
    for child, z in enumerate(chart):
        parent = 3 if z == 0 else (z - 1) // 2
        children[parent].append((z, child))

    def visit(node):
        return tuple(sorted((0 if z == 0 else 1 if z % 2 else 2, visit(child))
                            for z, child in children[node]))

    def reaches_spare(node):
        seen = set()
        while chart[node]:
            if node in seen:
                return False
            seen.add(node)
            node = (chart[node] - 1) // 2
        return True

    if all(reaches_spare(node) for node in range(3)):
        return visit(3)
    return None


def catalogue():
    exact = {s for chart in itertools.product(range(7), repeat=3) if (s := signature(chart)) is not None}
    ours = {signature(chart) for _, chart in BACKBONES}
    assert len(ours) == len(BACKBONES) == 10 and exact == ours
    return len(exact)


def verify(record, body, chart):
    deck, word, third = (record[k] for k in ("deck", "word", "recipe"))
    assert len(third) == 41 and third[:3] == chart and sorted(deck) == list(range(83))
    assert all(0 <= a <= 6 for a in third)
    book = []
    for u, k in enumerate(third):
        h, t = 2 * u + 1, 2 * u + 2
        assert k not in (h, t)
        p = list(range(83))
        p[h], p[t], p[k] = k, h, t
        book.append(p)
    a, b, length = WINDOW
    assert word[a:a + length] == word[b:b + length]
    state = deck[:]
    for u, x in zip(word, body, strict=True):
        assert 0 <= u < 41 and state[2 * u + 1] == x
        state = [state[i] for i in book[u]]
    for u, x in zip(reversed(word), reversed(body), strict=True):
        t = state.index(x)
        assert t >= 2 and t % 2 == 0 and u == (t - 2) // 2
        restored = [None] * 83
        for i, j in enumerate(book[u]):
            restored[j] = state[i]
        state = restored
    assert state == deck


def cert(tag, body, chart, row):
    variables, clauses, _, _ = encode(body, chart, WINDOW, 38)
    assert (variables, len(clauses)) == (row["variables"], row["clauses"])
    digest = hashlib.sha256(f"p cnf {variables} {len(clauses)}\n".encode("ascii"))
    for c in clauses:
        digest.update((" ".join(map(str, c)) + " 0\n").encode("ascii"))
    keys = [tag + ext for ext in (".cnf.gz", ".drat.gz")]
    assert digest.hexdigest() == row["archives"][keys[0]]["raw"]
    assert sha(HERE / (tag + ".verify.log")) == row["log_sha256"]
    with tempfile.TemporaryDirectory(prefix="eye-tree-proof-") as folder:
        cnf, proof = (Path(folder) / name.removesuffix(".gz") for name in keys)
        for name, path in zip(keys, (cnf, proof), strict=True):
            entry = row["archives"][name]
            assert sha(HERE / name) == entry["gzip"]
            with gzip.open(HERE / name, "rb") as source, path.open("wb") as dest:
                shutil.copyfileobj(source, dest)
            assert sha(path) == entry["raw"]
        process = subprocess.run([str(CHECKER), str(cnf), str(proof), "-I", "-w", "-t", "65"],
                                 timeout=80, capture_output=True)
        assert process.returncode == 0 and b"s VERIFIED" in process.stdout
        output = HERE / (tag + ".recheck.log")
        output.write_bytes(process.stdout + process.stderr)
        return sha(output)


def main():
    source = HERE / "result.json"
    data = read(source)
    for path, digest in data["hashes"].items():
        assert sha(ROOT / path) == digest
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036 and len(rows["E2"]) == 118
    assert data["tiny"] == 520 and len(data["cases"]) == catalogue()
    truth = read(SOURCE)["cases"][0]["source"]
    body = rows["E2"][3:118]
    report = {"status": "PASS", "result_sha256": sha(source), "catalogue": catalogue(), "cases": {}}
    for name, chart in BACKBONES:
        cell = data["cases"][name]
        planted = cell["source"]
        assert planted["word"] == truth["words"]["E2"] and planted["deck"] == truth["decks"]["E2"]
        verify(planted, planted["body"], chart)
        assert cell["pinned"]["status"] == "SAT"
        verify(cell["pinned"]["witness"], planted["body"], chart)
        eyes = cell["eyes"]
        case = report["cases"][name] = {"status": eyes["status"]}
        if eyes["status"] == "SAT":
            verify(eyes["witness"], body, chart)
            case["cells"], case["ties"] = 115, 30
        elif eyes["status"] == "VERIFIED_UNSAT":
            case["recheck_sha256"] = cert(name, body, chart, eyes)
        else:
            assert eyes["status"] == "UNKNOWN"
        print(name, case["status"], flush=True)
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
