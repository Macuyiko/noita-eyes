import itertools
import json
import re
import subprocess
import time

from pysat.card import CardEnc

from prepare import HERE, LABELS, cases, inspect, read, required, sha


IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def replay(rows, ties, maps, support):
    assert all(sorted(p) == list(LABELS) for p in maps)
    assert all({p[a] for p in maps} == support[a] for a in LABELS)
    lookup = {}
    for a, b in itertools.permutations(LABELS, 2):
        for i, p in enumerate(maps):
            c = p[b] if p[a] == b else p[a]
            assert c != b and (a,b,c) not in lookup
            lookup[a,b,c] = i
    inverses = [[p.index(a) for a in LABELS] for p in maps]
    for (a,b,c), i in lookup.items():
        inv = inverses[i]
        assert (inv[b] if inv[c] == b else inv[c]) == a
    inputs = {(panel,j): lookup[tuple(row[j-2:j+1])]
              for panel, row in rows.items() for j in range(3,len(row))}
    assert len(inputs) == 1009
    assert all(inputs[tuple(l)] == inputs[tuple(r)] for l,r in (t["cells"] for t in ties))
    return dict(states=len(lookup), emissions=len(inputs), ties=len(ties),
                maps_sha256=sha_bytes(bytes(x for p in maps for x in p)))


def sha_bytes(data):
    import hashlib
    return hashlib.sha256(data).hexdigest()


def encode(path, classes, support, source, ties):
    record, parts, identities, excludes = inspect(classes, support, True)
    assert not record["conflicts"] and not record["hall"]
    k = len(support[0])
    row0 = sorted(support[0])
    colors = {}
    ring = source["ring"]
    ranked = {a:i for i,a in enumerate(ring)}
    code_by_color = [(ranked[b]-ranked[0])%len(ring) for b in row0]
    known = [[ring[(ranked[a]+code)%len(ring)] for a in LABELS] for code in code_by_color]
    valid = replay(source["rows"], ties, known, support)
    for i, group in enumerate(parts):
        witnesses = {code_by_color.index((ranked[b]-ranked[a])%len(ring)) for a,b in group}
        colors[i], = witnesses
    assert all(colors[a] != colors[b] for a,b in excludes)
    assert all(colors[identities[0,b]] == c for c,b in enumerate(row0))
    count = 0
    top = len(parts)*k
    with path.open("x+", encoding="ascii", newline="\n") as out:
        placeholder = f"p cnf {0:012d} {0:012d}\n"
        out.write(placeholder)

        def add(clause):
            nonlocal count
            out.write(" ".join(map(str,clause)) + " 0\n")
            count += 1

        for i in range(len(parts)):
            exact = CardEnc.equals(list(range(i*k+1,(i+1)*k+1)), bound=1, top_id=top)
            top = exact.nv
            for clause in exact.clauses:
                add(clause)
        for a,b in sorted(excludes):
            for c in range(1,k+1):
                add([-a*k-c, -b*k-c])
        for c,b in enumerate(row0,1):
            add([identities[0,b]*k+c])
        out.seek(0)
        header = f"p cnf {top:012d} {count:012d}\n"
        assert len(header) == len(placeholder)
        out.write(header)
    return identities, len(parts), dict(vars=top, clauses=count, conflicts=len(excludes),
              known=valid, formula_sha256=sha(path))


def run(tag, path, identities, n, support, source, ties):
    name = f"eyes-permutation-coloring-{tag}"
    cmd = ["docker", "run", "--rm", "--name", name, "--cpus=16", "--memory=24g",
           "--mount", f"type=bind,source={path},target=/case.cnf,readonly", IMAGE,
           "-c=16", "-solver=k", "-shr-strat=1", "-gshr-strat=-1", "-v=1", "-t=60", "/case.cnf"]
    log = HERE/f"{tag}.log"
    start = time.monotonic()
    with log.open("xb") as handle:
        try:
            p = subprocess.run(cmd, stdout=handle, stderr=subprocess.STDOUT, timeout=90)
            exit_code = p.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker","stop","--time","3",name],capture_output=True,timeout=10)
            exit_code = None
    raw = log.read_text(encoding="utf-8", errors="replace")
    status = re.findall(r"^s (SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$",raw,re.M)
    if exit_code is None:
        verdict = "OUTER_GUARD"
    elif exit_code in (0,10,20) and len(status) == 1:
        verdict, = status
    else:
        verdict = "RUN_ERROR"
    result = dict(command=cmd, exit_code=exit_code, wall=time.monotonic()-start,
                  verdict=verdict, log_sha256=sha(log))
    if verdict == "SATISFIABLE":
        k = len(support[0])
        values = {int(value) for row in re.findall(r"^v (.+)$",raw,re.M)
                  for value in row.split()}
        colors = []
        for i in range(n):
            color, = (c for c in range(k) if i*k+c+1 in values)
            colors.append(color)
        maps = [[None]*len(LABELS) for _ in range(k)]
        for (a,b), i in identities.items():
            maps[colors[i]][a] = b
        result.update(replay=replay(source["rows"],ties,maps,support), maps=maps)
    print(tag, verdict, round(result["wall"],3), flush=True)
    return result


def main():
    policy = HERE.parent/"suffix_ring_all_inside/result.json"
    ties = read(policy)["retained"]
    trials = []
    for tag, classes, table, plant in cases():
        if not plant:
            continue
        support = list(map(set,table))
        path = HERE/f"{tag}.cnf"
        identities,n,encoded = encode(path,classes,support,plant,ties)
        print(tag,encoded["vars"],encoded["clauses"],flush=True)
        native = run(tag,path,identities,n,support,plant,ties)
        trials.append(dict(name=tag, **encoded, native=native))
        (HERE/"native.json").write_text(json.dumps(dict(cases=trials, code_sha256=sha(HERE/"native.py")),
                                                   indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
