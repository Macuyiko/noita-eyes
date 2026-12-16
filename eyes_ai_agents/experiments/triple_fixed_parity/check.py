"""Independent determinant-sign circuits, complete CNFs and recipe replay."""
from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,random,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HP=ROOT/'experiments/triple_h5_joint/check.py'
sp=importlib.util.spec_from_file_location('parity_prior_audit',HP);prior=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sign(p):
    cycles=prior.cardtype(p);return (len(p)-len(cycles))%2
def regenerate(n,maps,last,odd):
    top,clauses,counters=prior.regen.regenerate(n,maps,last);count=len(prior.masks(n));specs=[]
    for j in range(len(maps)-1):
        inversions=[]
        for a in range(n):
            for b in range(a+1,n):
                top+=1;v=top;inversions.append((a,b,v))
                for x in range(n):
                    for y in range(n):
                        if x==y:continue
                        ga=1+count*count+count*n+j*n*n+a*n+x
                        gb=1+count*count+count*n+j*n*n+b*n+y
                        clauses.append([-ga,-gb,v if x>y else -v])
        top+=1;chain=[top];clauses.append([-top])
        for _,_,v in inversions:
            prev=chain[-1];top+=1;chain.append(top)
            clauses.extend([[-prev,-v,-top],[prev,v,-top],[prev,-v,top],[-prev,v,top]])
        clauses.append([chain[-1] if odd else -chain[-1]]);specs.append((inversions,chain))
    return top,clauses,counters,specs
def values(n,chart,actions,top,counters,specs):
    ms=prior.masks(n);count=len(ms);v=[False]*(top+1)
    for x,m in enumerate(chart):
        v[1+x*count+ms.index(m)]=True
        for c in range(n):v[1+count*count+x*n+c]=bool(m>>c&1)
    for j,p in enumerate(actions[:-1]):
        for a,b in enumerate(p):v[1+count*count+count*n+j*n*n+a*n+b]=True
    for var,ls in counters:v[var]=any(v[l] for l in ls)
    for p,(inversions,chain) in zip(actions,specs):
        for (a,b,iv),prev,nextv in zip(inversions,chain,chain[1:]):
            v[iv]=p[a]>p[b];v[nextv]=v[prev]!=v[iv]
    return v
def tiny():
    ms=prior.masks(4);chart=ms;last=list(range(4));checked=0
    for p in itertools.permutations(range(4)):
        idx={m:i for i,m in enumerate(chart)};mapping={x:idx[prior.image(m,p)] for x,m in enumerate(chart)}
        for odd in (0,1):
            maps=[mapping,{}];top,clauses,counters,specs=regenerate(4,maps,last,odd)
            v=values(4,chart,[p,last],top,counters,specs)
            got=all(any(v[abs(l)]==(l>0) for l in c) for c in clauses)
            assert got==(sign(p)==odd);checked+=1
    return checked
def recipe():
    ms=prior.masks(9);records=[]
    for odd in (0,1):
        allowed=[]
        for t in itertools.combinations(range(9),3):
            if t in ((0,1,2),(0,1,3),(0,3,4),(3,4,5)):continue
            p=list(t)+[c for c in range(9) if c not in t]
            if sign(p)==odd:allowed.append(t)
        assert len(allowed)==(42 if odd==0 else 38)
        for seed in (798900+odd*10,798901+odd*10):
            rng=random.Random(seed);board={m:c for m,c in zip(ms,[-1]+rng.sample(range(83),83))};head=list(range(9));initial=board.copy();word=[rng.choice(allowed) for _ in range(1036)];ct=[]
            for i,t in enumerate(word):
                old=sum(1<<c for c in head[:3]);new=sum(1<<head[c] for c in t)
                ct.append(board[new]);assert ct[-1]>=0 and (i==0 or ct[-1]!=ct[-2])
                board[old],board[new]=board[new],board[old];head=[head[c] for c in t]+[head[c] for c in range(9) if c not in t]
                assert sign(head)==(odd*(i+1))%2
            # Physical inversion from only known initial board and ciphertext.
            bd=initial.copy();h=list(range(9));decoded=[]
            for c in ct:
                target=next(m for m,label in bd.items() if label==c)
                t=tuple(i for i,x in enumerate(h) if target>>x&1);assert t in allowed
                decoded.append(t);old=sum(1<<x for x in h[:3]);bd[old],bd[target]=bd[target],bd[old]
                h=[h[i] for i in t]+[h[i] for i in range(9) if i not in t]
            assert decoded==word and bd==board and h==head
            digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
            records.append(dict(odd=odd,seed=seed,steps=1036,commands=len(allowed),
                                initial_key_sha256=digest(initial),input_sha256=digest(word),ciphertext_sha256=digest(ct)))
    return records
