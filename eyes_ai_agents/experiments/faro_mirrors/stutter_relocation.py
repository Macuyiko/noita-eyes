"""Reassign physical deck labels by matching while preserving opening class words."""
from pathlib import Path
import hashlib
import itertools
import json
from joint_key import ROOT, decode, step


def matching(dom):
    owner = {}
    def place(c, seen):
        for x in sorted(dom[c]):
            if x in seen:
                continue
            seen.add(x)
            if x not in owner or place(owner[x],seen):
                owner[x] = c
                return True
        return False
    if all(place(c,set()) for c in sorted(dom,key=lambda c:len(dom[c]))):
        return [owner[x] for x in range(83)]


def run():
    source = Path(__file__).with_name('joint_key.json')
    corpus = ROOT/'data/corpus.json'
    panels = json.loads(corpus.read_text())['full']
    k = json.loads(source.read_text())['witness']
    deck = k['initial']
    opts = k['d'],k['pivot'],set(k['special'])
    slots = set(range(83))
    dom = {c:slots.copy() for c in slots}
    def trace(row, bits):
        chart = list(range(83))
        restrictions = {}
        charts = []
        for c,b in zip(row,bits):
            charts.append(chart)
            allowed = {x for h,x in enumerate(chart) if (h in opts[2])==b}
            restrictions[c] = restrictions.get(c,slots) & allowed
            chart = step(chart,*opts[:2],b)
        return restrictions,charts,chart
    trains = [panels[n][1:end] for n,end in [('E1',50),('W1',50),('E2',29)]]
    heads = [decode(row,deck,*opts) for row in trains]
    charts = []
    for row,hs in zip(trains,heads):
        cond,hist,_ = trace(row,[h in opts[2] for h in hs])
        for c,g in cond.items():
            dom[c] &= g
        charts.append(hist)
    for i,j in itertools.combinations(range(3),2):
        for t in (range(49) if (i,j)==(0,1) else range(24,28)):
            if heads[i][t] != heads[j][t]:
                continue
            a,b = trains[i][t],trains[j][t]
            if a==b:
                dom[a] &= {x for x,y in zip(charts[i][t],charts[j][t]) if x==y}
            else:
                for c in (a,b):
                    dom[c] &= {deck.index(c)}
    assert all(x in dom[c] for x,c in enumerate(deck))
    def opening_ok(candidate):
        hs = [decode(row,candidate,*opts) for row in trains]
        return (sum(a!=b for a,b in zip(*hs[:2]))==4 and
                sum(hs[i][t]!=hs[j][t] for i,j in itertools.combinations(range(3),2)
                    for t in range(24,28))==8)
    assert opening_ok(matching(dom))
    reserve = [panels[n][1:43] for n in ('E4','E5')]
    baseline = [decode(row,deck,*opts) for row in reserve]
    results = {}
    for raw,(a,b) in enumerate(zip(*reserve),1):
        if a==b:
            continue
        t = raw-1
        options = []
        for row,hs in zip(reserve,baseline):
            variants = []
            for flip in [None,*range(20,t)]:
                bits = [(h in opts[2]) != (u==flip) for u,h in enumerate(hs[:t])]
                cond,_,chart = trace(row,bits)
                variants.append((cond,chart,flip))
            options.append(variants)
        witness = None
        for (left,lchart,lf),(right,rchart,rf) in itertools.product(*options):
            allowed = {c:dom[c]&left.get(c,slots)&right.get(c,slots) for c in slots}
            if not all(allowed.values()):
                continue
            a,b = (row[t] for row in reserve)
            for h,(x,y) in enumerate(zip(lchart,rchart)):
                if x==y or x not in allowed[a] or y not in allowed[b]:
                    continue
                candidate = matching({**allowed,a:{x},b:{y}})
                if candidate:
                    assert opening_ok(candidate)
                    replay = [decode(row,candidate,*opts) for row in reserve]
                    assert replay[0][t]==replay[1][t]==h
                    witness = dict(deck=candidate,shared_head=h,
                                   reserve_edits=[u for u,(p,q) in enumerate(zip(*replay),1) if p!=q])
                    break
            if witness:
                break
        results[raw] = witness
    return dict(results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (source,corpus,Path(__file__),source.with_suffix('.py'))},
                coord='raw zero-based header-inclusive; E4/E5 retrospective; shared reset at raw1')


if __name__=='__main__':
    report = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
    print({t:v and v['shared_head'] for t,v in report['results'].items()})
