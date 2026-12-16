"""Full width-39, known raw-1 head and root-5 slot, with exact raw-3 root channels."""
import concurrent.futures
import hashlib,json,random,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT/'experiments/naugam_second_head_proofs'
BASE=ROOT/'experiments/naugam_eyes_included'
TOOLS=ROOT/'experiments/three_slot_lrat'
IMAGE=json.loads((ROOT/'experiments/naugam_checked_included/result.json').read_text())['image']
K,Q=39,22

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def step(state,h):
    d=state.copy();j=(h+33)%83
    d[j],d[h]=d[h],d[j]
    return d[-8:]+d[:-8]
def entry(p,h):
    s=list(range(83))
    if h in (p,14):return None
    s=step(s,h)
    if s[Q]!=14:return None
    s=step(s,Q)
    t=s.index(p)
    if t>=K:return None
    return t,step(s,t)

def add(schema,p,rows):
    codes=sorted({r[3] for r in rows})
    def eq(c,slot):return schema['variables']+1+83*codes.index(c)+slot
    for bit,v in enumerate(schema['root'][p]):
        yield (v if (5>>bit)&1 else -v,)
    for c in codes:
        yield tuple(eq(c,slot) for slot in range(83))
        for slot,bits in enumerate(schema['root']):
            literals=[v if (c>>i)&1 else -v for i,v in enumerate(bits)]
            for v in literals:yield (-eq(c,slot),v)
            yield (eq(c,slot),*[-v for v in literals])
    for path,row in zip(schema['paths'],rows,strict=True):
        c=row[3]
        h0=schema['heads'][path[0]];h2=schema['heads'][path[2]];h3=schema['heads'][path[3]]
        futures=[set() for _ in range(K)]
        for head in range(K):
            result=entry(p,head)
            if result is None:
                yield (-h0[head],)
                continue
            third,slots=result
            yield (-h0[head],h2[third])
            # Matching a fourth read implies the exact slot of its label at the root.
            for u,j in enumerate(slots[:K]):
                yield (-h0[head],-h3[u],eq(c,j))
                futures[u].add(j)
        # Also channel each possible fourth head to the union over all header choices.
        for u,starts in enumerate(futures):
            yield (-h3[u],*[eq(c,j) for j in sorted(starts)])

def main():
    meta=json.loads((BASE/'actual_schema.json').read_text())
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rows=[data['full'][n] for n in data['names']]
    assert rows==meta['rows'] and sum(map(len,rows))==1036 and sha(BASE/'actual.cnf')==meta['cnf_sha256']
    parent=json.loads((PARENT/'final.json').read_text())
    positions=parent['width39_remaining_root5']
    assert parent['widths']['39']==[Q] and len(positions)==20
    body=(PARENT/'base/payload').read_bytes()
    prev=PARENT/'window39'
    header=(prev/f'q{Q}.header').read_bytes()
    prefix=(prev/f'q{Q}.units').read_bytes()
    assert hashlib.sha256(header+body+prefix).hexdigest()==json.loads((prev/f'q{Q}.json').read_text())['cnf_sha256']
    # Exercise every case with a real 83-card permutation and 1036 victim-free planted outputs.
    rng=random.Random(1013);fixtures=[]
    for p in positions:
        key=list(range(83));rng.shuffle(key)
        for pos,c in [(14,66),(p,5)]:
            j=key.index(c);key[j],key[pos]=key[pos],key[j]
        valid=[h for h in range(K) if entry(p,h)]
        first=rng.sample(valid,9);targets=[];words=[]
        for h,row in zip(first,rows):
            t,_=entry(p,h)
            word=[h,Q,t]+[rng.randrange(K) for _ in row[3:]]
            d=key.copy();out=[]
            for v in word:
                out.append(d[v]);d=step(d,v)
            assert out[1:3]==[66,5]
            words.append(word);targets.append(out)
        codes=sorted({r[3] for r in targets})
        truth=bytearray(meta['variables']+len(codes)*83+1)
        for i,c in enumerate(key):
            for j,v in enumerate(meta['root'][i]):truth[v]=(c>>j)&1
            if c in codes:truth[meta['variables']+1+83*codes.index(c)+i]=1
        for path,w in zip(meta['paths'],words):
            for edge,v in zip(path[:4],w[:4]):truth[meta['heads'][edge][v]]=1
        assert all(any(bool(truth[abs(v)])==(v>0) for v in clause) for clause in add(meta,p,targets))
        fixtures.append(dict(root5=p,key_sha256=hashlib.sha256(bytes(key)).hexdigest(),rows_sha256=hashlib.sha256(bytes(sum(targets,[]))).hexdigest()))
    (HERE/'controls.json').write_text(json.dumps(fixtures,indent=2))
    print('20 full length planted cases pass',flush=True)
    (HERE/'solve.sh').write_bytes((PARENT/'solve.sh').read_bytes())
    def solve(p):
        cs=list(add(meta,p,rows))
        suffix=prefix+b''.join((' '.join(map(str,c))+' 0\n').encode() for c in cs)
        head=f'p cnf {meta["variables"]+2*83} {int(header.split()[3])+len(cs)}\n'.encode()
        (HERE/f'q{p}.units').write_bytes(suffix);(HERE/f'q{p}.header').write_bytes(head)
        dig=hashlib.sha256(head);dig.update(body);dig.update(suffix)
        cmd=['docker','run','--rm','--cpus=1','--memory=5g','--name',f'eyes-n1013-p{p}','--mount',f'type=bind,source={HERE},target=/out','--mount',f'type=bind,source={PARENT/"base"},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',IMAGE,'/out/solve.sh',str(p)]
        start=time.monotonic()
        with (HERE/f'q{p}.log').open('wb') as log:
            rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=340).returncode
        txt=(HERE/f'q{p}.log').read_text(errors='replace')
        assert dig.hexdigest()+'  /tmp/case.cnf' in txt
        verified=rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
        rec=dict(root5=p,rc=rc,verified=verified,seconds=time.monotonic()-start,cnf_sha256=dig.hexdigest(),proof_sha256=sha(HERE/f'q{p}.lrat') if verified else None)
        (HERE/f'q{p}.json').write_text(json.dumps(rec,indent=2));print(p,rc,verified,flush=True)
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        rec=list(pool.map(solve,positions))
    (HERE/'result.json').write_text(json.dumps(rec,indent=2))
if __name__=='__main__':main()
