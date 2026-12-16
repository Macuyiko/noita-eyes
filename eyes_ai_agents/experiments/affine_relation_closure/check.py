"""Independent list-based GF3 elimination; no producer or compiled algebra import."""
import hashlib,itertools,json,random
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
WINDOWS=[('E2',39,71,'E2',74,106),('E4',57,90,'E5',58,91),('E4',68,102,'W4',71,105),('E1',33,50,'W1',33,50)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def reduce_rows(rows,n,columns=None):
    a=[[v%3 for v in row] for row in rows];rank=0
    for col in (range(n) if columns is None else columns):
        pivot=next((i for i in range(rank,len(a)) if a[i][col]),None)
        if pivot is None:continue
        a[rank],a[pivot]=a[pivot],a[rank]
        if a[rank][col]==2:a[rank]=[(2*v)%3 for v in a[rank]]
        for i,row in enumerate(a):
            if i!=rank and row[col]:
                c=row[col];a[i]=[(v-c*w)%3 for v,w in zip(row,a[rank])]
        rank+=1
        if rank==len(a):break
    return a,rank
def basis(rows,n):
    a,r=reduce_rows(rows,n);return a[:r]
def inside(rows,domain,n):
    # Eliminate forbidden coordinates DIRECTLY on relation rows. The remaining
    # rows span the intersection. Producer instead solves a coefficient nullspace.
    a,r=reduce_rows(rows,n,[j for j in range(n) if not domain[j]])
    return a[r:]
def collide(rows,n):
    signatures=[[int(i==j) for j in range(n)] for i in range(n)]
    for row in rows:
        p=next(i for i,c in enumerate(row) if c);signatures[p]=[(-v)%3 for v in row];signatures[p][p]=0
    for i in range(n):
        for j in range(i+1,n):
            if signatures[i]==signatures[j]:return [i,j]
    return [-1,-1]
def close(row,maps):
    n=len(row);r=basis([row],n);hist=[len(r)];pair=collide(r,n)
    if pair[0]>=0:return r,hist,pair
    for _ in range(n+1):
        old=len(r)
        for mapping in maps:
            selected=inside(r,[x>=0 for x in mapping],n);images=[]
            for relation in selected:
                image=[0]*n
                for j,dest in enumerate(mapping):
                    if dest>=0:image[dest]=relation[j]
                images.append(image)
            r=basis(r+images,n);pair=collide(r,n)
            if pair[0]>=0:return r,hist+[len(r)],pair
        hist.append(len(r))
        if len(r)==old:return r,hist,[-1,-1]
    raise AssertionError('rank growth')
def arrays(maps,labels):
    index={v:i for i,v in enumerate(labels)};out=[]
    for m in maps+[{v:k for k,v in m.items()} for m in maps]:
        out.append([index[m[v]] if v in m and m[v] in index else -1 for v in labels])
    return out
def choose_seed(maps):
    candidates=[]
    for mask in range(1,256):
        generators=[i for i in range(8) if (mask>>i)&1];domain=[j for j in range(len(maps[0])) if all(maps[i][j]>=0 for i in generators)]
        if len(domain)>=6:candidates.append(((-len(generators),-len(domain),generators),domain))
    if not candidates:return list(range(6)),dict(generators=[],intersection_size=0)
    k,d=min(candidates);return d[:6],dict(generators=k[2],intersection_size=len(d))
def coefficients():
    out=[]
    for row in itertools.product(range(3),repeat=6):
        if sum(row)%3==0 and any(row) and next(v for v in row if v)==1:out.append(list(row))
    assert len(out)==121;return out
def check_case_set(result,maps):
    n=len(maps[0]);assert len(result['cases'])==121
    for c,expected in zip(result['cases'],coefficients()):
        assert c['coefficients']==expected
        row=[0]*n
        for j,v in zip(result['seed'],expected):row[j]=v
        b,h,p=close(row,maps)
        assert b==c['basis'] and h==c['history'] and p==c['collision'] and len(b)==c['rank']
        assert all(sum(row)%3==0 for row in b)
    assert result['rejected']==all(c['collision'][0]>=0 for c in result['cases'])
def fullspace(rows,n):
    return {tuple(sum(c*r[j] for c,r in zip(coeff,rows))%3 for j in range(n)) for coeff in itertools.product(range(3),repeat=len(rows))}
def extract(rows):
    maps=[]
    for a,s,e,b,t,u in WINDOWS:
        pairs=list(zip(rows[a][s:e],rows[b][t:u]));m=dict(pairs)
        assert len(set(m.values()))==len(m) and all(m[x]==y for x,y in pairs);maps.append(m)
    return maps
def main():
    r=json.loads((H/'result.json').read_bytes());assert r['terminal']
    for file,h in r['hashes'].items():assert sha(ROOT/file)==h
    assert len(r['tiny'])==32
    for item in r['tiny']:
        n=len(item['domain']);s=fullspace(item['source'],n);assert fullspace(item['basis'],n)==s
        wanted={row for row in s if all(not v for v,keep in zip(row,item['domain']) if not keep)}
        got=inside(basis(item['source'],n),item['domain'],n)
        assert fullspace(got,n)==wanted==fullspace(item['intersection'],n)
    assert len(r['fixtures'])==12;case_sets=0;known_cases=0
    for number,f in enumerate(r['fixtures']):
        assert f['seed_rng']==376001+number;rng=random.Random(f['seed_rng']);labels=rng.sample(range(83),83);assert labels==f['labeling']
        coords={labels[x]:[(x//3**j)%3 for j in range(4)] for x in range(81)};maps=[]
        for key,size in zip(f['keys'],[50,50,50,30]):
            a=[[int(i==j) for j in range(4)] for i in range(4)]
            for _ in range(16):
                i,j=rng.sample(range(4),2);c=rng.choice([1,2]);a[i]=[(x+c*y)%3 for x,y in zip(a[i],a[j])]
            b=[rng.randrange(3) for _ in range(4)];domain=rng.sample(range(81),size)
            assert key==dict(A=a,b=b,domain=domain) and len(basis(a,4))==4
            m={}
            for x in domain:
                v=coords[labels[x]];w=[(sum(a[i][j]*v[j] for j in range(4))+b[i])%3 for i in range(4)];dest=sum(c*3**j for j,c in enumerate(w));m[labels[x]]=labels[dest]
            maps.append(m)
        assert f['maps']==[list(map(list,sorted(m.items()))) for m in maps] and f['labels']==sorted(coords)
        ma=arrays(maps,f['labels']);seed,info=choose_seed(ma);assert seed==f['result']['seed'] and info==f['seed_info'];check_case_set(f['result'],ma);case_sets+=1
        valid=[]
        for i,c in enumerate(f['result']['cases']):
            if all(sum(c['coefficients'][j]*coords[f['labels'][seed[j]]][axis] for j in range(6))%3==0 for axis in range(4)):
                valid.append(i);assert c['collision'][0]<0
                for row in c['basis']:
                    assert all(sum(row[j]*coords[v][axis] for j,v in enumerate(f['labels']))%3==0 for axis in range(4))
        assert valid==f['valid_known_cases'] and valid and not f['result']['rejected'];known_cases+=len(valid)
        print('checked fixture',number,flush=True)
    negative=r['negative'];nm=[dict(m) for m in negative['maps']];assert nm[0]=={i:(i+1)%7 for i in range(7)} and nm[1]=={i:1 if i==0 else 0 if i==1 else i for i in range(7)}
    ma=arrays(nm,list(range(7)));seed,info=choose_seed(ma);assert seed==negative['result']['seed'] and info==negative['seed_info'];check_case_set(negative['result'],ma);assert negative['result']['rejected'];case_sets+=1
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());rows={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,rows.values()))==1036
    maps=extract(rows);a=r['actual'];assert a['maps']==[list(map(list,sorted(m.items()))) for m in maps]
    # Independent transitive set-union connectivity, not producer's graph traversal.
    sets=[{v} for v in range(83)]
    for m in maps[:3]:
        for x,y in m.items():
            joined=set().union(*(s for s in sets if x in s or y in s));sets=[s for s in sets if x not in s and y not in s]+[joined]
    parts=sorted([sorted(s) for s in sets],key=lambda s:(-len(s),s));assert parts==a['components'] and parts[0]==a['labels'] and len(a['labels'])==68
    ma=arrays(maps,a['labels']);seed,info=choose_seed(ma);assert seed==a['result']['seed'] and info==a['seed_info'];check_case_set(a['result'],ma);case_sets+=1
    assert len(r['controls'])==16
    for i,c in enumerate(r['controls']):
        assert c['seed_rng']==376201+i;p=random.Random(c['seed_rng']).sample(range(83),83);assert p==c['rename']
        renamed={n:[p[v] for v in row] for n,row in rows.items()};transported=[p[v] for v in a['labels']]
        assert transported==c['transported_labels'] and arrays(extract(renamed),transported)==ma and c['arrays_identical']
    bad=[c for c in a['result']['cases'] if c['collision'][0]>=0];nontrivial=[c for c in bad if sum(v!=0 for v in c['coefficients'])>2]
    out=dict(status='PASS',case_sets_recomputed=case_sets,cases_recomputed=case_sets*121,known_coordinate_cases=known_cases,actual_survivors=121-len(bad),actual_nontrivial_rejections=len(nontrivial),actual_rejected=a['result']['rejected'],invariant_transports=16,controls_identical_deduplicated=True,result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_bytes(canonical(out)+b'\n');print(json.dumps(out))

if __name__=='__main__':main()
