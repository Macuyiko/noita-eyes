import collections,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def graph(a,b):
    n=len(a);adj=[[] for _ in range(n+1)]
    for left in range(n):
        forward={};backward={}
        for right in range(left,n):
            u,v=a[right],b[right]
            if (u in forward and forward[u]!=v) or (v in backward and backward[v]!=u):break
            forward[u]=v;backward[v]=u;adj[left].append(right+1)
    dist=[n+1]*(n+1);ways=[0]*(n+1);dist[0]=0;ways[0]=1
    for u in range(n):
        for v in adj[u]:
            if dist[u]+1<dist[v]:dist[v]=dist[u]+1;ways[v]=ways[u]
            elif dist[u]+1==dist[v]:ways[v]+=ways[u]
    back=[n+1]*(n+1);bw=[0]*(n+1);back[n]=0;bw[n]=1
    for u in range(n-1,-1,-1):
        back[u]=1+min(back[v] for v in adj[u]);bw[u]=sum(bw[v] for v in adj[u] if back[v]+1==back[u])
    possible=[v for v in range(1,n) if dist[v]+back[v]==dist[n]]
    mandatory=[v for v in possible if ways[v]*bw[v]==ways[n]]
    return adj,dist[n]-1,ways[n],possible,mandatory
def validate(result,a,b,start):
    assert result['interval']==[start,start+len(a)]
    adj,minimum,count,possible,mandatory=graph(a,b)
    assert result['minimum_changes']==minimum and result['optimal_cut_sets']==count
    assert result['possible_optimal_cuts']==[start+i for i in possible] and result['mandatory_optimal_cuts']==[start+i for i in mandatory]
    conflicts=[]
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            if (a[i]==a[j])!=(b[i]==b[j]):
                conflicts.append({'cells':[start+i,start+j],'interval':[start+i+1,start+j+1],'values':[[a[i],b[i]],[a[j],b[j]]]})
    assert conflicts==result['conflicts']
    packed=result['packed_conflicts'];assert len(packed)==minimum
    for c in packed:assert c in conflicts
    assert all(x['interval'][1]<=y['interval'][0] for x,y in zip(packed,packed[1:]))
    cuts=result['cuts'];assert len(cuts)==minimum and cuts==sorted(set(cuts))
    assert all(any(l<=x<r for x in cuts) for l,r in (c['interval'] for c in conflicts))
    borders=[0]+[x-start for x in cuts]+[len(a)]
    assert all(r in adj[l] for l,r in zip(borders,borders[1:]))
def physical(plain,key):
    positions={card:card for card in range(len(key[0]))};out=[];heads={perm[0]:i for i,perm in enumerate(key)};decoded=[]
    for p in plain:
        emitted=next(card for card,pos in positions.items() if pos==key[p][0]);out.append(emitted)
        decoded.append(heads[positions[emitted]])
        inverse={old:new for new,old in enumerate(key[p])}
        positions={card:inverse[pos] for card,pos in positions.items()}
    assert decoded==plain
    return out
def main():
    r=json.loads((P/'result.json').read_text());rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    for name,value in r['hashes'].items():assert sha(ROOT/name)==value
    count=0
    for n in range(1,7):
        for a in itertools.product(range(2),repeat=n):
            for b in itertools.product(range(2),repeat=n):
                adj,minimum,ways,possible,mandatory=graph(a,b);optimal=[]
                for mask in range(1<<(n-1)):
                    cuts=[i for i in range(1,n) if mask>>(i-1)&1];bounds=[0]+cuts+[n]
                    # Brute direct pair-equivalence condition, no interval graph call.
                    valid=all(all((a[i]==a[j])==(b[i]==b[j]) for i in range(l,u) for j in range(l,u)) for l,u in zip(bounds,bounds[1:]))
                    if valid and len(cuts)==minimum:optimal.append(cuts)
                    assert not (valid and len(cuts)<minimum)
                assert len(optimal)==ways and sorted({x for c in optimal for x in c})==possible
                assert sorted(set.intersection(*(set(c) for c in optimal)))==mandatory
                count+=1
    assert count==r['tiny_oracles']==5460
    one=r['one_change'];assert [[0]+physical(p,one['key']) for p in one['plaintext']]==one['raw'];validate(one['result'],*one['raw'],0)
    assert one['result']['minimum_changes']==1 and 5 in one['result']['possible_optimal_cuts']
    for plant in r['plants']:
        assert digest(plant['key'])==plant['key_sha256'] and digest(plant['raw'])==plant['input_sha256']
        assert len(plant['key'])==37 and len({p[0] for p in plant['key']})==37
        for name,plain in plant['plaintext'].items():
            assert len(plain)==len(rows[name]) and physical(plain,plant['key'])==plant['raw'][name]
        changes=[i for i,(a,b) in enumerate(zip(plant['plaintext']['E1'],plant['plaintext']['W1'])) if a!=b]
        assert changes==[33,50,70,90]
        for start,test in enumerate(plant['tests']):
            validate(test,plant['raw']['E1'][start:99],plant['raw']['W1'][start:99],start)
            assert test['minimum_changes']<=len([i for i in changes if i>start])
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    for name,data in [('actual',rows),('control',control)]:
        for start,test in enumerate(r[name]):validate(test,data['E1'][start:99],data['W1'][start:99],start)
    for case in r['renamings']:
        perm=case['key'];assert sorted(perm)==list(range(83))
        renamed={name:[perm[c] for c in row] for name,row in rows.items()}
        for start,test in enumerate(case['tests']):
            validate(test,renamed['E1'][start:99],renamed['W1'][start:99],start)
            for key in ['minimum_changes','cuts','optimal_cut_sets','possible_optimal_cuts','mandatory_optimal_cuts']:assert test[key]==r['actual'][start][key]
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'tiny_oracles':count,'known_key_cells':sum(sum(map(len,p['raw'].values())) for p in r['plants']),
         'scope':'Independent segment graph/all shortest paths, disjoint interval lower and cut upper certificates, tiny brute partitions, physical inverse-position key replay, full source/hash/control transports; conditional bound, no historic key/PT recovery.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
