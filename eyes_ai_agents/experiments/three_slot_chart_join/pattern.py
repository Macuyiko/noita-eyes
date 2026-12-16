from joins import HERE,PREV,json,itertools,unpack,body
from cnf import job
import multiprocessing

def main():
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']['E2']
    tasks=[];cases=[]
    for name in ['warm_22','rev_22','pool_26_118']:
        seed=json.loads((PREV/(name+'.json')).read_bytes())
        base,_,word,labels=next(g for g in unpack(x,seed) if 54 in g[3])
        a,b=seed['raw']
        fresh=sorted(set(x[3:a])-set(x[a:b]))
        for extra in [(),*((q,) for q in fresh)]:
            positions=[i for i in range(3,b) if x[i] in labels|set(extra)]
            if any(x[i]==x[j] for i,j in zip(positions,positions[1:])):continue
            for release in [0,1,2]:
                seq=[(100+word[i] if i in word and word[i]>=release else (i-35 if 76<=i<106 else i),x[i]) for i in positions]
                # Newly constrained selectors use a disjoint identifier range.
                seq=[(300+word[i] if i in word and word[i]>=release else (i-35 if 76<=i<106 else i),x[i]) for i in positions]
                for k in sorted(set([max(len(base),(len(extra)+len(labels))//2),max(len(base)+1,(len(extra)+len(labels))//2)])):
                    tasks.append((len(cases),seq,k,25000))
                    cases.append(dict(source=name,positions=positions,extra=extra,released=release))
    print(len(tasks),'attempts',flush=True)
    with multiprocessing.Pool(12) as p:
        for rec in p.imap_unordered(job,tasks):
            row=cases[rec['idx']];row.update(rec)
            if 'word' in rec:
                ct=[x[i] for i in row['positions']];cs=body.physical(rec['chart'],rec['word'],list(range(83)))
                assert len(set(zip(ct,cs)))==len(set(ct))==len(set(cs))
                print('SAT',row['source'],row['extra'],flush=True)
    (HERE/'pattern_results.json').write_text(json.dumps(cases,indent=2))
if __name__=='__main__':main()
