"""Exact first feasible readout period when the lower-slot charts are arbitrary."""
import hashlib
import json
import random
from pathlib import Path
from collections import defaultdict
import networkx as nx

ROOT = Path(__file__).resolve().parents[2]


def traces(rows):
    out = {}
    for p,row in rows.items():
        pos = {c:c for c in range(83) if c != row[1]}
        trace = []
        for a,b in zip(row[1:],row[2:]):
            token = pos.pop(b)
            pos[a] = token
            trace.append(token)
        out[p] = trace
    return out


def fit(trace, period, k, ties):
    phases = [set() for _ in range(period)]
    for row in trace.values():
        for t,q in enumerate(row):
            phases[t%period].add((t%period,q))
    widest = max(map(len,phases))
    if widest>k:
        return 'capacity',None
    groups = nx.utils.UnionFind()
    for p,i,r,j in ties:
        groups.union(((i-2)%period,trace[p][i-2]),((j-2)%period,trace[r][j-2]))
    graph = nx.Graph()
    for phase in phases:
        vs = [groups[x] for x in sorted(phase)]
        if len(set(vs)) != len(vs):
            return 'collision',None
        graph.add_nodes_from(vs)
        graph.add_edges_from((v,w) for i,v in enumerate(vs) for w in vs[i+1:])
    color = nx.coloring.greedy_color(graph,strategy='saturation_largest_first')
    if max(color.values())>=k:
        return 'unknown',None
    return 'fit',[{q:color[groups[t,q]] for _,q in phase} for t,phase in enumerate(phases)]


def check_replay(rows,charts,ties):
    # Complete each chart to a physical deck permutation. Between reads,
    # transport every lower card from its old chart slot to the new one.
    tokens = sorted(set(range(83))-{66})
    permutations = []
    for chart in charts:
        extra = iter(sorted(set(range(82))-set(chart.values())))
        permutations.append([chart[q] if q in chart else next(extra) for q in tokens])
    heads = {}
    for p,row in rows.items():
        deck = [None]*82
        for q,h in zip(tokens,permutations[0]):
            deck[h] = q
        top = 66
        for t,c in enumerate(row[2:]):
            h = deck.index(c)
            heads[p,t+2] = h
            assert h in charts[t%len(charts)].values()
            top,deck[h] = deck[h],top
            assert top == c
            old = permutations[t%len(charts)]
            new = permutations[(t+1)%len(charts)]
            transported = [None]*82
            for a,b in zip(old,new):
                transported[b] = deck[a]
            deck = transported
    assert all(heads[p,i]==heads[r,j] for p,i,r,j in ties)


def census(rows,windows):
    trace = traces(rows)
    report = {}
    for policy,skip in [('none',None),('trimmed',1),('full',0)]:
        ties = set() if skip is None else {(p,i+t,r,j+t) for p,i,r,j,n in windows
                                         for t in range(skip,n)}
        result = {}
        for k in (26,37,60):
            counts = defaultdict(int)
            for period in range(1,max(map(len,trace.values()))+1):
                status,charts = fit(trace,period,k,sorted(ties))
                counts[status]+=1
                if charts is not None:
                    check_replay(rows,charts,ties)
                    break
            result[k] = dict(first_fit=period if charts else None,counts=dict(counts),
                             chart_sha256=hashlib.sha256(json.dumps(charts,sort_keys=True).encode()).hexdigest() if charts else None)
        report[policy]=result
    return report


def calibration():
    rng=random.Random(1368)
    for period in (1,3,7):
        charts=[rng.sample(range(82),82) for _ in range(period)]
        rows={}
        by_head=defaultdict(list)
        for p in range(4):
            canonical=[x for x in range(83) if x!=66]
            top=66
            row=[0,top]
            for t in range(70):
                h=rng.randrange(12)
                slot=charts[t%period].index(h)
                top,canonical[slot]=canonical[slot],top
                row.append(top)
                by_head[h].append((p,t+2))
            rows[p]=row
        ties=[(*vs[0],*v) for vs in by_head.values() for v in vs[1:]]
        status,recovered=fit(traces(rows),period,12,ties)
        assert status=='fit'
        check_replay(rows,recovered,ties)
        assert fit(traces(rows),period,1,ties)[0]=='capacity'


if __name__=='__main__':
    calibration()
    path=ROOT/'data/corpus.json'
    rel=ROOT/'data/relations.json'
    rows=json.loads(path.read_text())['full']
    windows=json.loads(rel.read_text())['windows']
    rng=random.Random(1366)
    labels=sorted(set(range(83))-{66})
    controls={}
    for p,row in rows.items():
        mapping=dict(zip(labels,rng.sample(labels,len(labels))))
        mapping[66]=66
        controls[p]=[mapping[x] for x in row]
    output=dict(actual=census(rows,windows),control=census(controls,windows),
                coords='raw2:end with raw1 top66; first read has phase0',
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [path,rel,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
    for key in ('actual','control'):
        for policy,detail in output[key].items():
            print(key,policy,[(k,v['first_fit'],v['counts']) for k,v in detail.items()])
