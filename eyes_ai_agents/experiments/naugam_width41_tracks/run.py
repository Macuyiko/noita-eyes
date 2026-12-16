"""Trace two marked cards and link viable positions to the physical slot circuit."""
import concurrent.futures,hashlib,json,random,subprocess,time
from pathlib import Path
from functools import lru_cache
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_eyes_included'
PREV=ROOT/'experiments/naugam_second_head_proofs'
TOOLS=ROOT/'experiments/three_slot_lrat'
IMAGE=json.loads((ROOT/'experiments/naugam_checked_included/result.json').read_text())['image']
K=41
def load(f):return json.loads(f.read_text())
def sha(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
@lru_cache(maxsize=None)
def successors(p,hit,H):
    if hit:return ((p,(p+41)%83),) if p in H else ()
    j=(p-33)%83
    result=[]
    if j in H:result.append((j,(j+8)%83))
    if any(h!=p and h!=j for h in H):result.append((None,(p+8)%83))
    return tuple(result)
def slices(row,c,initial,dom):
    f=[set(initial)]
    for i,g in enumerate(row):
        f.append({u for p in f[-1] for _,u in successors(p,c==g,dom[i])})
    for t in reversed(range(len(row))):
        f[t]={p for p in f[t] if any(u in f[t+1] for _,u in successors(p,row[t]==c,dom[t]))}
    return f
def roots5(q):
    result=set()
    for p in range(83):
        v=(p+8)%83
        if v==q:continue
        if ((q if v==(q+33)%83 else v)+8)%83<K:result.add(p)
    return result
def generate(meta,q,rows,write,source=None):
    serial=meta['variables']
    checked=0
    for panel,(path,row) in enumerate(zip(meta['paths'],rows)):
        dom=[tuple(range(K))]*len(row);dom[1]=(q,)
        for label,initial in [(66,{(q-8)%83}),(5,roots5(q))]:
            layers=slices(row,label,initial,dom)
            xs=[]
            for t,positions in enumerate(layers):
                e=0 if t==0 else path[t-1]+1
                assert t==0 or meta['edges'][path[t-1]][2]==e
                board=meta['states'][e]
                ptr={}
                for p in range(83):
                    bits=board[p]
                    signed=tuple(v if (label>>i)&1 else -v for i,v in enumerate(bits))
                    if p not in positions:
                        write(tuple(-v for v in signed))
                    else:
                        serial+=1;ptr[p]=serial
                        if source is not None:source[0][serial]=source[1][panel][t][p]==label
                        for v in signed:write((-serial,v))
                        write((serial,*[-v for v in signed]))
                xs.append(ptr)
                write(tuple(ptr.values()))
            for t,(e,g) in enumerate(zip(path,row)):
                hs=meta['heads'][e]
                for p,x in xs[t].items():
                    if g==label:
                        write((-x,hs[p]))
                        write((-hs[p],x))
                    elif p in dom[t]:write((-x,-hs[p]))
                    passive=(p-33)%83
                    for h,u in successors(p,g==label,dom[t]):
                        guard=() if g==label else ((hs[passive],) if h is None and passive in dom[t] else (-hs[h],) if h is not None else ())
                        write((-x,*guard,*((xs[t+1][u],) if u in xs[t+1] else ())))
    return serial
def control(meta,q):
    import sys
    sys.path.insert(0,str(BASE))
    import encode
    rng=random.Random(10140+q);key=list(range(83));rng.shuffle(key)
    a=(q-8)%83;b=min(roots5(q)-{a})
    for pos,c in [(a,66),(b,5)]:
        j=key.index(c);key[j],key[pos]=key[pos],key[j]
    first=rng.sample([h for h in range(41) if h not in (a,b) and (h+33)%83 not in (a,b)],9)
    rows=[];words=[];boards=[]
    for h,row in zip(first,meta['rows']):
        deck=key.copy();saved=[deck.copy()];out=[];word=[]
        for t in range(len(row)):
            v=h if t==0 else q if t==1 else deck.index(5) if t==2 else rng.randrange(41)
            assert v<41
            out.append(deck[v]);word.append(v);j=(v+33)%83;deck[v],deck[j]=deck[j],deck[v];deck=deck[-8:]+deck[:-8];saved.append(deck.copy())
        rows.append(out);words.append(word);boards.append(saved)
    truth=bytearray(encode.values(meta,key,words))+bytearray(83*2*1045+100)
    count=0
    def check(cl):
        nonlocal count
        assert any(bool(truth[abs(v)])==(v>0) for v in cl)
        count+=1
    generate(meta,q,rows,check,(truth,boards))
    return dict(q=q,key_sha256=hashlib.sha256(bytes(key)).hexdigest(),rows_sha256=hashlib.sha256(bytes(sum(rows,[]))).hexdigest(),clauses_checked=count)
def main():
    meta=load(BASE/'actual_schema.json')
    corpus=load(ROOT/'data/corpus.json')
    assert [corpus['full'][n] for n in corpus['names']]==meta['rows'] and sum(map(len,meta['rows']))==1036
    qs=load(PREV/'final.json')['widths']['41']
    assert len(qs)==16
    ctrls=[control(meta,q) for q in [qs[0],qs[-1]]]
    (HERE/'controls.json').write_text(json.dumps(ctrls,indent=2));print('planted controls passed',flush=True)
    script=(PREV/'solve.sh').read_text().replace(' 120 /opt',' 240 /opt')
    (HERE/'solve.sh').write_bytes(script.encode());body=(PREV/'base/payload').read_bytes()
    def solve(q):
        prefix=(PREV/f'q{q}.units').read_bytes()
        with (HERE/f'q{q}.units').open('wb') as f:
            f.write(prefix);count=0
            def write(cl):
                nonlocal count
                f.write((' '.join(map(str,cl))+' 0\n').encode());count+=1
            serial=generate(meta,q,meta['rows'],write)
        head=f'p cnf {serial} {3372054+count}\n'.encode()
        (HERE/f'q{q}.header').write_bytes(head)
        dig=hashlib.sha256(head);dig.update(body);dig.update((HERE/f'q{q}.units').read_bytes())
        cmd=['docker','run','--rm','--cpus=1','--memory=5g','--name',f'eyes-n1014-q{q}','--mount',f'type=bind,source={HERE},target=/out','--mount',f'type=bind,source={PREV/"base"},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',IMAGE,'/out/solve.sh',str(q)]
        start=time.monotonic()
        with (HERE/f'q{q}.log').open('wb') as f:rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=450).returncode
        txt=(HERE/f'q{q}.log').read_text()
        assert dig.hexdigest()+'  /tmp/case.cnf' in txt
        verified=rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
        rec=dict(q=q,rc=rc,verified=verified,seconds=time.monotonic()-start,added_clauses=count,variables=serial,cnf_sha256=dig.hexdigest(),proof_sha256=sha(HERE/f'q{q}.lrat') if verified else None)
        (HERE/f'q{q}.json').write_text(json.dumps(rec,indent=2));print(q,rc,verified,flush=True)
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results=list(pool.map(solve,qs))
    (HERE/'result.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
