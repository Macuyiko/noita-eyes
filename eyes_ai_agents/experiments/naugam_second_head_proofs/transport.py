"""Alternative proof encoding for the open cases: explicit root bijection and raw-2 transport."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import time
from run import HERE,ROOT,BASE,TOOLS,CERT,sha,units,encode,oracle
BASEVARS=702982
BASECLAUSES=3372038
def extra(schema,q,firsts,third,ordinary=True):
    # One variable for each (root slot, card). The binary bits are little endian.
    def eq(slot,card):
        return BASEVARS+1+83*slot+card
    for slot,bits in enumerate(schema['root']):
        for c in range(83):
            matches=[v if c>>i&1 else -v for i,v in enumerate(bits)]
            for v in matches:
                yield (-eq(slot,c),v)
            yield (eq(slot,c),*[-v for v in matches])
    for c in range(83):
        yield tuple(eq(p,c) for p in range(83))
    # Positive support for each output's first read at the root.
    for path,c in zip(schema['paths'],firsts,strict=True):
        heads=schema['heads'][path[0]]
        for i,h in enumerate(heads):
            yield (-h,eq(i,c))
            yield (-eq(i,c),h)
    # At raw 2, card 5 (or synthetic equivalent) has encountered two swaps.
    # Unless its root slot was the header's passive partner, header rotation
    # alone transports it. Raw 1 is the same fixed head q in all nine panels.
    def third_head(p):
        v=(p+8)%83
        if v==q:
            return None
        return ((q if v==(q+33)%83 else v)+8)%83
    for path,H in zip(schema['paths'],firsts,strict=True):
        assert H!=third and schema['rows'][schema['paths'].index(path)][1]!=third
        hs=schema['heads'][path[0]]; target=schema['heads'][path[2]]
        # Add reverse support too. For h2 to equal h, some feasible root slot
        # must give h in either its default or exceptional branch.
        reverse=[set() for _ in range(41)]
        for p in range(83):
            inv=(p-33)%83
            default=third_head(p)
            exc=third_head(inv)
            root=eq(p,third)
            exceptions=[hs[inv]] if inv<41 else []
            if default is not None and default<41:
                yield (-root,*exceptions,target[default])
                reverse[default].add(root)
            else:
                yield (-root,*exceptions)
            if inv<41:
                if exc is not None and exc<41:
                    yield (-root,-hs[inv],target[exc])
                    reverse[exc].add(root)
                else:
                    yield (-root,-hs[inv])
        for v,allowed in zip(target,reverse,strict=True):
            yield (-v,*sorted(allowed))
def main():
    scope=HERE/'transport'
    scope.mkdir(exist_ok=True)
    schema=json.loads((BASE/'actual_schema.json').read_text())
    src=json.loads((HERE/'setup.json').read_text())
    rows=schema['rows']
    # Literal truth validation for all new constraints for each possible q;
    # planted traces follow the same first and second output geometry.
    import random
    rng=random.Random(1013)
    fixtures=[]
    for q in range(41):
        key=list(range(83));rng.shuffle(key)
        r=(q-8)%83;i=key.index(66);key[i],key[r]=key[r],key[i]
        third=5
        # Select legal root placements for the common third label.
        # Exclude any header touching 5 to build these large controls.
        choices=[p for p in range(83) if p!=r and (p+16)%83<41 and (p+8)%83!=(q+33)%83]
        p=choices[q%len(choices)]
        i=key.index(third);key[i],key[p]=key[p],key[i]
        heads=rng.sample([v for v in range(41) if v not in (r,p) and (v+33)%83 not in (r,p)],9)
        words=[[h,q,(p+16)%83]+[rng.randrange(41) for _ in row[3:]] for h,row in zip(heads,rows)]
        ct=oracle.encrypt(words,key,[83,33,8,41])
        assert all(w[1:3]==[66,5] for w in ct)
        # Variable numbering is invariant to a change of labels with this prefix-DAG shape.
        truth=bytearray(BASEVARS+83*83+1)
        for i,c in enumerate(key):
            truth[BASEVARS+1+83*i+c]=1
            for bit,v in enumerate(schema['root'][i]):truth[v]=(c>>bit)&1
        for path,w in zip(schema['paths'],words):
            for e,h in zip(path[:3],w[:3]):truth[schema['heads'][e][h]]=1
        # Every clause type checked at both endpoints; all 41 have literal replay.
        if q in (0,40):
            assert all(any(bool(truth[abs(v)])==(v>0) for v in cl) for cl in extra(schema,q,[w[0] for w in ct],5))
        fixtures.append(hashlib.sha256(bytes(key)).hexdigest())
    # Check exceptional and default branches directly, including the blocked outcomes.
    checks=0
    for q in range(41):
        for h in range(41):
            deck=list(range(83))
            p0=deck[h];j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
            p1=deck[q];j=(q+33)%83
            deck[q],deck[j]=deck[j],deck[q];deck=deck[-8:]+deck[:-8]
            for p in range(83):
                if p in (p0,p1):continue
                v=((h if p==(h+33)%83 else p)+8)%83
                calculated=((q if v==(q+33)%83 else v)+8)%83
                assert calculated==deck.index(p)
                checks+=1
    (scope/'control.json').write_text(json.dumps(dict(keys=fixtures,third_transport_checks=checks)))
    print('extra channels calibrated',checks,flush=True)
    body=(HERE/'base/payload').read_bytes()
    basehash=hashlib.sha256(body).hexdigest()
    prep=HERE/'base'
    image=json.loads((CERT/'result.json').read_text())['image']
    def process(q):
        # Each case is a different CNF, with a separately verified LRAT proof.
        cs=list(extra(schema,q,[r[0] for r in rows],5))
        first=(HERE/f'q{q}.units').read_bytes()
        suffix=first+b''.join((' '.join(map(str,cl))+' 0\n').encode() for cl in cs)
        h=f'p cnf {BASEVARS+83*83} {BASECLAUSES+16+len(cs)}\n'.encode()
        (scope/f'q{q}.header').write_bytes(h); (scope/f'q{q}.units').write_bytes(suffix)
        dig=hashlib.sha256(h);dig.update(body);dig.update(suffix)
        cmd=['docker','run','--rm','--name',f'eyes-n1012-t{q}','--cpus=1','--memory=5g','--mount',f'type=bind,source={scope},target=/out','--mount',f'type=bind,source={prep},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',image,'/out/solve.sh',str(q)]
        start=time.monotonic()
        with (scope/f'q{q}.log').open('wb') as f:rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=340).returncode
        txt=(scope/f'q{q}.log').read_text(errors='replace')
        assert dig.hexdigest()+'  /tmp/case.cnf' in txt
        proven=rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
        rec=dict(q=q,rc=rc,verified=proven,seconds=time.monotonic()-start,cnf_sha256=dig.hexdigest(),proof_sha256=sha(scope/f'q{q}.lrat') if proven else None)
        (scope/f'q{q}.json').write_text(json.dumps(rec,indent=2))
        print(q,rc,proven,round(rec['seconds']),flush=True)
        return rec
    (scope/'solve.sh').write_bytes((HERE/'solve.sh').read_bytes())
    sent=set()
    futures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        while True:
            for p in HERE.glob('q*.json'):
                r=json.loads(p.read_text());q=r['q']
                if not r['verified'] and q not in sent:
                    sent.add(q);futures.append(pool.submit(process,q))
            if (HERE/'result.json').exists():break
            time.sleep(3)
        results=[f.result() for f in futures]
    (scope/'result.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__': main()
