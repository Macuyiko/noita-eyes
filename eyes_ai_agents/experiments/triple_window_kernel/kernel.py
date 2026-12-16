import itertools

def build(n=9,length=4,input_vars=None,start_var=0,cardinality=True):
    clauses=[];top=start_var
    def var():
        nonlocal top
        top+=1;return top
    x=input_vars if input_vars is not None else [[var() for _ in range(n)] for _ in range(length+1)]
    assert len(x)==length+1 and all(len(r)==n for r in x)
    y=[[var() for _ in range(n)] for _ in range(n)]
    score=[[var() for _ in range(length)] for _ in range(n)]
    selected=[var() for _ in range(n)]
    def one(row):
        clauses.append(row[:]);clauses.extend([-a,-b] for a,b in itertools.combinations(row,2))
    if cardinality:
        for row in x:
            clauses.extend([-v for v in s] for s in itertools.combinations(row,4))
            clauses.extend(list(s) for s in itertools.combinations(row,n-2))
    for row in y:one(row)
    for c in range(n):one([y[p][c] for p in range(n)])
    for p in range(n):
        for c in range(n):
            for k in range(length):
                clauses.extend([[-y[p][c],-x[k][c],score[p][k]],[-y[p][c],x[k][c],-score[p][k]]])
            clauses.extend([[-y[p][c],-x[length][c],selected[p]],[-y[p][c],x[length][c],-selected[p]]])
    for p in range(n-1):
        for k in range(length-1,-1,-1):
            higher=list(range(k+1,length))
            for values in itertools.product([False,True],repeat=len(higher)):
                clause=[]
                for bit,value in zip(higher,values):
                    clause.extend([-score[p][bit] if value else score[p][bit],
                                   -score[p+1][bit] if value else score[p+1][bit]])
                clauses.append(clause+[score[p][k],-score[p+1][k]])
    triples=list(itertools.combinations(range(n),3));forbidden={(0,1,2)}
    for t in triples[1:]:
        after=list(t)+[c for c in range(n) if c not in t]
        forbidden.add(tuple(sorted(after.index(c) for c in range(3))))
    clauses.extend([-selected[p] for p in t] for t in sorted(forbidden))
    return dict(top=top,clauses=clauses,x=x,y=y,score=score,selected=selected,
        n=n,length=length,forbidden=sorted(forbidden))

def assumptions(model,masks):
    return [v if mask>>c&1 else -v for row,mask in zip(model['x'],masks) for c,v in enumerate(row)]

def dimacs(model,units=()):
    clauses=model['clauses']+[[v] for v in units]
    return ('p cnf '+str(model['top'])+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)).encode()