def proof(rec):
    name=rec['name'];raw=gzip.open(HERE/(name+'.cnf.gz'),'rb').read();path=HERE/(name+'.cnf');path.write_bytes(raw)
    assert sha(HERE/(name+'.drup'))==rec['proof_sha256'];start=time.monotonic()
    try:
        p=subprocess.run([str(prior.CHECKER),str(path),str(HERE/(name+'.drup'))],capture_output=True,text=True,timeout=60)
        out=p.stdout+p.stderr;(HERE/(name+'.proof.log')).write_text(out)
        passed=p.returncode==0 and 's VERIFIED' in out
        return dict(name=name,status='CHECKED_UNSAT' if passed else 'PROOF_CHECK_FAILED',seconds=time.monotonic()-start)
    except subprocess.TimeoutExpired:return dict(name=name,status='UNKNOWN_PROOF_TIMEOUT')
def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    trace=prior.physical(rows);actual=[]
    oldinp=json.loads((ROOT/'experiments/triple_h5_joint/inputs.json').read_bytes())
    for a,s,e,b,t in oldinp['windows']:
        m={}
        for k in range(e-s):
            for x,y in zip(trace[a][s+k],trace[b][t+k]):assert m.get(x,y)==y;m[x]=y
        actual.append(m)
    assert actual==[{int(k):v for k,v in m.items()} for m in inp['actual']]
    assert [s-a for a,s in [(40,75),(69,72),(29,34),(34,34)]]==[35,3,5,0]
    for name,src in inp['sources'].items():
        maps=[{int(k):v for k,v in m.items()} for m in src['maps']];prior.witness(maps,src)
        top,clauses,counters,specs=regenerate(9,maps,src['actions'][-1],int(name[0]));v=values(9,src['chart'],src['actions'],top,counters,specs)
        assert all(any(v[abs(l)]==(l>0) for l in c) for c in clauses)
    for rec in result['sources']+result['actual']:
        maps=actual if '_actual' in rec['name'] else [{int(k):v for k,v in m.items()} for m in inp['sources'][rec['name']]['maps']]
        top,clauses,_,_=regenerate(9,maps,rec['last'],rec['odd'])
        raw=gzip.open(HERE/(rec['name']+'.cnf.gz'),'rb').read();assert hashlib.sha256(raw).hexdigest()==rec['cnf_sha256']
        nt,nc=prior.regen.parse(raw);assert nt==top==rec['variables'] and nc==clauses and len(nc)==rec['clauses']
        if rec['status']=='SAT':
            signed=set(json.loads((HERE/(rec['name']+'.model.json')).read_bytes()));assert sha(HERE/(rec['name']+'.model.json'))==rec['model_sha256']
            assert all(any(l in signed for l in c) for c in clauses);prior.witness(maps,rec['witness'])
            assert all(sign(p)==rec['odd'] for p in rec['witness']['actions'][:-1]) and sign(rec['last'])==0
    admitted=[mode for mode in (0,1) if all(r['status']=='SAT' for r in result['sources'] if r['odd']==mode)]
    assert admitted==result['admitted_modes'] and len(result['actual'])==4*len(admitted)
    with ThreadPoolExecutor(max_workers=4) as pool:proofs=list(pool.map(proof,[r for r in result['actual'] if r['status']=='UNSAT_UNCERTIFIED']))
    out=dict(passed=all(p['status']=='CHECKED_UNSAT' for p in proofs),tiny_circuit_cases=tiny(),recipe_controls=recipe(),proofs=proofs,admitted_modes=admitted,
             hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [HERE/'check.py',HERE/'result.json',HERE/'inputs.json',HP,prior.CHECKER]})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
