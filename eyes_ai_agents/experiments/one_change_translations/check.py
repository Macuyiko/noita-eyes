import hashlib,itertools,json,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def options(trace):
    positions=collections.defaultdict(list)
    for j,pair in enumerate(trace):positions[tuple(pair)].append(j)
    forbidden={r for indices in positions.values() for r in range(min(indices)+1,max(indices)+1)}
    return [0]+[r for r in range(1,len(trace)) if r not in forbidden]

def equations(traces,cuts,n):
    rows=[];group=n
    for trace,cut in zip(traces,cuts):
        first=group;second=group+1 if cut else group;group+=2 if cut else 1
        for j,(a,b) in enumerate(trace):
            row=collections.Counter({b:1});row[a]-=1;row[second if cut and j>=cut else first]-=1
            rows.append({k:v%n for k,v in row.items() if v%n})
    return rows

def subtract(row,basis,scale,p):
    for k,v in basis.items():
        new=(row.get(k,0)-scale*v)%p
        if new:row[k]=new
        else:row.pop(k,None)

def basis(rows,p):
    out={}
    for i,original in enumerate(rows):
        row=dict(original);certificate={i:1}
        while row and min(row) in out:
            pivot=min(row);scale=row[pivot];b,c=out[pivot]
            subtract(row,b,scale,p);subtract(certificate,c,scale,p)
        if row:
            scale=pow(row[min(row)],-1,p)
            out[min(row)]=({k:v*scale%p for k,v in row.items()},{k:v*scale%p for k,v in certificate.items()})
    return out

def force(pair,rows,p):
    b=basis(rows,p);a,z=pair;row={a:1,z:p-1};cert={}
    while row and min(row) in b:
        pivot=min(row);scale=row[pivot];v,c=b[pivot];subtract(row,v,scale,p)
        for i,x in c.items():cert[i]=(cert.get(i,0)+scale*x)%p
    return None if row else {i:v for i,v in cert.items() if v}

def verify(cert,rows,pair,p):
    total=collections.Counter()
    for i,scale in cert.items():
        for col,value in rows[i].items():total[col]=(total[col]+scale*value)%p
    got={k:v for k,v in total.items() if v}
    assert got=={pair[0]:1,pair[1]:p-1}

def oracle(traces,cuts,n):
    for q in itertools.permutations(range(n)):
        ok=True
        for trace,cut in zip(traces,cuts):
            parts=[trace] if cut==0 else [trace[:cut],trace[cut:]]
            if any(len({(q[b]-q[a])%n for a,b in part})>1 for part in parts):ok=False;break
        if ok:return True
    return False

def main():
    r=json.loads((HERE/'result.json').read_text(encoding='utf-8'))
    assert r['corpus_sha256']==sha(ROOT/'data/corpus.json') and r['producer_sha256']==sha(HERE/'run.py') and r['plan_sha256']==sha(HERE/'PLAN.md')
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'));raw=corpus['full'];assert sum(map(len,raw.values()))==1036
    specs=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]];assert r['specs']==specs
    traces=[[[raw[a][s+j],raw[b][t+j]] for j in range(L)] for a,s,b,t,L in specs];assert traces==r['traces']
    opts=[options(t) for t in traces];assert opts==r['cut_options'] and r['complete']
    assert [case['cuts'] for case in r['cases']]==list(map(list,itertools.product(*opts)))
    assert r['status_counts']=={'REJECT_FORCED_COLLISION':len(r['cases'])}
    proofs=[]
    for case in r['cases']:
        assert case['status']=='REJECT_FORCED_COLLISION'
        rows=equations(traces,case['cuts'],83);pair=case['pair'];assert pair[0]!=pair[1]
        cert=force(pair,rows,83);assert cert is not None;verify(cert,rows,pair,83)
        proofs.append({'cuts':case['cuts'],'pair':pair,'row_coefficients':cert})
    for tiny in r['tiny']:
        assert [x['cuts'] for x in tiny['cases']]==list(map(list,itertools.product(*(options(t) for t in tiny['traces']))))
        for case in tiny['cases']:
            rows=equations(tiny['traces'],case['cuts'],5);sat=oracle(tiny['traces'],case['cuts'],5);assert sat==case['brute_sat']
            d=case['decision']
            if d['status']=='REJECT_FORCED_COLLISION':
                cert=force(d['pair'],rows,5);assert cert is not None and not sat;verify(cert,rows,d['pair'],5)
            else:
                assert d['status']=='UNKNOWN'
                assert all(force([a,b],rows,5) is None for a in range(5) for b in range(a+1,5))
    for known in r['known']:
        q=known['q'];assert sorted(q)==list(range(83)) and digest(q)==known['key_sha256']
        for trace,cut in zip(known['traces'],known['cuts']):
            assert cut in options(trace)
            diffs=[(q[b]-q[a])%83 for a,b in trace]
            assert len(set(diffs[:cut]))==len(set(diffs[cut:]))==1 and diffs[cut-1]!=diffs[cut]
    assert len(r['controls'])==16
    for control in r['controls']:
        assert control['status_counts']=={'REJECT_FORCED_COLLISION':len(proofs)}
        key=control['key'];assert sorted(key)==list(range(83)) and digest(key)==control['key_sha256']
        renamed={name:[key[v] for v in row] for name,row in raw.items()}
        mapped=[[[renamed[a][s+j],renamed[b][t+j]] for j in range(L)] for a,s,b,t,L in specs]
        assert [options(t) for t in mapped]==opts
        for proof in proofs:
            rows=equations(mapped,proof['cuts'],83);pair=[key[x] for x in proof['pair']]
            verify(proof['row_coefficients'],rows,pair,83)
    (HERE/'proofs.json').write_text(json.dumps(proofs,indent=2)+'\n',encoding='utf-8')
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'proofs_sha256':sha(HERE/'proofs.json'),'checker_sha256':sha(Path(__file__)),
             'actual_cases':len(proofs),'transported_control_cases':16*len(proofs),'scope':'Independent full q+offset sparse equations and exact modular row-combination certificates, tiny bruteq, suppliedq and global transports. No plaintext identity established.'}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
if __name__=='__main__':main()
