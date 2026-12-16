import itertools


def build(n,maps,last,fixed=None):
    triples=list(itertools.combinations(range(n),3));count=len(triples);masks=[sum(1<<c for c in t) for t in triples]
    q=lambda x,t:1+x*count+t
    bit=lambda x,c:1+count*count+x*n+c
    gen=lambda j,a,b:1+count*count+count*n+j*n*n+a*n+b
    primary=count*count+count*n+(len(maps)-1)*n*n
    selectors=list(range(primary+1,primary+len(maps)+1));top=primary+len(maps);clauses=[];counters=[]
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
    for x in range(count):
        for t,triple in enumerate(triples):
            for c in range(n):clauses.append([-q(x,t),bit(x,c) if c in triple else -bit(x,c)])
    for j,mapping in enumerate(maps[:-1]):
        for a in range(n):one([gen(j,a,b) for b in range(n)])
        for b in range(n):one([gen(j,a,b) for a in range(n)])
        for x,y in mapping.items():
            for a in range(n):
                for b in range(n):clauses.extend([[-selectors[j],-gen(j,a,b),-bit(x,a),bit(y,b)],[-selectors[j],-gen(j,a,b),bit(x,a),-bit(y,b)]])
    for x,y in maps[-1].items():
        for t,triple in enumerate(triples):
            image=tuple(sorted(last[c] for c in triple));clauses.append([-selectors[-1],-q(x,t),q(y,triples.index(image))])
    if fixed is not None:
        for x,mask in enumerate(fixed):clauses.append([q(x,masks.index(mask))])
    return top,clauses,counters,selectors


def dimacs(top,clauses):return ('p cnf '+str(top)+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)).encode()


def assignment(top,counters,selectors,chart,actions,n,context):
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)];count=len(masks);true=set()
    for x,mask in enumerate(chart):
        true.add(1+x*count+masks.index(mask))
        for c in range(n):
            if mask>>c&1:true.add(1+count*count+x*n+c)
    for j,p in enumerate(actions[:-1]):
        for a,b in enumerate(p):true.add(1+count*count+count*n+j*n*n+a*n+b)
    for v,prefix in counters:
        if any(x in true for x in prefix):true.add(v)
    for j,s in enumerate(selectors):
        if j!=context:true.add(s)
    return [i if i in true else -i for i in range(1,top+1)]
