"""Exact key-domain diagnostic when the planted routes are supplied."""

from collections import Counter
import json
from pathlib import Path

from run import HERE, P, decode, sha


def rows_to_constraints(rows, moves):
    constraints = []
    for panel,(word,directions) in enumerate(zip(rows,moves)):
        visited = {0:word[0]}
        earlier = 0
        for t,(eye,move) in enumerate(zip(word[1:],directions),1):
            site = (earlier+move)%P
            other = (earlier-move)%P
            if site in visited:
                constraints.append((panel,t,visited[site],eye,True))
            if other in visited:
                constraints.append((panel,t,visited[other],eye,False))
            visited[site]=eye
            earlier=site
    return constraints


def domains(constraints):
    available = [set(range(P)) for _ in range(P)]
    for _,_,x,y,equal in constraints:
        if equal:
            available[x].intersection_update({y})
        else:
            available[x].discard(y)
    return available


def supports(available, base):
    # An allowed edge belongs to a perfect matching iff it lies on an
    # alternating cycle relative to the known perfect matching.
    inverse = {y:x for x,y in enumerate(base)}
    graph = [{inverse[y] for y in neighbors} for neighbors in available]
    closures = []
    for x in range(P):
        stack = [x]
        seen = set()
        while stack:
            y=stack.pop()
            if y not in seen:
                seen.add(y)
                stack.extend(graph[y]-seen)
        closures.append(seen)
    return [{base[j] for j in graph[i] if i in closures[j]} for i in range(P)]


def matching(available):
    assign = {}

    def augment(x, seen):
        for y in sorted(available[x]-seen):
            if y in seen:
                continue
            seen.add(y)
            if y not in assign or augment(assign[y],seen):
                assign[y]=x
                return True
        return False

    for x in sorted(range(P),key=lambda i:(len(available[i]),i)):
        if not augment(x,set()):
            return None
    return [y for _,y in sorted((x,y) for y,x in assign.items())]


def key_for_violation(available, supported, future):
    for panel,t,x,y,equal in future:
        possible = supported[x]-{y} if equal else supported[x]&{y}
        if not possible:
            continue
        narrowed = [row.copy() for row in available]
        narrowed[x] &= {min(possible)}
        alternate = matching(narrowed)
        assert alternate is not None
        return dict(panel=panel+7,t=t,violated=[x,y,equal],key=alternate)
    return None


def main():
    original = HERE/"result.json"
    frozen = json.loads(original.read_bytes())
    cases = []
    for p in frozen["plants"]:
        train = rows_to_constraints(p["rows"][:7],p["moves"][:7])
        reserve = rows_to_constraints(p["rows"][-2:],p["moves"][-2:])
        raw = domains(train)
        train_support = supports(raw,p["update"])
        all_support = supports(domains(train+reserve),p["update"])
        alternative = key_for_violation(raw,train_support,reserve)
        if alternative:
            u = alternative["key"]
            assert u != p["update"]
            assert all(decode(row,u)["moves"]==directions
                       for row,directions in zip(p["rows"][:7],p["moves"][:7]))
            failed = [i+7 for i,(row,directions) in enumerate(zip(p["rows"][-2:],p["moves"][-2:]))
                      if (decoded:=decode(row,u)) is None or decoded["moves"]!=directions]
            assert failed
            alternative["failed_panels"]=failed
        item=dict(seed=p["seed"], train_sizes=dict(sorted(Counter(map(len,train_support)).items())),
                  full_sizes=dict(sorted(Counter(map(len,all_support)).items())),
                  alternative=alternative, supported_rows=[sorted(row) for row in train_support])
        cases.append(item)
        print(p["seed"],item["train_sizes"],item["full_sizes"],
              alternative and alternative["failed_panels"],flush=True)
    report=dict(source_sha256=sha(Path(__file__)),result_sha256=sha(original),cases=cases)
    (HERE/"oracle.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
