"""Common-cut decks for individual optional equalities and pairs, and short certificate."""
import hashlib
import itertools
import json
from pathlib import Path
from stutter_cross_cut import components
here=Path(__file__).parent
src=here.parent/"data/corpus.json";ds=json.loads(src.read_bytes())["full"]
win=[("W1",30,"E2",35,22),("W1",34,"W1",64,26),("E2",39,"E2",74,24)]
edges={};core=[];free=[]
for k,(p,t,q,s,n) in enumerate(win):
    row=ds[p][t:t+n]
    for i,c in enumerate(row):
        edges[k,i]=(c,ds[q][s+i],s-t)
        (core if row.count(c)>1 else free).append((k,i))
def key(extra):
    parts=components([edges[i] for i in core+list(extra)])
    if not parts:return
    parts=sorted((r for r in parts if len(r)>1),key=len,reverse=True)
    def place(i,used,chart):
        if i==len(parts):return chart
        rel=parts[i]
        for x in range(1 if i==0 else 83):
            cells={c:(v+x)%83 for c,v in rel.items()}
            proposed=set(cells.values())
            if proposed&used:continue
            r=place(i+1,used|proposed,chart|cells)
            if r is not None:return r
    chart=place(0,set(),{})
    if chart is None:return
    empty=iter(sorted(set(range(83))-set(chart.values())))
    chart.update((c,next(empty)) for c in range(83) if c not in chart)
    root=sorted(chart,key=chart.get);words={}
    for p in ("W1","E2"):
        deck=root.copy();word=[]
        for c in ds[p][1:]:
            h=deck.index(c);word.append(h);deck=deck[1:]+deck[:1]
        words[p]=word
    actual=[]
    for k,(p,t,q,s,n) in enumerate(win):
        actual.extend((k,j) for j in range(n) if words[p][t+j-1]==words[q][s+j-1])
    assert set(core+list(extra))<=set(actual)
    return dict(root=root,actual_extra=sorted(set(actual)&set(free)),hash=hashlib.sha256(bytes(root)).hexdigest())

if __name__=="__main__":
    single={str(k):key([k]) for k in free}
    successes=[];unfit=[]
    for pair in itertools.combinations(free,2):
        v=key(pair)
        (successes if v else unfit).append(pair)
    print("single",sum(v is not None for v in single.values()),"pairs",len(successes),len(unfit))
    assert single[str((0,16))] and single[str((1,15))]
    F=dict(zip(ds['W1'][44:47],ds['E2'][49:52]));G=dict(zip(ds['W1'][48:50],ds['W1'][78:80]))
    assert F[G[19]]==63 and G[F[19]]==9
    files=(Path(__file__),here/"stutter_cross_cut.py",src)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(singles=single,plain_clock_pass=successes,plain_clock_fail=unfit,F=F,G=G,scope="Common body deck, ordinary left1 at every input; no structural no-doubles imposed. Two full panels replayed, no input alphabet cap. Both proposed extra PT ties are retrospective.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
