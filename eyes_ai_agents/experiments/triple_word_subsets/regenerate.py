"""Independent formula-indexed generation of all-unknown-action CNFs."""
import itertools


def build(n,maps,anchor=None,fixed=None):
    triples=list(itertools.combinations(range(n),3)); count=len(triples); masks=[sum(1<<c for c in t) for t in triples]
    q=lambda x,t:1+x*count+t
    bit=lambda x,c:1+count*count+x*n+c
    gen=lambda j,a,b:1+count*count+count*n+j*n*n+a*n+b
    top=count*count+count*n+len(maps)*n*n; clauses=[];counters=[]
    def one(row):
        nonlocal top
        clauses.append(row[:]);previous=None
        for i,x in enumerate(row[:-1]):
            top+=1;current=top;counters.append((current,row[:i+1]));clauses.append([-x,current])
            if previous is not None:clauses.extend([[-previous,current],[-x,-previous]])
            previous=current
        if previous is not None:clauses.append([-row[-1],-previous])
    for x in range(count):one([q(x,t) for t in range(count)])
    for t in range(count):one([q(x,t) for x in range(count)])
    clauses.append([q(0,0)])
    if anchor is not None:clauses.append([q(1,masks.index(anchor))])
    for x in range(count):
        for t,triple in enumerate(triples):
            for c in range(n):clauses.append([-q(x,t),bit(x,c) if c in triple else -bit(x,c)])
    for j,mapping in enumerate(maps):
        for a in range(n):one([gen(j,a,b) for b in range(n)])
        for b in range(n):one([gen(j,a,b) for a in range(n)])
        for x,y in mapping.items():
            for a in range(n):
                for b in range(n):clauses.extend([[-gen(j,a,b),-bit(x,a),bit(y,b)],[-gen(j,a,b),bit(x,a),-bit(y,b)]])
    if fixed is not None:
        for x,mask in enumerate(fixed):clauses.append([q(x,masks.index(mask))])
    return top,clauses,counters


def dimacs(top,clauses):
    return ('p cnf '+str(top)+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)).encode()


def assignment(top,counters,chart,actions,n):
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)];count=len(masks);true=set()
    for x,mask in enumerate(chart):
        true.add(1+x*count+masks.index(mask))
        for c in range(n):
            if mask>>c&1:true.add(1+count*count+x*n+c)
    for j,p in enumerate(actions):
        for a,b in enumerate(p):true.add(1+count*count+count*n+j*n*n+a*n+b)
    for v,prefix in counters:
        if any(x in true for x in prefix):true.add(v)
    return [i if i in true else -i for i in range(1,top+1)]
