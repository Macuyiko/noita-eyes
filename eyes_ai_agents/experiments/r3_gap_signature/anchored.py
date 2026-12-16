"""Compare equal trigger gaps from the last shared deck of each panel pair."""

import json
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path

from audit import consistent
from run import CORPUS, EARLY, HERE, ROOT, SOURCES, TREE, digest, tape_tree


def panel_marks(rows,route):
    flags = defaultdict(list)
    for t,mask in route:
        for p in range(len(rows)):
            if mask >> p & 1:
                flags[p].append(t)
    return [tuple(sorted(flags[p])) for p in range(len(rows))]


def observations(rows,marks,n,s):
    groups = defaultdict(list)
    for (p,a),(q,b) in combinations(enumerate(marks),2):
        prefix = 0
        while prefix < min(len(a),len(b)) and a[prefix] == b[prefix]:
            prefix += 1
        if prefix == min(len(a),len(b)):
            continue
        anchor = a[:prefix]
        ab,bb = a[prefix],b[prefix]
        offset = ((ab-bb)*s) % n
        for ta,tb in zip(a[prefix:],b[prefix:]):
            if ta-ab != tb-bb:
                break
            groups[anchor].append((rows[p][ta],rows[q][tb],offset,p,q,ta,tb,ab,bb))
    return groups


def verdict(rows,route,n,s):
    candidates = observations(rows,panel_marks(rows,route),n,s)
    evidence = None
    for history,records in candidates.items():
        if not consistent([r[:3] for r in records],n):
            clash = next((r for r in records if (r[0] == r[1]) != (r[2] == 0)),None)
            evidence = dict(history=history,clash=clash,equations=len(records))
            break
    return evidence,sum(len(r) for r in candidates.values())


def exact_decks(rows,tapes,root,g,s):
    common = {(): root}
    for tape,row in zip(tapes,rows,strict=True):
        history = ()
        deck = root
        for raw,head in enumerate(tape,1):
            assert deck[head] == row[raw]
            if head:
                deck = deck[s:]+deck[:s]
            else:
                history = (*history,raw)
                deck = tuple(deck[i] for i in g)
                assert common.setdefault(history,deck) == deck
    return common


def verify_real(rows,tapes,root,g,s):
    n = len(root)
    anchors = exact_decks(rows,tapes,tuple(root),g,s)
    trees = tape_tree(tapes)
    reps = observations(rows,panel_marks(rows,trees),n,s)
    for h,records in reps.items():
        q = anchors[h]
        assert all((q.index(a)-q.index(b))%n == d for a,b,d,*_ in records)
    assert verdict(rows,trees,n,s)[0] is None
    return sum(len(v) for v in reps.values())


def tiny_fixed():
    from itertools import permutations,product

    n = 5
    choices = list(permutations(range(n)))
    tapes = ((0,1,0,1,0,1),(0,1,1,0,1,0),(0,1,1,0,1,0))
    count = 0
    for q,g,s in product(choices,[g for g in choices if g.index(0)>1],(2,3)):
        rows = []
        for tape in tapes:
            d = q
            row = [0]
            for head in tape:
                row.append(d[head])
                d = d[s:]+d[:s] if head else tuple(d[i] for i in g)
            rows.append(row)
        count += verify_real(rows,tapes,q,g,s)
    return count


def main():
    corpus = json.loads(CORPUS.read_bytes())
    names = corpus["names"]
    rows = [corpus["full"][p] for p in names]
    assert sum(map(len,rows)) == 1036
    old = json.loads(EARLY.read_bytes())
    tested_controls = [verify_real(f["rows"],f["tapes"],f["root"],f["g"],f["s"]) for f in old["plants"]]
    for source in SOURCES:
        f = json.loads(source.read_bytes())
        wanted = [[0]+f["ciphertext"][p] for p in names]
        tested_controls.append(verify_real(wanted,[f["tapes"][p] for p in names],f["key"],f["updates"][1],37))
    results = {}
    inputs = [CORPUS,EARLY,*SOURCES,Path(__file__),HERE/"run.py",HERE/"audit.py",HERE/"ANCHOR_PLAN.md"]
    for parent,filename in ((TREE,"result"),(TREE,"tied"),(HERE,"result"),(HERE,"shortcut"),(HERE,"relations")):
        path = parent/f"{filename}.json"
        inputs.append(path)
        doc = json.loads(path.read_bytes())["target"]
        scope = {filename:doc} if parent == TREE else doc
        outcome = {}
        for kind,params in scope.items():
            totals = Counter()
            example = None
            for width,settings in params.items():
                for s,r in settings.items():
                    surviving = 0
                    for index,(_,mask,route) in enumerate(r["witnesses"]):
                        marks = panel_marks(rows,route)
                        common_first = all(marks) and len({t[0] for t in marks}) == 1
                        found,checked = verdict(rows,route,83,int(s))
                        totals.update(trees=1,equations=checked,rejected=int(found is not None),
                                      synchronized_first=int(common_first))
                        if found:
                            if example is None and found["clash"] is not None:
                                example = dict(width=width,stride=s,witness=index,evidence=found)
                        else:
                            surviving |= mask
                    totals.update(covered=surviving.bit_count(),original=r["possible"].bit_count())
            outcome[kind] = dict(summary=totals,example=example)
        results[f"{parent.name}/{filename}"] = outcome
        print(parent.name,filename,outcome,flush=True)
    out = dict(target=results,control_equations=tested_controls,tiny_equations=tiny_fixed(),
               hashes={str(p.relative_to(ROOT)):digest(p) for p in inputs})
    (HERE/"anchored.json").write_text(json.dumps(out,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
