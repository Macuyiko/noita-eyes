from collections import Counter
from experiment import *
from run import suffix,domains
def analyze():
    res={}
    for name,rows,truth in source():
        old=json.loads((OLD/(name+'.json')).read_text())
        q0={tuple(s['shape']):s['surviving_second'] for s in old['results']}
        oldsig=None;hist=Counter();example=None;smallest=84;nontrivial=0
        newedges=0;oldedges=0;affected=Counter();bins=Counter()
        opening=[r[0] for r in rows];anchor=rows[0][1]
        for sig,H,q,ds in read_cases(name):
            if q not in q0[sig]:continue
            if oldsig!=sig:
                tails=list(zip(*(suffix(row,H) for row in rows)))
                oldsig=sig
            before=domains(tails,H,q,opening,anchor)
            assert all((x&~y)==0 for x,y in zip(ds,before))
            changed=False
            for c,(x,y) in enumerate(zip(ds,before)):
                delta=(y^x).bit_count();affected[c]+=delta
                oldedges+=y.bit_count();newedges+=x.bit_count()
                if delta:
                    changed=True
                    if x and c!=anchor and x.bit_count()<smallest:
                        smallest=x.bit_count();example=dict(shape=sig,q=q,card=c,before=y.bit_count(),after=x.bit_count(),slots=[p for p in range(83) if x>>p&1])
            if changed:nontrivial+=1
        res[name]=dict(previous_root_edges=oldedges,new_root_edges=newedges,affected_cases=nontrivial,largest_reductions=affected.most_common(10),tightest_changed=example)
        print(name,res[name])
    (HERE/'impact.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':analyze()
