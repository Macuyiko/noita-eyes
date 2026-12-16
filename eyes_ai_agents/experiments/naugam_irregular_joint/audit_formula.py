"""Regenerate every actual clause, checking switch semantics against legal slot updates."""
import hashlib,itertools,json
from build import HERE,ROOT,PREV,sha
def audit(core=None):
    inputs=json.loads((HERE/'inputs.json').read_text());data=json.loads((ROOT/'data/corpus.json').read_text())
    ms=inputs['masks']
    # Independent masks from the three longer gaps in the step-41 cycle.
    rebuild=[]
    for (x,y,z),q in json.loads((PREV/'opening.json').read_text())['singleton']:
        assert x+y+z==40
        pos=-q;slots=[]
        for i in range(40):
            slots.append(pos%83);pos+=41*(2+int(i in (0,x,x+y)))
        rebuild.append(sorted(slots))
    assert rebuild==ms
    heads=sorted(set().union(*ms))
    assert len(heads)==53
    serial=0;count=0;digest=hashlib.sha256()
    rec=inputs['actual']
    digest.update(f"p cnf {rec['variables']} {rec['clauses']}".ljust(79).encode()+b'\n')
    def fresh(n):
        nonlocal serial
        serial+=n
        return list(range(serial-n+1,serial+1))
    def emit(*lits):
        nonlocal count
        if core is not None:core(stage,lits)
        digest.update((' '.join(map(str,lits))+' 0\n').encode());count+=1
    def pattern(v,c):return [x if c&(1<<k) else -x for k,x in enumerate(v)]
    def mismatch(v,c):return [-x for x in pattern(v,c)]
    def one(xs):
        emit(*xs);previous=0
        for lit in xs[:-1]:
            nxt=fresh(1)[0];emit(-lit,nxt)
            if previous:emit(-previous,nxt);emit(-lit,-previous)
            previous=nxt
        if previous:emit(-xs[-1],-previous)
    stage=("root",-1)
    root=[fresh(7) for _ in range(83)]
    for vec in root:
        for c in range(83,128):emit(*mismatch(vec,c))
    for a,b in itertools.combinations(root,2):
        diffs=fresh(7)
        for x,i,j in zip(diffs,a,b):
            emit(-x,i,j);emit(-x,-i,-j)
        emit(*diffs)
    for p,c in [(75,66),(25,5)]:
        for x in pattern(root[p],c):emit(x)
    stage=("shape",-1)
    sels=fresh(62);one(sels);gates={}
    for p in heads:
        u=fresh(1)[0];gates[p]=u
        for s,m in zip(sels,ms):emit(-s,u if p in m else -u)
    for name in data['names']:
        row=data['full'][name];state=root
        for t,c in enumerate(row):
            stage=(name,t)
            positions={1:[0],2:[8]}.get(t,heads)
            switches=fresh(len(positions));one(switches);h=dict(zip(positions,switches))
            for p,v in h.items():
                emit(-v,gates[p])
                for literal in pattern(state[p],c):emit(-v,literal)
                emit(v,*mismatch(state[p],c))
            for p in sorted(set(range(83))-set(h)):emit(*mismatch(state[p],c))
            if t==len(row)-1:break
            transposed=[]
            for p,old in enumerate(state):
                writers=[h[k] for k in [p,(p-33)%83] if k in h]
                new=fresh(7) if writers else old
                transposed.append(new)
                if not writers:continue
                for i,(o,n) in enumerate(zip(old,new)):
                    emit(*writers,-o,n);emit(*writers,o,-n)
                    if p in h:
                        a=state[(p+33)%83][i]
                        emit(-h[p],-a,n);emit(-h[p],a,-n)
                    if (p-33)%83 in h:emit(-h[(p-33)%83],pattern(new,c)[i])
                if (p-33)%83 in h:emit(h[(p-33)%83],*mismatch(new,c))
            state=transposed[-8:]+transposed[:-8]
    assert (serial,count,digest.hexdigest())==(rec['variables'],rec['clauses'],rec['cnf_sha256'])
    assert sha(HERE/'actual.cnf')==digest.hexdigest()
    print('All clause bytes reconstructed',count)
if __name__=='__main__':audit()
