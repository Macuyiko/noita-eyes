"""Independent physical-board transport and252-vertex union-find quotient test."""
import collections,hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PERMS=list(itertools.permutations(range(3)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def transport(rows,external,trim):
    paths={}
    for n,row in rows.items():
        board=[None]+list(range(83));blank=0;path={}
        for i,c in enumerate(row):
            if external and i==0:continue
            slot=board.index(c);path[i]=[blank,slot];board[blank],board[slot]=board[slot],board[blank];blank=slot
        paths[n]=path
    maps=[]
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29+trim,57,'E2',34+trim),('E1',34,50,'W1',34)]:
        m={}
        for i in range(s,e):
            for x,y in zip(paths[a][i],paths[b][t+i-s]):assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);maps.append(m)
    return maps
def uf(n):
    parent=list(range(n))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):
        a,b=find(x),find(y)
        if a!=b:parent[b]=a
    return find,join
def feasible(maps,actions):
    find,join=uf(252);rawfind,rawjoin=uf(84)
    for m,g in zip(maps,actions):
        for x,y in m.items():
            rawjoin(x,y)
            for c in range(3):join(3*x+c,3*y+PERMS[g][c])
    raw=collections.defaultdict(set);lift=collections.defaultdict(list)
    for x in range(84):
        raw[rawfind(x)].add(x)
        for c in range(3):lift[find(3*x+c)].append((x,c))
    totals={(0,0)};used=0
    for nodes in sorted(raw.values(),key=min):
        root=min(nodes);choices=[]
        for c in ([0]if root==0 else range(3)):
            members=lift[find(3*root+c)]
            if len(members)!=len(nodes)or {x for x,v in members}!=nodes:continue
            count=tuple(sum(v==i for x,v in members)for i in range(3))
            if count not in choices:choices.append(count)
        if not choices:return False
        used+=len(nodes);new=set()
        for a,b in totals:
            for x,y,z in choices:
                aa,bb=a+x,b+y
                if aa<=28 and bb<=28 and used-aa-bb<=28:new.add((aa,bb))
        totals=new
        if not totals:return False
    return (28,28)in totals
def audit_fit(maps,fit):
    assert fit['status']in ['SAT','EXHAUSTED'];length=len(fit['reasons'])
    assert 1<=length<=1296
    if fit['status']=='EXHAUSTED':assert length==1296
    for i,actions in enumerate(itertools.product(range(6),repeat=4)):
        if i>=length:break
        expected=fit['status']=='SAT'and i==length-1
        assert feasible(maps,actions)==expected
    if fit['status']=='SAT':
        key=fit['key'];assert digest(key)==fit['key_sha256'];q=key['chart'];assert len(q)==84 and q[0]==0 and [q.count(c)for c in range(3)]==[28]*3
        assert key['actions']==list(list(itertools.product(range(6),repeat=4))[length-1])
        for m,g in zip(maps,key['actions']):assert all(q[y]==PERMS[g][q[x]]for x,y in m.items())
def main():
    begin=time.monotonic();inp=json.loads((HERE/'inputs.json').read_bytes());rec=json.loads((HERE/'result.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    pairs=list(itertools.combinations(range(8),2));slots=[(pair,c)for pair in pairs for c in range(3)];index={s:i for i,s in enumerate(slots)}
    for src,fit in zip(inp['sources'],rec['sources'],strict=True):
        assert digest(dict(chart=src['chart'],actions=src['actions']))==src['key_sha256']and sorted(src['chart'])==list(range(84))
        ms=[{int(k):v for k,v in m.items()}for m in src['maps']]
        for m,g in zip(ms,src['actions']):
            assert sorted(g['cards'])==list(range(8))and sorted(g['dial'])==list(range(3))
            for x,y in m.items():
                pair,c=slots[src['chart'][x]];target=(tuple(sorted(g['cards'][v]for v in pair)),g['dial'][c])
                assert src['chart'][y]==index[target]
        assert sum(x==y for x,y in ms[-1].items())==10
        adj=collections.defaultdict(set)
        for x,y in ms[-1].items():
            if x!=y:adj[x].add(y);adj[y].add(x)
        pending=set(adj);sizes=[]
        while pending:
            reached={min(pending)};todo=list(reached)
            for x in todo:
                for y in adj[x]-reached:reached.add(y);todo.append(y)
            pending-=reached;sizes.append(len(reached))
        assert sorted(sizes)==[2,2,3]
        audit_fit(ms,fit)
    actual={}
    for external in [False,True]:
        for trim in [0,1]:
            name=f'raw{int(external)}_h5trim{trim}';maps=transport(rows,external,trim)
            assert maps==[{int(k):v for k,v in m.items()}for m in inp['cases'][name]]
            audit_fit(maps,rec['actual'][name]);assert rec['actual'][name]['status']=='EXHAUSTED'
            actual[name]=dict(status='EXHAUSTED',actions=1296,map_domains=list(map(len,maps)))
    report=dict(passed=True,actual=actual,source_prefix_checks=[len(f['reasons'])for f in rec['sources']],
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
