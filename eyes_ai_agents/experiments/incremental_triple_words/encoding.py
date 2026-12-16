"""One-hot triple chart, Boolean memberships, and guarded card bijections."""
import itertools


def build(n,maps,last,fixed=None):
    triples=list(itertools.combinations(range(n),3)); total=len(triples)
    masks=[sum(1<<c for c in t) for t in triples]; top=0; clauses=[]; counters=[]
    def var():
        nonlocal top
        top+=1; return top
    q=[[var() for _ in triples] for _ in triples]
    bits=[[var() for _ in range(n)] for _ in triples]
    generators=[[[var() for _ in range(n)] for _ in range(n)] for _ in maps[:-1]]
    selectors=[var() for _ in maps]
    def exactly_one(row):
        clauses.append(row[:])
        if len(row)==1: return
        prefix=[var() for _ in row[:-1]]
        counters.extend((s,row[:i+1]) for i,s in enumerate(prefix))
        clauses.append([-row[0],prefix[0]])
        for i in range(1,len(row)-1):
            clauses.extend([[-row[i],prefix[i]],[-prefix[i-1],prefix[i]],[-row[i],-prefix[i-1]]])
        clauses.append([-row[-1],-prefix[-1]])
    for row in q: exactly_one(row)
    for t in range(total): exactly_one([q[x][t] for x in range(total)])
    clauses.append([q[0][0]])
    for x in range(total):
        for t,mask in enumerate(masks):
            for c in range(n): clauses.append([-q[x][t],bits[x][c] if mask>>c&1 else -bits[x][c]])
    for j,g in enumerate(generators):
        for row in g: exactly_one(row)
        for b in range(n): exactly_one([g[a][b] for a in range(n)])
        for x,y in maps[j].items():
            for a in range(n):
                for b in range(n):
                    clauses.extend([[-selectors[j],-g[a][b],-bits[x][a],bits[y][b]],[-selectors[j],-g[a][b],bits[x][a],-bits[y][b]]])
    action=[triples.index(tuple(sorted(last[c] for c in t))) for t in triples]
    for x,y in maps[-1].items():
        for t in range(total): clauses.append([-selectors[-1],-q[x][t],q[y][action[t]]])
    if fixed is not None:
        for x,mask in enumerate(fixed): clauses.append([q[x][masks.index(mask)]])
    return {'n':n,'top':top,'clauses':clauses,'q':q,'bits':bits,'generators':generators,'counters':counters,'masks':masks,'selectors':selectors}


def assignment(model,chart,actions,context=-1):
    values=[False]*(model['top']+1)
    for x,row in enumerate(model['q']): values[row[model['masks'].index(chart[x])]]=True
    for x,row in enumerate(model['bits']):
        for c,v in enumerate(row): values[v]=bool(chart[x]>>c&1)
    for g,p in zip(model['generators'],actions):
        for a,row in enumerate(g): values[row[p[a]]]=True
    for v,prefix in model['counters']: values[v]=any(values[x] for x in prefix)
    for i,v in enumerate(model['selectors']):values[v]=i!=context
    return [i if values[i] else -i for i in range(1,len(values))]


def dimacs(model):
    return ('p cnf '+str(model['top'])+' '+str(len(model['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in model['clauses'])).encode()
