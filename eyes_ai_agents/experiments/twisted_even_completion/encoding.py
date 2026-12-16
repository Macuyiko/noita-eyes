import itertools


def sign(p):return sum(p[a]>p[b] for a in range(len(p)) for b in range(a+1,len(p)))%2


def build(n,labels,maps,signs,last):
    top=0;clauses=[]
    def fresh(k):
        nonlocal top
        v=list(range(top+1,top+k+1));top+=k;return v
    def one(v):
        clauses.append(v[:]);clauses.extend([[-a,-b] for a,b in itertools.combinations(v,2)])
    left={};right={}
    for c in labels:
        left[c]=fresh(n);right[c]=fresh(n);one(left[c]);one(right[c])
        for a in range(n):clauses.append([-left[c][a],-right[c][a]])
    for c,d in itertools.combinations(labels,2):
        for a,b in itertools.permutations(range(n),2):clauses.append([-left[c][a],-right[c][b],-left[d][a],-right[d][b]])
    matrices=[]
    for j in range(len(signs)):
        p=[fresh(n) for a in range(n)];matrices.append(p)
        for row in p:one(row)
        for col in zip(*p):one(list(col))
    cardpairs=list(itertools.combinations(range(n),2));inversions=[fresh(len(cardpairs)) for p in matrices];xors=[]
    for j,p in enumerate(matrices):
        for inv,(a,b) in zip(inversions[j],cardpairs):
            for x in range(n):
                for y in range(n):clauses.append([-p[a][x],-p[b][y],inv if x>y else -inv])
        prefix=inversions[j][0]
        for inv in inversions[j][1:]:
            z=fresh(1)[0];xors.append([z,prefix,inv]);clauses.extend([[-prefix,-inv,-z],[-prefix,inv,z],[prefix,-inv,z],[prefix,inv,-z]]);prefix=z
        clauses.append([prefix if signs[j] else -prefix])
    for j,m in enumerate(maps):
        odd=signs[j] if j<len(signs) else sign(last)
        for c,d in m.items():
            for source,target in ((left,right if odd else left),(right,left if odd else right)):
                if j<len(matrices):
                    for a in range(n):
                        for b in range(n):clauses.append([-source[c][a],-matrices[j][a][b],target[d][b]])
                else:
                    for a in range(n):clauses.append([-source[c][a],target[d][last[a]]])
    fixed=sorted(c for c,d in maps[-1].items() if c==d)
    if fixed:
        c=fixed[0]
        for a in range(n):
            for b in range(a+1):clauses.append([-left[c][a],-right[c][b]])
    return dict(n=n,labels=list(labels),maps=maps,signs=list(signs),last=list(last),top=top,clauses=clauses,
                left=left,right=right,matrices=matrices,inversions=inversions,xors=xors)


def values(m,chart,actions):
    v=[False]*(m['top']+1);chart={c:list(p) for c,p in chart.items()}
    fixed=sorted(c for c,d in m['maps'][-1].items() if c==d)
    if fixed and chart[fixed[0]][0]>chart[fixed[0]][1]:chart={c:p[::-1] for c,p in chart.items()}
    for c,(a,b) in chart.items():v[m['left'][c][a]]=True;v[m['right'][c][b]]=True
    for j,(grid,p) in enumerate(zip(m['matrices'],actions)):
        for a,b in enumerate(p):v[grid[a][b]]=True
        for inv,(a,b) in zip(m['inversions'][j],itertools.combinations(range(m['n']),2)):v[inv]=p[a]>p[b]
    for z,a,b in m['xors']:v[z]=v[a]!=v[b]
    return v


def dimacs(m):return ('p cnf '+str(m['top'])+' '+str(len(m['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in m['clauses'])).encode()
