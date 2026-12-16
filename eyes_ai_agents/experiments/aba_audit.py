from aba_shift import *
from aba_hold import sets
from free_routes import anyroute
from four_card_loop import E
from aba_paths import pair
Q=Path(__file__)
def allwords(row):
    # For every start identify all equality edges in the 23-cell passage.
    result=set()
    for i in range(len(row)-22):
        w=row[i:i+23]
        edges=tuple((a,b)for a in range(23) for b in range(a+1,23) if w[a]==w[b])
        if any(any(u<a and v>b for u,v in edges) for a,b in edges if b==a+2):result.add(edges)
    return result
report=json.loads(P.with_suffix('.json').read_bytes())['results']
for same in (False,True):
    opts=[]
    for k,g in zip(ks,prefix):
        opts.append([allwords(w)for i,w,h in orbit(D[k],g) if h>=8 and (not same or i//26==starts(D[k])[0]//26)])
    count=sum(bool(x&y&z) for x,y,z in itertools.product(*opts))
    print(same,count)
    assert count==report[str((8,same))]['window23']
distances={}
for start in (0,1):
    m=[d for d in range(1,42) if pair((d,83-d),start)]
    n=[d for d in m if anyroute((d,83-d),[(z[0][0][1]-start,z[0][1][1]-start)for z in E])]
    assert m==[1,18,27,29] and n==[1]
    distances[start]=m,n
audit=[]
for r in json.loads(Q.with_name('aba_hold.json').read_bytes())['results']:
    start,policy,det=r['job'];key=r['key']
    assert [13,'False']in r['tests'] and [14,'True'] in r['tests']
    pos={c:i for i,c in enumerate(key['deck'])};assert len(pos)==83
    heads={};disp={};maxruns={}
    for k,row in D.items():
        rank=pos.copy()
        sw=key['steps'][k]
        for j,c in enumerate(row[start:]):
            i=j+start
            heads[k,i]=rank[c]
            if det:assert key['flags'][rank[c]]==sw[j]
            if (k,i) in [('W3',26),('E3',27),('W1',44),('W1',74)]:
                q=(rank[c]-pos[c]+j)%83
                disp[k,i]=q if q<82 else -1
            rank={v:((1-t if sw[j] and t<2 else t)-1)%83 for v,t in rank.items()}
        maxruns[k]=max([0]+[len(list(g))for v,g in itertools.groupby(sw)if v])
    assert all(heads[u]==heads[v] for u,v in sets[policy])
    a,b,c,d=[disp[u]for u in [('W3',26),('E3',27),('W1',44),('W1',74)]]
    assert a-b-c+d==29 and min(a,d)>=13 and max(b,c)<=0
    assert (pos[13]-pos[19])%83 in (15,16)
    audit.append([r['job'],[a,b,c,d],maxruns,len(set(heads.values()))])
    if policy=='middle' and det:print(audit[-1])
files=[Q,C]+[Q.with_name('aba_'+n+'.'+s)for n in ('shift','loop','paths','hold') for s in ('py','json')]+[Q.with_name(n+'.py')for n in ('four_card_loop','free_routes','fresh_clock','swap_wire_class')]
Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes())for f in files},coordinates='all nine raw0/raw1 full, hold caps through last constrained site in each panel',distances=distances,verified=audit))+'\n')
full=Q.with_name('aba_full.json')
r=json.loads(full.read_bytes())
for rec in r['results']:
    start,policy,det,width=rec['job']
    if width==37:
        assert rec['key'] is None
        continue
    z=rec['key'];assert z['width']==83 and [13,'False']in rec['tests']
    assert sha(json.dumps(z).encode())==rec['keysha']
    M={}
    for k,row in D.items():
        rank={c:i for i,c in enumerate(z['deck'])}
        path=z['steps'][k]
        assert len(path)==len(row)-start and '1'*15 not in ''.join(map(str,path))
        for t,c in enumerate(row[start:],start):
            h=M[k,t]=rank[c]
            v=z['flags'][h]
            assert v==path[t-start]
            rank={a:((1-x if v and x<2 else x)-1)%83 for a,x in rank.items()}
    assert len(set(M.values()))==83 and all(M[u]==M[v]for u,v in sets[policy])
audit_data=json.loads(Q.with_suffix('.json').read_bytes())
for f in [full,full.with_suffix('.py')]:audit_data['hashes'][f.name]=sha(f.read_bytes())
audit_data['full_replay']=True
Q.with_suffix('.json').write_text(json.dumps(audit_data)+'\n')
