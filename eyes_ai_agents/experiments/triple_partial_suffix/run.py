import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
TRIPLES=list(itertools.combinations(range(9),3))
BAD={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),
         ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]

def paths(rows):
    out={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;a=[]
        for c in row:
            target=loc[c];a.append((blank,target));loc[c],blank=blank,target
        out[n]=a
    return out

def main():
    before=time.perf_counter()
    inputs=json.loads((ROOT/'experiments/saved_triple_physical/inputs.json').read_bytes())
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert inputs['actual']['full']==corpus and sum(map(len,corpus.values()))==1036
    results={}
    for name,data in inputs.items():
        rows,chart=data['full'],data['chart'];traces=paths(rows);active={0}
        for w in [0,2,3]:
            a,s,e,b,t=WINDOWS[w]
            for k in range(e-s):active.update(traces[a][s+k]+traces[b][t+k])
        free=sorted(set(range(84))-active);records=[]
        for n,row in rows.items():
            # Least important initial front/tail ordering bit, then newer
            # selection events get successively higher bits. Equal signatures
            # are precisely the unordered blocks in the relaxed head.
            signatures=[int(c<3) for c in range(9)];bit=2;suffix_start=0
            for i,(_,token) in enumerate(traces[n]):
                if token in free:
                    signatures=[0]*9;bit=1;suffix_start=i+1
                    records.append(dict(panel=n,position=i,token=token,unknown=True));continue
                target={c for c in range(9) if chart[token]>>c&1}
                blocks=[[c for c in range(9) if signatures[c]==s]
                        for s in sorted(set(signatures),reverse=True)]
                sizes=[len(b) for b in blocks];counts=[len(set(b)&target) for b in blocks]
                possible=[]
                for p in TRIPLES:
                    start=0;got=[]
                    for size in sizes:
                        got.append(sum(start<=v<start+size for v in p));start+=size
                    if got==counts:possible.append(p)
                good=[p for p in possible if p not in BAD]
                records.append(dict(panel=n,position=i,token=token,unknown=False,
                    suffix_start=suffix_start,blocks=blocks,target=sorted(target),
                    possible=[list(p) for p in possible],allowed=len(good)))
                for c in target:signatures[c]+=bit
                bit*=2
        failed=[x for x in records if not x['unknown'] and x['allowed']==0]
        results[name]=dict(free_tokens=free,records=records,contradictions=failed)
        if name!='actual':assert not failed,'known source falsely rejected'
        print(name,'contradictions',len(failed),'first',failed[:1],flush=True)
    assert time.perf_counter()-before<60
    files=['data/corpus.json','experiments/saved_triple_physical/inputs.json',
           'experiments/triple_partial_suffix/PLAN.md','experiments/triple_partial_suffix/run.py']
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
        elapsed=time.perf_counter()-before,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
