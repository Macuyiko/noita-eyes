"""Construct smaller paperclip alphabets by forbidding candidate head sets."""
import hashlib,json,random
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_hidden_predecessor import CORPUS,ties,replay
from paperclip_three_distances import WINDOWS,get
HERE=Path(__file__).parent

def setup(data,s):
    seen=[set() for _ in range(83)]
    obs=set()
    for seq in data.values():
        for i,(p,c) in enumerate(zip(seq,seq[1:])):
            o=i*s%83
            seen[c].add(o);obs.add((p,c,o))
    es=[(a,b,(WINDOWS[k][3]-WINDOWS[k][1])*s%83) for k,edges in get(data,'repeat').items() for a,b in edges]
    return seen,sorted(obs),es

def domains(ctx,holes):
    seen,_,edges=ctx
    allbits=(1<<83)-1
    allowed=set(range(82))-set(holes)
    bad=[i for i in range(83) if i not in allowed and i-1 not in allowed]
    d=[allbits]*83
    for c,os in enumerate(seen):
        for o in os:
            for i in bad:d[c]&=~(1<<((i+o)%83))
        if not d[c]:return
    def slide(v,i):return ((v<<i)&allbits)|(v>>(83-i))
    changed=True
    while changed:
        changed=False
        for a,b,off in edges:
            for v,w,k in [(a,b,off),(b,a,-off%83)]:
                t=slide(d[v],k)
                new=d[w]&(t|slide(t,1)|slide(t,82))
                if not new:return
                if d[w]!=new:d[w]=new;changed=True
    return d

def fit(data,s,ctx,d,holes,cap,hint):
    m=cp_model.CpModel()
    def vals(mask):return [i for i in range(83) if mask>>i&1]
    rv=[m.new_int_var_from_domain(cp_model.Domain.from_values(vals(v)),'r') for v in d]
    m.add_all_different(rv)
    for c,v in enumerate(rv):
        if d[c]>>hint[c]&1:m.add_hint(v,hint[c])
    allowed=set(range(82))-set(holes)
    masks=0
    eq={}
    for p,c,o in ctx[1]:
        for h in holes:
            # At raw slot h, must skip the prior card. At slot h+1, must not.
            for x,before in [(h,True),(h+1,False)]:
                r=(o+x)%83
                if not d[c]>>r&1:continue
                if before and x-1 not in allowed or not before and x not in allowed:continue
                good=[z for z in vals(d[p]) if (((z-o)%83<x)==before)]
                if len(good)==d[p].bit_count():continue
                if not good:
                    m.add(rv[c]!=r)
                    continue
                if (c,r) not in eq:
                    e=m.new_bool_var('eq');eq[c,r]=e
                    m.add(rv[c]==r).only_enforce_if(e)
                    m.add(rv[c]!=r).only_enforce_if(~e)
                m.add_linear_expression_in_domain(rv[p],cp_model.Domain.from_values(good)).only_enforce_if(eq[c,r])
                masks+=1
    def slot(c,o):
        x=m.new_int_var(0,82,'x')
        m.add(x==rv[c]-o+83*m.new_bool_var('wrap'))
        return x
    heads={}
    for pairs in ties(data).values():
        for l,r in pairs:
            for k,t in (l,r):
                if (k,t) in heads:continue
                o=(t-1)*s%83
                x=slot(data[k][t],o);p=slot(data[k][t-1],o)
                skip=m.new_bool_var('skip')
                m.add(p<x).only_enforce_if(skip);m.add(p>=x).only_enforce_if(~skip)
                heads[k,t]=x-skip
            m.add(heads[l]==heads[r])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8;solver.parameters.max_time_in_seconds=cap
    st=solver.solve(m)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        w=dict(rate=s,ranks=[solver.value(v) for v in rv])
        hs=replay(data,w)
        w['heads']=sorted({h for seq in hs.values() for h in seq})
        assert allowed.issuperset(w['heads'])
        return w
    return solver.status_name(st)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    src=HERE/'paperclip_alphabet_search.json'
    start=json.loads(src.read_bytes())['results']
    ctx={int(k):setup(data,int(k)) for k in start}
    best=min(start.values(),key=lambda w:w['input_count'])
    trial=[]
    # Restricting heads here is a constructive search, not a necessity claim.
    for k in range(53,76):
        for s in (13,22,35):
            holes=list(range(k,82))
            d=domains(ctx[s],holes)
            if d is None:continue
            w=fit(data,s,ctx[s],d,holes,3,start[str(s)]['ranks'])
            trial.append([k,s,w if isinstance(w,str) else w['input_count']])
            if isinstance(w,dict) and w['input_count']<best['input_count']:best=w
        if best['input_count']<=k:break
    print('best',best['input_count'],'trials',trial,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(best=best,trials=trial,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (CORPUS,src,Path(__file__),HERE/'paperclip_hidden_predecessor.py')}),indent=1))
if __name__=='__main__':main()
