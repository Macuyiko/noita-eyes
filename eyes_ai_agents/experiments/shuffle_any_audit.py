from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from hashlib import sha256
from pysat.card import CardEnc
from pysat.solvers import Solver
import json
p=Path(__file__)
src=p.parent.parent/'data/corpus.json'
bound=p.with_name('shuffle_any_support.json')
data=json.loads(src.read_bytes())['full']
d=json.loads(bound.read_bytes())
win={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
pairs=[((a,i+t),(b,j+t)) for name,(a,i,b,j,n) in win.items() for t in range(int(name=='W1S'),n)]
def valid(sig,links):
    adj=defaultdict(list)
    def add(a,b,j):
        adj[a].append((b,j))
        adj[b].append((a,-j))
    for t,((k,i),(l,j)) in enumerate(pairs):
        add((sig[2*t],data[k][i]),(sig[2*t+1],data[l][j]),j-i)
    for k,c in links:add((k,c),('root',c),0)
    done=set()
    for x in adj:
        if x in done:continue
        queue=[x];r={x:0}
        for u in queue:
            for v,delta in adj[u]:
                a=(r[u]+delta)%83
                if v not in r:r[v]=a;queue.append(v)
                if r[v]!=a:return False
        done.update(queue)
        if len(set((a,r[a,c]) for a,c in r))!=len(r):return False
    return True
def check(row):
    assert all(not valid(row['signature'],cl) for cl in row['clauses'])
    cs=[[1+c+83*(k=='W4') for k,c in cl] for cl in row['clauses']]
    limit=int(row['bound'])-1
    top=166
    for start in [1,84]:
        enc=CardEnc.atmost(list(range(start,start+83)),limit,top_id=top)
        top=enc.nv;cs.extend(enc.clauses)
    with Solver(name='cadical195',bootstrap_with=cs) as s:assert s.solve() is False
def main():
    # N2094: no two events confined to a single panel can work.
    # A match with both sides ordinary at entry has a constant translation,
    # even if both encounter a later simultaneous exception.
    h3={(data['E4'][i],data['W4'][i+3]) for i in range(68,102)}
    h5={(data['W1'][i],data['E2'][i+5]) for i in range(29,57)}
    assert (77,79) in h3 and (79,77) in h5 and (3+5)%83!=0
    touches=defaultdict(set)
    for j,(a,b) in enumerate(pairs):touches[a].add(j);touches[b].add(j)
    cases=Counter();counts=Counter()
    for a,b in combinations(data,2):
        A=Counter();B=Counter()
        for k,r in [(a,A),(b,B)]:
            for i in range(len(data[k])):
                pos=tuple(t for t,x in enumerate(sum(pairs,())) if x[0]==k and x[1]>i)
                before=(k in ('W1','E2','E4','W4') and i<dict(W1=29,E2=34,E4=68,W4=71)[k])
                r[frozenset(touches[k,i]),pos,before]+=1
        for (u,x,early),n in A.items():
            for (v,y,other),m in B.items():
                if u!=v:continue
                counts['tied']+=n*m
                if not early and not other:continue
                counts['early']+=n*m
                sig=['root']*306
                for j in x:sig[j]='E2'
                for j in y:sig[j]='W4'
                cases[tuple(sig)]+=n*m
    verified=[]
    for sig,count in cases.items():
        if not valid(sig,[]):continue
        row,=[r for r in d['results'] if tuple(r['signature'])==sig]
        check(row)
        verified.append([row['example'],count,row['bound']])
    print(counts,verified)
    files=[src,p,bound,p.with_name('shuffle_rule_audit.json')]
    p.with_suffix('.json').write_text(json.dumps(dict(counts=counts,verified=verified,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
