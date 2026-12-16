"""Can the four partial charts predict an antipodal slot relationship?"""
from itertools import combinations
import hashlib
import json
from pathlib import Path
from random import Random

import networkx as nx
from one_break import CORPUS, HERE, WINDOWS, make_plant, deck, BASE, tokens, signed


def charts(rows, skip, top):
    initial = [top]+[c for c in range(83) if c!=top]
    tracks = [tokens(row,initial) for row in rows]
    return [list(zip(tracks[a][l-skip:u-skip],tracks[b][l+d-skip:u+d-skip]))
            for a,b,l,u,d in WINDOWS]


def chart_edges(chart):
    assert len(dict(chart))==len(set(chart))==len({b for _,b in chart})
    return [{tuple(sorted(pair)) for pair in combinations(sorted(set(side)),2)}
            for side in zip(*chart)]


def graph_for(edge_sets):
    blocked = set().union(*(side for pair in edge_sets for side in pair))
    g=nx.Graph()
    g.add_nodes_from(range(82))
    g.add_edges_from(e for e in combinations(range(82),2) if e not in blocked)
    return g


def realize(rows, skip, top, pairs):
    assert len(pairs)==41
    original=[c for c in range(83) if c!=top]
    order=[-1]*82
    for i,(a,b) in enumerate(sorted(tuple(sorted(p)) for p in pairs)):
        order[i],order[81-i]=original[a],original[b]
    initial=[top]+order
    assert sorted(initial)==list(range(83))
    q=[tokens(row,initial) for row in rows]
    for a,b,l,u,d in WINDOWS:
        p=list(zip(q[a][l-skip:u-skip],q[b][l+d-skip:u+d-skip]))
        assert signed(p) is not None
        for col in zip(*p):
            s=set(col)
            assert not any(81-c in s for c in s)
    return initial


def analyze(rows,skip):
    legal=sorted(set(range(83))-{row[0] for row in rows})
    total=0
    item={}
    sizes=[]
    for top in legal:
        maps=charts(rows,skip,top)
        edges=list(map(chart_edges,maps))
        g=graph_for(edges)
        matching=nx.max_weight_matching(g,maxcardinality=True)
        sizes.append(len(matching))
        if len(matching)==41:
            initial=realize(rows,skip,top,matching)
            total+=1
        if top!=legal[0]:
            continue
        item['top']=top
        if len(matching)==41:
            item['initial']=initial
        folds=[]
        for j,held in enumerate(edges):
            train=graph_for(edges[:j]+edges[j+1:])
            # Optimize both visible pair counts together, on the training-feasible decks.
            for a,b in train.edges:
                e=tuple(sorted((a,b)))
                train[a][b]['weight']=sum(e in s for s in held)
            maxima=nx.max_weight_matching(train,maxcardinality=True)
            if len(maxima)!=41:
                folds.append(None)
                continue
            hi=sum(train[a][b]['weight'] for a,b in maxima)
            for a,b in train.edges:
                train[a][b]['weight']*=-1
            minima=nx.max_weight_matching(train,maxcardinality=True)
            lo=-sum(train[a][b]['weight'] for a,b in minima)
            folds.append([lo,hi])
        item['heldout_visible_pair_ranges']=folds
    return dict(legal=len(legal),zero_contact=total,size_range=[min(sizes),max(sizes)],sample=item)


def main():
    d=json.loads(CORPUS.read_bytes())
    raw=[d['full'][n] for n in d['names']]
    results=[]
    for skip in (0,1):
        plant=make_plant(raw,skip,False)
        tracks=[tokens(row,deck(BASE+179)) for row in plant]
        for a,b,l,u,delta in WINDOWS:
            assert signed(list(zip(tracks[a][l-skip:u-skip],tracks[b][l+delta-skip:u+delta-skip]))) is not None
        for name in ('eyes','panel_rename'):
            r=Random(1363001)
            rows=[]
            for row in raw:
                rename=r.sample(range(83),83) if name=='panel_rename' else list(range(83))
                rows.append([rename[c] for c in row[skip:]])
            ans=analyze(rows,skip)
            print(name,skip,ans['legal'],ans['zero_contact'],ans['size_range'],
                  ans['sample']['heldout_visible_pair_ranges'],flush=True)
            results.append(dict(name=name,skip=skip,**ans))
    paths=[CORPUS,HERE/'one_break.py',Path(__file__)]
    (HERE/'hidden_pairs.json').write_text(json.dumps(dict(results=results,windows=WINDOWS,
        coordinates='zero-based raw half-open, offset on second panel, all nine panels previously exposed',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in paths}),indent=2)+'\n')


if __name__=='__main__':
    main()
