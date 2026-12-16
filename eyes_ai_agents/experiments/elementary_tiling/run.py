import hashlib
import itertools
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GEOMETRY = ROOT / "data/raw/messages.txt"
SOURCE = ROOT / "experiments/large_eye_orbits/result.json"
BUDGET = 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def measures(c, shape):
    glyph = {}
    for v, vertices in zip(c, shape, strict=True):
        for i, g in enumerate(vertices):
            xy = tuple(g)
            assert xy not in glyph
            glyph[xy] = (v//25, v//5%5, v%5)[i]
    return glyph


def all_faces(glyph, steps=(1,)):
    real = {(r, 2*c+(r&1)): (r,c) for r,c in glyph}
    faces = set()
    for r,x in real:
        for step in steps:
            if (r,x+2*step) not in real:
                continue
            left, right = real[r,x], real[r,x+2*step]
            for s in (r-step,r+step):
                if (s,x+step) in real:
                    pair = (left,right) if s > r else (right,left)
                    faces.add((*pair, real[s,x+step]))
    return faces


def key(face):
    return min(r for r,c in face), sum(2*c+(r&1) for r,c in face), face


def optimize(tag, corpus, canonical, protected, must_keep, preserve_histogram, steps):
    glyph = measures(corpus, canonical)
    can = set(canonical)
    raw_faces = all_faces(glyph, steps)
    assert can <= raw_faces and sorted(can, key=key) == list(canonical)
    terms = {face: sum(w*glyph[g] for w,g in zip((25,5,1),face,strict=True)) for face in raw_faces}
    faces = sorted([t for t,v in terms.items() if v <= 82], key=key)
    assert can <= set(faces)
    var = {}
    m = cp_model.CpModel()
    memberships = defaultdict(list)
    congruent = defaultdict(list)
    for i, f in enumerate(faces):
        v = m.new_bool_var(f"tile{i}")
        var[f] = v
        for g in f:
            memberships[g].append(v)
        congruent[terms[f]].append(i)
    for g in glyph:
        m.add_exactly_one(memberships[g])
    for tile in protected:
        m.add(var[tile] == 1)
    for v in must_keep:
        m.add_bool_or(var[faces[i]] for i in congruent[v])
    if preserve_histogram:
        counts = Counter(corpus)
        for v in range(83):
            m.add(sum(var[faces[i]] for i in congruent[v]) == counts[v])
    # If two equal-valued tiles are both selected, require at least one tile
    # between them in the declared top-row then centroid order.
    for indexes in congruent.values():
        for a,b in itertools.combinations(indexes, 2):
            if set(faces[a]) & set(faces[b]):
                continue
            m.add_bool_or([~var[faces[a]], ~var[faces[b]]] + [var[f] for f in faces[a+1:b]])
    noncanonical = [var[f] for f in faces if f not in can]
    m.add(sum(noncanonical) >= 1)
    m.minimize(sum(noncanonical))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = BUDGET
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(m)
    output = HERE / (tag+".log")
    output.write_text("".join(log), encoding="utf-8")
    packet = dict(tag=tag, status=solver.status_name(status), branches=solver.num_branches,
                  conflicts=solver.num_conflicts, seconds=solver.wall_time,
                  search_started="Starting search at" in "".join(log), log_sha256=sha(output.read_bytes()),
                  geometric_faces=len(raw_faces), faces_in_range=len(faces), preserve_histogram=preserve_histogram,
                  side_lengths=steps)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        chosen = [f for f in faces if solver.value(var[f])]
        packet.update(tiles=chosen, symbols=[terms[f] for f in chosen],
                      new_triangles=round(solver.objective_value),
                      best_bound=solver.best_objective_bound)
    print(tag, packet["status"], packet.get("new_triangles"), packet["branches"], flush=True)
    return packet


def main():
    corpus_raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(corpus_raw)["full"]
    geometry = GEOMETRY.read_bytes()
    primary = runpy.run_path(str(ROOT / "eyes.py"))
    values, tiles = primary["parse_transcription"](GEOMETRY)
    assert values == corpus and sum(map(len, corpus.values())) == 1036
    prior = SOURCE.read_bytes()
    report = json.loads(prior)
    assert report["corpus_sha256"] == sha(corpus_raw)
    specs = report["spans"][:8]
    active = {p for scope in specs for p in (scope[0],scope[2])}
    cases = []
    for p in corpus:
        if p in active:
            continue
        others = {c for q,row in corpus.items() if q != p for c in row}
        must_keep = sorted(set(corpus[p])-others)
        shapes = tuple(tuple(tuple(g) for g in t) for t in tiles[p])
        for side_lengths in ((1,), (1,2)):
            for histogram in (False, True):
                tag = f"{p}_s{side_lengths[-1]}_{'hist' if histogram else 'range'}"
                packet = optimize(tag, corpus[p], shapes, shapes[:26], must_keep, histogram, side_lengths)
                packet["panel"] = p
                packet["must_keep"] = must_keep
                cases.append(packet)
    result = dict(corpus_sha256=sha(corpus_raw), geometry_sha256=sha(geometry), prior_sha256=sha(prior),
                  source_sha256=sha(Path(__file__).read_bytes()), prior_exposure=True,
                  coordinates="raw trigrams are zero-based/header-inclusive; glyph vertices are zero-based row/column",
                  budget_seconds=BUDGET, cases=cases)
    (HERE / "result.json").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
