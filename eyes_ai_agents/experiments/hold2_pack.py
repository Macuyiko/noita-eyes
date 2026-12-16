from hold2_sched import *
src=Path(__file__)
pairs=[list(map(int,k[1:-1].split(','))) for k in json.loads(file.with_suffix('.json').read_bytes())['words']]
groups=[set(e)for e in ties]+[set(col(43))]+[{x}for i in [46,49] for x in col(i)]
while any(a&b for a,b in itertools.combinations(groups,2)):
 a,b=next((a,b)for a,b in itertools.combinations(groups,2)if a&b);groups.remove(b);a.update(b)
groups=[sorted(g) for g in groups]
assert len(groups)==39 and sum(map(len,groups))==92
roots={}
panels=['W1','E2','E4','W4']
sizes=[90,98,101,104]
parent={}
def root(x):
 parent.setdefault(x,x)
 if x!=parent[x]:parent[x]=root(parent[x])
 return parent[x]
def join(x,y):parent[root(y)]=root(x)
for k,n in zip(panels,sizes):
 for t in range(1,n):join((k,t),roots.setdefault(tuple(D[k][1:t+1]),(k,t)))
for x,y in ties:join(x,y)
for t in range(40,52):
 for x in col(t):join(col(t)[0],x)
ids={root(('W1',t)):t-40 for t in range(40,52)}
idx=lambda x:ids.setdefault(root(x),len(ids))
clocks=[[idx((k,t)) for t in range(n)] for k,n in zip(panels,sizes)]
gaps=[]
for k,l,delta,places in [('W1','E2',5,[32,33,35,36,37]),('E4','W4',3,[i for i in range(71,86)if i not in wt]),('E4','W4',3,[87,88,89,91,92,93]),('E4','W4',3,[96,99])]:
 gaps.append([[idx((k,t))for t in places],[idx((l,t+delta))for t in places]])
cells=[[[panels.index(k),i,T[k,i]]for k,i in g]for g in groups]
data=dict(pairs=pairs,groups=cells,clocks=clocks,N=len(ids),gaps=gaps)
src.with_suffix('.json').write_text(json.dumps(data))
print(len(ids),len(groups),len(pairs),gaps)
