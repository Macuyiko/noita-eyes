import itertools
import maximal_core
from maximal_core import HERE,ROOT,sha,digest,write,values,verify_clauses,decode_model

def rules(rows,param):
    n,d,s,k=param
    if s<=0 or not k<=d+s<=n-k:return dict(limit=0,stars=[],partners=[])
    limit=(n-d-k)//s;paircells=[];partners=set()
    for a,b in itertools.combinations(range(len(rows)),2):
        if rows[a][0]==rows[b][0]:continue
        for t in range(1,min(len(rows[a]),len(rows[b]),limit+1)):
            if rows[a][t]!=rows[b][t]:break
            paircells.append((a,b,t))
            if d:
                partners.add((a,rows[a][t]));partners.add((b,rows[b][t]))
    stars=[]
    for t in range(1,limit+1):
        parent=list(range(len(rows)))
        def root(i):
            while parent[i]!=i:i=parent[i]
            return i
        for a,b,u in paircells:
            if u==t:parent[root(b)]=root(a)
        groups={}
        for i in range(len(rows)):groups.setdefault(root(i),[]).append(i)
        for group in sorted(groups.values()):
            stars.extend([group[0],b,t]for b in group[1:])
    return dict(limit=limit,stars=stars,partners=[list(r)for r in sorted(partners)])

def additions(z,r):
    n,d,s,k=z['parameter'];out=[]
    for a,b,t in r['stars']:
        A=z['heads'][z['paths'][a][t]];B=z['heads'][z['paths'][b][t]]
        for x,y in zip(A,B):out.extend([(-x,y),(x,-y)])
    for panel,code in r['partners']:
        first=z['heads'][z['paths'][panel][0]]
        for h,H in enumerate(first):
            bits=z['root'][(h+d)%n];out.append(tuple([-H]+[-v if code>>i&1 else v for i,v in enumerate(bits)]))
    return out

def build(rows,param):
    c,z=maximal_core.build(rows,param);z['horizon_base_clauses']=len(c.clauses)
    r=rules(rows,param);extra=additions(z,r);c.clauses.extend(extra)
    z.update(horizon_rules=r,horizon_added_clauses=len(extra),clauses=len(c.clauses))
    return c,z
