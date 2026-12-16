"""Conditional flank lookup from 27-symbol aligned anchors, no inferred plaintext."""
from collections import Counter
import hashlib,json
from pathlib import Path
from four_copy_retrieval import COPIES,WIDTH,CORPUS

def score(patterns):
    calls=[]
    for i,pat in enumerate(patterns):
        counts=Counter(p for j,p in enumerate(patterns) if i!=j)
        vote,n=counts.most_common(1)[0]
        if n>=2:calls.append((i,vote,n,pat==vote))
    return calls

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    span=12
    cores=[data[k][s:s+WIDTH] for k,s in COPIES]
    def signature(core,v):return core.index(v) if v in core else -1
    positions={(k,s+i) for k,s in COPIES for i in range(WIDTH)}
    rec={}
    controls={}

    for side,offsets in [('left',list(range(-span,0))),('right',list(range(WIDTH,WIDTH+span)))]:
        pats=[[signature(core,data[k][s+t]) for t in offsets] for (k,s),core in zip(COPIES,cores)]
        clean=[i for i,t in enumerate(offsets) if all((k,s+t) not in positions for k,s in COPIES)]
        group=[]
        for i,t in enumerate(offsets):
            sig=[p[i] for p in pats]
            group.append(dict(offset=t,clean=i in clean,sig=sig,calls=[
                dict(copy=j,anchor=a,votes=n,hit=ok,predicted=cores[j][a] if a>=0 else None,observed=data[COPIES[j][0]][COPIES[j][1]+t])
                for j,a,n,ok in score(sig)]))
        rec[side]=group
        # Rotate only the eligible contiguous flank on each track, retaining
        # its exact inventory of returns to each core label and circular order.
        eligible=[[p[i] for i in clean] for p in pats]
        from itertools import product
        m=len(clean)
        def totals(shifts):
            hit=call=0
            for i in range(m):
                pred=score([p[(i+s)%m] for p,s in zip(eligible,shifts)])
                for _,a,_,ok in pred:
                    if a>=0:
                        hit+=ok
                        call+=1
            return hit,call
        actual=totals([0]*4)
        counts=Counter(totals((0,)+s) for s in product(range(m),repeat=3))
        controls[side]=dict(clean_offsets=[offsets[i] for i in clean],observed=actual,
            counts={str(k):v for k,v in sorted(counts.items())})
        print(side,'clean offsets',controls[side]['clean_offsets'],'exact hits/calls',actual,'rotations',counts)
        for g in group:
            preds=[(x['copy'],x['anchor'],x['hit']) for x in g['calls'] if x['anchor']>=0]
            if preds:print(g['offset'],g['clean'],g['sig'],preds)
    # Offsets 2..26 calibrate common slot ids. The two early copies have extra
    # repeats touching offsets 0 and 1, absent in the two late copies. Each copy may
    # extend its map to the unseen labels independently, but always injectively.
    interiors=[c[2:] for c in cores]
    core_ids=[interiors[0].index(v)+2 for v in interiors[0]]
    assert all([c.index(v)+2 for v in c]==core_ids for c in interiors)
    lower=0
    template=[]
    for g in rec['right'][:3]:
        sig,n=max(Counter(g['sig']).items(),key=lambda item:(item[1],item[0]>=0))
        assert g['sig']==[next((i for i in range(2,WIDTH) if core[i]==data[k][s+g['offset']]),-1) for (k,s),core in zip(COPIES,cores)]
        lower+=4-n
        template.append(sig if sig>=0 else 27+len(template))
    charts=[]
    distance=0
    for (k,s),core in zip(COPIES,cores):
        chart={v:core_ids[i] for i,v in enumerate(core[2:])}
        flank=data[k][s+WIDTH:s+WIDTH+3]
        for c,h in zip(flank,template):
            if c not in chart and h not in chart.values():chart[c]=h
        for c in range(83):
            if c not in chart:chart[c]=next(i for i in range(83) if i not in chart.values())
        distance+=sum(chart[c]!=h for c,h in zip(flank,template))
        charts.append(chart)
    assert distance==lower
    bound=dict(calibrated_offsets=[2,27],template=template,minimum_disagreements=lower,charts=charts)
    # Verify a unanimous predicted return and each possible single dissent.
    for i in range(4):
        test=[4]*4
        test[i]=9
        assert (i,4,3,False) in score(test)
        assert all(ok for j,a,n,ok in score([4]*4))
    files=[CORPUS,Path(__file__),Path(__file__).with_name('four_copy_retrieval.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=rec,controls=controls,three_cell_fixed_chart_bound=bound,
      scope='Raw header-inclusive, frozen previous four 27-cell cores. Retrospective. All-clean flanks exclude raw-cell reuse of any core; calls within an offset are dependent.',
      hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()




