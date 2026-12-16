import hashlib
import itertools
import json
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def transpile(payload):
    rows = {}
    name = None
    for line in payload.decode("utf-8").splitlines():
        fields = re.fullmatch(r"Message [0-9]+ [(](East|West) ([0-9]+)[)]", line.strip())
        if fields:
            name = fields[1][0]+fields[2]
            rows[name] = []
        elif name and re.fullmatch(r"[0-4]+5", line):
            rows[name].append(tuple(map(int, line[:-1])))
        elif name and not line.strip():
            name = None
    return rows


def object_shapes(rows, n):
    # Direct formula independent of cursor-based extraction.
    faces = []
    for i in range(n):
        pair, cell = divmod(i, 26)
        row = pair*2
        column = 3*(cell//2)
        corners = ((row,column), (row,column+1), (row+1,column)) if cell%2 == 0 else (
            (row+1,column+2), (row+1,column+1), (row,column+2))
        assert all(c < len(rows[r]) for r,c in corners)
        faces.append(corners)
    return faces


def clique_faces(points, size):
    x = {p: 2*p[1]+p[0]%2 for p in points}
    inverse = {(p[0], dx): p for p,dx in x.items()}
    adjacent = lambda a,b: (a[0] == b[0] and abs(x[a]-x[b]) == 2*size or
                             abs(a[0]-b[0]) == size and abs(x[a]-x[b]) == size)
    found = set()
    for p in points:
        r = p[0]
        around = [inverse[path] for path in (
            (r,x[p]-2*size),(r,x[p]+2*size),
            (r-size,x[p]-size),(r-size,x[p]+size),
            (r+size,x[p]-size),(r+size,x[p]+size)) if path in inverse]
        for a,b in itertools.combinations(around, 2):
            if not adjacent(a,b):
                continue
            rest = [p,a,b]
            edge_left, edge_right = sorted([q for q in rest if sum(t[0] == q[0] for t in rest)==2])
            tip, = set(rest)-{edge_left,edge_right}
            base = (edge_left,edge_right) if tip[0] > edge_left[0] else (edge_right,edge_left)
            found.add((*base,tip))
    return found


def ord_key(face):
    return min(r for r,c in face), sum(2*c+(r%2) for r,c in face), face


def forced_cover(points, faces):
    missing = set(points)
    enabled = set(faces)
    steps = []
    while missing:
        coverage = Counter(g for f in enabled for g in f)
        if not all(coverage[q] for q in missing):
            return None, steps
        unit = min((q for q in missing if coverage[q] == 1), default=None)
        if unit is None:
            return None, steps
        found, = [f for f in enabled if unit in f]
        steps.append([unit, found])
        missing.difference_update(found)
        enabled = {f for f in enabled if not (set(found) & set(f))}
    return {f for q,f in steps}, steps


def count_small_trades(canonical, tiles, limit):
    owner = {p: i for i,t in enumerate(canonical) for p in t}
    faces = {frozenset(t) for t in tiles}
    old = {frozenset(t) for t in canonical}
    touch = defaultdict(list)
    for t in faces:
        ids = frozenset(owner[p] for p in t)
        for p in t:
            touch[p].append((t, ids))

    @lru_cache(None)
    def exists(owners, occupied):
        if len(owners) > limit:
            return False
        required = set().union(*(set(canonical[k]) for k in owners)) - occupied
        if not required:
            return True
        p = min(required)
        return any(exists(owners|targets, occupied|f)
                   for f,targets in touch[p] if not occupied & f and len(owners|targets) <= limit)

    for f in faces-old:
        assert not exists(frozenset(owner[p] for p in f), f)
    return exists.cache_info().currsize


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    raw_rows = (ROOT / "data/raw/messages.txt").read_bytes()
    expected = json.loads(raw)["full"]
    original = (HERE / "result.json").read_bytes()
    result = json.loads(original)
    assert result["corpus_sha256"] == sha(raw) and result["geometry_sha256"] == sha(raw_rows)
    assert result["source_sha256"] == sha((HERE / "run.py").read_bytes())
    rows = transpile(raw_rows)
    assert list(rows) == list(expected) and sum(map(len, expected.values())) == 1036
    unique = {}
    records = defaultdict(list)
    for run in result["cases"]:
        records[run["panel"]].append(run)
    def symbols(grid, tiles):
        return [sum(w*grid[p] for w,p in zip((25,5,1),t,strict=True)) for t in tiles]

    for name in rows:
        grid = {(r,c): d for r,line in enumerate(rows[name]) for c,d in enumerate(line)}
        can = object_shapes(rows[name], len(expected[name]))
        assert symbols(grid, can) == expected[name]
        assert len({p for triangle in can for p in triangle}) == len(grid) == 3*len(can)
        local = clique_faces(set(grid), 1)
        propagated, steps = forced_cover(grid, local)
        assert propagated == set(can)
        info = dict(glyphs=len(grid), faces=len(local), forced=len(steps), certificate=steps)
        if records[name]:
            any_steps = local | clique_faces(set(grid), 2)
            info["geometric_trade_bound_checks"] = count_small_trades(can, any_steps, 3)
        for rec in records[name]:
            log = (HERE / (rec["tag"]+".log")).read_bytes()
            assert rec["log_sha256"] == sha(log)
            if "tiles" not in rec:
                continue
            found = [tuple(map(tuple,g)) for g in rec["tiles"]]
            assert set(found) <= any_steps and sorted(found, key=ord_key) == found
            assert Counter(p for f in found for p in f) == Counter(grid.keys())
            assert set(can[:26]) <= set(found)
            v = symbols(grid,found)
            assert v == rec["symbols"] and max(v) <= 82
            assert v[:26] == expected[name][:26]
            assert all(a != b for a,b in zip(v,v[1:]))
            combined = {x for k,seq in expected.items() if k != name for x in seq}|set(v)
            assert combined == set(range(83))
            assert len(set(found)-set(can)) == rec["new_triangles"] == 4
        unique[name] = info
        print(name, len(steps), info.get("geometric_trade_bound_checks"), flush=True)
    report = dict(status="PASS", corpus_sha256=sha(raw), result_sha256=sha(original),
                  source_sha256=sha(Path(__file__).read_bytes()), unique=unique)
    (HERE / "audit.json").write_text(json.dumps(report, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
