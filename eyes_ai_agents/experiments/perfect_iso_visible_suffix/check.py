import itertools
import json
from pathlib import Path

from run import CORPUS,HERE,ROOT,read,sha


def reconstruct(rows,windows,trim):
    arcs = []
    for p,a,q,b,n in windows:
        forward = {}
        backward = {}
        for off in range(trim,n):
            x,y = rows[p][a+off],rows[q][b+off]
            assert forward.setdefault(x,y)==y
            assert backward.setdefault(y,x)==x
        arcs.append((forward,backward))
    return [x for x,_ in arcs]+[y for _,y in arcs]


def verify_path(record,pinned,ops):
    if record["size"]==1:
        assert not record["images"] and record["probe"] is None
        return
    probe = record["probe"]
    assert probe not in pinned
    images = {r["image"] for r in record["images"]}
    assert len(images)==record["size"]==len(record["images"]) and probe in images
    for check in record["images"]:
        state = [*pinned,probe]
        for step in check["word"]:
            state = [ops[step][x] for x in state]
        assert state==[*pinned,check["image"]]


def audit_records(rows,windows,trim,cases):
    ops = reconstruct(rows,windows,trim)
    for r in cases:
        n = r["length"]
        expected = {frozenset(row[i:i+n]) for row in rows.values() for i in range(3,len(row)-n+1)}
        assert len(expected)==r["total"]==r["checked"]
        assert r["capped"]==0
        if r["first"] is None:
            assert r["bound"]==1
            continue
        panel,s,e = r["site"]
        suffix = rows[panel][s:e]
        anchor = r["anchors"]
        assert e-s==n and s>=3 and suffix==r["suffix"]
        assert sorted(set(suffix))==anchor
        verify_path(r["first"],anchor,ops)
        verify_path(r["second"],[*anchor,r["first"]["probe"]],ops)
        assert r["first"]["size"]*r["second"]["size"]==r["bound"]
    return sum(r["total"] for r in cases)


def direct_exact(rows,windows,trim):
    result = {}
    for p,a,q,b,n in windows:
        for l in range(trim+1,n):
            diff = (rows[p][a+l-1],rows[q][b+l-1])
            if diff[0]==diff[1]:
                continue
            for r in range(l,n):
                if rows[p][a+r]!=rows[q][b+r]:
                    break
                if r+1==n or rows[p][a+r+1]!=rows[q][b+r+1]:
                    result[(p,a+l,a+r+1,q,b+l,b+r+1)] = diff
    return result


def audit_controls(first,second):
    shuffles = first["plant"]["shuffles"]
    deck_example = second["controls"]["positive"]
    for deck,record in zip(((0,2,1,3),(3,2,1,0)),deck_example,strict=True):
        states = [deck]
        emissions = []
        for code in [2]+[0]*13:
            prev = states[-1]
            emissions.append(prev[first["plant"]["heads"][code]])
            states.append(tuple(prev[i] for i in shuffles[code]))
        assert [emissions,list(states[-1])]==record
    assert deck_example[0][0][1:]==deck_example[1][0][1:] and deck_example[0][1]!=deck_example[1][1]
    reverse = second["controls"]["untied_reverse"]
    for (start,u),(out,dest) in zip(((0,2),(1,1)),reverse,strict=True):
        final = dest
        recovered = []
        for emitted in reversed(out):
            possible, = (v for v in (1,2,4) if (final+v)%83==emitted)
            recovered.append(possible)
            final = (final-possible)%83
        assert final==start and recovered==[1]*13+[u]
    assert reverse[0][0][1:]==reverse[1][0][1:] and reverse[0][1]==reverse[1][1]
    observations = 0
    for transitions in itertools.product(tuple(itertools.permutations(range(2))),repeat=2):
        for table in itertools.product(range(2),repeat=4):
            reverse_unique = all(len({table[code*2+p.index(a)] for code,p in enumerate(transitions)})==2
                                 for a in range(2))
            outcomes = []
            for a,word in itertools.product(range(2),itertools.product(range(2),repeat=3)):
                emitted = []
                for code in word:
                    emitted.append(table[code*2+a])
                    a = transitions[code][a]
                outcomes.append((word,emitted,a))
            for (p,left,a),(q,right,b) in itertools.combinations(outcomes,2):
                if p[0]==q[0] and left[0]!=right[0] and left[1:]==right[1:]:
                    if p==q or reverse_unique:
                        assert a!=b
                        observations += 1
    return observations


def main():
    artifacts = (HERE/"result.json",HERE/"long.json")
    small,long = map(read,artifacts)
    assert all(sha(ROOT/path)==digest for path,digest in small["hashes"].items())
    refs = (CORPUS,HERE/"result.json",HERE/"DIRECT_PLAN.md",HERE/"long.py")
    assert long["hashes"]=={p.name:sha(p) for p in refs}
    rows = read(CORPUS)["full"]
    checked = []
    for brief,deeper in zip(small["cases"],long["cases"],strict=True):
        name,trim,windows = (brief[k] for k in ("policy","trim","windows"))
        assert name==deeper["policy"] and trim==deeper["trim"]
        count = audit_records(rows,windows,trim,brief["cases"]+deeper["lengths"])
        observed = {(tuple(c["left"])+tuple(c["right"])):tuple(c["divergence"])
                    for c in deeper["literal"]}
        assert observed==direct_exact(rows,windows,trim)
        for c in deeper["literal"]:
            p,s,e = c["left"]
            q,t,f = c["right"]
            assert rows[p][s:e]==rows[q][t:f]==c["suffix"] and len(c["suffix"])==c["length"]
            assert c["tied_ranges"] == [[p,s-1,e],[q,t-1,f]]
        strongest = [r for r in brief["cases"]+deeper["lengths"] if r["bound"]>1][-1]
        checked.append(dict(policy=name,trim=trim,checked=count,longest=strongest["length"],
                            hidden_states=strongest["bound"],literal=max([0,*[c["length"] for c in deeper["literal"]]])))
    assert all(c["longest"]==14 and c["hidden_states"]==3 and c["literal"]==13
               for c in checked if c["policy"]=="main_stutter")
    report = dict(status="PASS",policies=checked,tiny_certificates=audit_controls(small,long),
                  hashes={p.name:sha(p) for p in (*artifacts,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(checked)


if __name__=="__main__":
    main()
