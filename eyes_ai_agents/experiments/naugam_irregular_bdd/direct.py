"""Use the original fixed shape, sharing the unknown raw1 head across all panels."""
from model import *
def fixed_inputs():
    actual,rows,(key,words,H)=source()
    fixed=frozenset(list(range(38))+[40,80])
    offs=next(d for d in range(83) if {(p+d)%83 for p in H}==fixed)
    return actual,rows,(key[-offs:]+key[:-offs] if offs else key, [[(p+offs)%83 for p in w] for w in words],fixed)
def build_fixed(tag,rows,H,truth):
    key,words=truth[:2] if truth else ([0]*83,None)
    heads=sorted(H);path=HERE/(tag+'.cnf')
    with path.open('w+',encoding='ascii',newline='\n') as stream:
        stream.write(' '*79+'\n');f=Formula(stream,truth is not None)
        root=[f.bits(c) for c in key]
        for bits in root:
            for c in range(83,128):f.add(*[-v for v in equal(c,bits)])
        for i,j in itertools.combinations(range(83),2):
            diff=[]
            for k,(u,v) in enumerate(zip(root[i],root[j])):
                x=f.var(((key[i]^key[j])>>k)&1);f.add(-x,u,v);f.add(-x,-u,-v);diff.append(x)
            f.add(*diff)
        def eq_indicator(r,c):
            yes=f.var(key[r]==c);bits=equal(c,root[r])
            for v in bits:f.add(-yes,v)
            f.add(yes,*[-v for v in bits]);return yes
        second={q:eq_indicator((q-8)%83,66) for q in heads};f.unique(list(second.values()))
        loc5=[eq_indicator(r,5) for r in range(83)]
        def third(r,q):
            v=(r+8)%83;j=(q+33)%83
            return ((q if v==j else j if v==q else v)+8)%83
        for r,u in enumerate(loc5):
            for q,z in second.items():
                if third(r,q) not in H:f.add(-u,-z)
        # These disjunctions are necessary for the Eyes by N1016. The planted key
        # independently uses all three runs, so is a witness in the same restricted fit.
        usages=[[],[],[]]
        for n,row in enumerate(rows):
            state=root;deck=key.copy()
            for t,c in enumerate(row):
                htrue=words[n][t] if truth else -1
                sel=second if t==1 else {p:f.var(p==htrue) for p in heads}
                if t!=1:f.unique(list(sel.values()))
                if t==0:opening=sel
                if t==2:
                    for r,u in enumerate(loc5):
                        h=(r-33)%83;e=opening.get(h)
                        for q,z in second.items():
                            v=sel.get(third(r,q))
                            if not v:continue # already forbidden by the majority condition
                            f.add(-u,-z,*([e] if e else []),v)
                            if e:
                                w=sel.get(third(h,q))
                                f.add(-u,-z,-e,*([w] if w else []))
                for p,s in sel.items():
                    usages[1 if p==40 else 2 if p==80 else 0].append(s)
                    for v in equal(c,state[p]):f.add(-s,v)
                    f.add(s,*[-v for v in equal(c,state[p])])
                for p in range(83):
                    if p not in sel:f.add(*[-v for v in equal(c,state[p])])
                if t+1==len(row):break
                if truth:
                    j=(htrue+33)%83;deck[htrue],deck[j]=deck[j],deck[htrue]
                child=[None]*83
                for p,old in enumerate(state):
                    a=sel.get(p);b=sel.get((p-33)%83)
                    if not(a or b):child[(p+8)%83]=old;continue
                    new=child[(p+8)%83]=f.bits(deck[p]);g=[v for v in [a,b] if v]
                    for k,(x,y) in enumerate(zip(old,new)):
                        f.add(*g,-x,y);f.add(*g,x,-y)
                        if a:
                            z=state[(p+33)%83][k];f.add(-a,-z,y);f.add(-a,z,-y)
                        if b:f.add(-b,y if c>>k&1 else -y)
                    if b:f.add(b,*[-v for v in equal(c,new)])
                state=child
                if truth:deck=deck[-8:]+deck[:-8]
        for group in usages:f.add(*dict.fromkeys(group))
        stream.seek(0);stream.write(f'p cnf {f.n} {f.m}'.ljust(79))
    return dict(variables=f.n,clauses=f.m,cnf_sha256=sha(path))
if __name__=='__main__':
    a,b,truth=fixed_inputs()
    rec={k:build_fixed(k,rows,truth[2],v) for k,rows,v in [('direct_control',b,truth),('direct_actual',a,None)]}
    (HERE/'direct_inputs.json').write_text(json.dumps(rec,indent=2))
    import concurrent.futures
    sys.path.insert(0,str(HERE))
    from solve import run
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(run,rec))
