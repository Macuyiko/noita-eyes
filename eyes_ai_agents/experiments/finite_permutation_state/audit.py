"""Replay physical keys and verify raw state and alphabet certificates."""
from hashlib import sha256
from itertools import combinations
import json

from run import HERE, ROOT, ties, plant


def raw(name):
    p=HERE/name
    data=json.loads(p.read_bytes())
    assert all(sha256((ROOT/q).read_bytes()).hexdigest()==h for q,h in data["hashes"].items())
    return data


def check_key(data,start,groups,key):
    reads,moves=key["read"],key["moves"]
    size=len(reads)
    assert all(sorted(r)==list(range(83)) for r in reads)
    assert all(sorted(a)==list(range(size)) for a in zip(*moves))
    inputs={}
    for name,cells in data.items():
        state=0
        inputs[name]=[]
        for c in cells[start:]:
            u=reads[state][c]
            assert reads[state].index(u)==c
            inputs[name].append(u)
            after=moves[state][u]
            assert [r[u] for r in moves].index(after)==state
            state=after
    assert inputs==key["words"]
    assert all(len({inputs[n][i-start] for n,i in group})==1 for group in groups)
    return inputs


def main():
    source=ROOT/"data/corpus.json"
    coordinates=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coordinates.read_bytes())["maximal"]
    graph=raw("result.json")
    alphabet=raw("alphabet_result.json")
    for r in graph["results"].values():
        g=ties(windows,r["gap"],r["trim"])
        clique={tuple(v) for v in r["clique"]}
        assert len(clique)==4
        start=r["start"]
        def state(x):
            n,i=x
            return tuple(rows[n][start:i])
        def pair(x,y):
            return tuple(sorted((state(x),state(y))))
        def next_cell(x):
            return x[0],x[1]+1
        def eye(x):
            return rows[x[0]][x[1]]
        cells=[(n,i) for n,r0 in rows.items() for i in range(start,len(r0))]
        back={}
        for x in cells:
            back.setdefault(eye(x),[]).append(x)
        edges=set()
        implications=set()
        for group in g:
            for x,y in combinations(group,2):
                a,b=pair(x,y),pair(next_cell(x),next_cell(y))
                implications.update(((a,b),(b,a)))
                if eye(x)!=eye(y):
                    edges.add(a)
        for group in back.values():
            for x,y in combinations(group,2):
                implications.add((pair(next_cell(x),next_cell(y)),pair(x,y)))
        while True:
            nxt=edges|{b for a,b in implications if a in edges}
            if len(nxt)==len(edges):
                break
            edges=nxt
        assert len(edges)==r["edges"]
        assert all(pair(x,y) in edges for x,y in combinations(clique,2))
    for policy,table in alphabet["results"].items():
        gap,trim=map(int,policy.split("_"))
        g=ties(windows,gap,trim)
        choices={frozenset(rows[n][i] for n,i in q) for q in g}
        choices|={frozenset([x]) for x in range(83)}
        for h,r in table.items():
            cap=int(h)
            clique=[frozenset(a) for a in r["clique"]]
            assert all(a in choices for a in clique)
            assert all(len(a|b)>cap for a,b in combinations(clique,2))
            saturated=[a for a in choices if len(a)==cap]
            rest=set(range(83))-set().union(*saturated)
            assert r["coverage_bound"]==len(saturated)+(len(rest)+cap-1)//cap
    results={}
    inputs=[source,coordinates,HERE/"result.json",HERE/"alphabet_result.json"]
    for path in sorted(HERE.glob("*.json")):
        prefix,_,suffix=path.stem.partition("_")
        if prefix not in ("factor","key"):
            continue
        inputs.append(path)
        key=raw(path.name)
        if "read" not in key:
            continue
        data=rows
        if suffix=="plant":
            gap,trim,start=11,1,1
            data,_=plant(rows,ties(windows,gap,True),start)
        elif prefix=="factor":
            gap,cap=map(int,suffix.split("_"))
            trim,start=1,1
        else:
            gap,trim,start,cap=map(int,suffix.split("_"))
        g=ties(windows,gap,bool(trim))
        word=check_key(data,start,g,key)
        count=len({x for w in word.values() for x in w})
        assert count==key["input_count"]
        r=dict(states=len(key["read"]),inputs=count)
        if trim and suffix!="plant":
            omitted=[group for group in ties(windows,gap,False)
                     if not any(set(group)<=set(known) for known in g)]
            r["omitted_full_groups"]=len(omitted)
            r["omitted_full_hits"]=sum(len({word[n][i-start] for n,i in q})==1 for q in omitted)
        results[path.name]=r
        print(path.name,r)
    inputs.append(HERE/"audit.py")
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in inputs})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
