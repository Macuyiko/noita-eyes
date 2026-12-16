import multiprocessing,itertools
from joins import HERE,PREV,unpack,body,json
from cnf import job
def main():
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']['E2']
    plant=body.physical([0,0,1],(w:=[1,2,0,2,1,0,2,1])*2,list(range(83)))
    positive=job((0,list(zip(list(range(8))*2,plant)),3,20000))
    neg=job((1,[(0,1),(1,1)],3,20000))
    assert positive['status']=='True' and neg['status']=='False'
    cases=[];tasks=[]
    for name in ['warm_22','rev_22']:
        seed=json.loads((PREV/(name+'.json')).read_bytes())
        labels=next(g[3] for g in unpack(x,seed) if 54 in g[3])
        fresh=sorted(set(x[3:22])-set(x[22:]))
        for n in [0,1,2]:
            for extra in itertools.combinations(fresh,n):
                idx=[i for i in range(3,118) if x[i] in labels|set(extra)]
                seq=[(i-35 if 76<=i<106 else i,x[i]) for i in idx]
                if any(l[1]==r[1] for l,r in zip(seq,seq[1:])):continue
                for k in [max(5,(len(labels)+n)//2),max(5,(len(labels)+n)//2)+1]:
                    tasks.append((len(cases),seq,k,10000))
                    cases.append(dict(source=name,extra=extra,positions=idx))
    print('jobs',len(tasks),flush=True)
    with multiprocessing.Pool(12) as p:
        for rec in p.imap_unordered(job,tasks):
            case=cases[rec['idx']];case.update(rec)
            if 'word' in rec:
                cards=body.physical(rec['chart'],rec['word'],list(range(83)));ct=[x[i] for i in case['idx']] if isinstance(case['idx'],list) else [v for _,v in tasks[rec['idx']][1]]
                assert len(set(cards))==len(set(ct))==len(set(zip(cards,ct)))
                print(rec['idx'],'SAT',flush=True)
    (HERE/'cnf_results.json').write_text(json.dumps(dict(cases=cases,positive=positive,negative=neg),indent=2))
if __name__=='__main__':main()

