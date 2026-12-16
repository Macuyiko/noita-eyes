"""Narrow-window refutations selected by translations of the 41-window proof certificates."""
import concurrent.futures
import hashlib,json,subprocess,time
from run import HERE,ROOT,BASE,TOOLS,CERT,sha,units
import sys
K=int(sys.argv[1]) if len(sys.argv)>1 else 39
assert K in (39,40)
def main():
    folder=HERE/f'window{K}'
    folder.mkdir(exist_ok=True)
    schema=json.loads((BASE/'actual_schema.json').read_text())
    refs={}
    for place in [HERE,HERE/'transport']:
        for f in place.glob('q*.json'):
            rec=json.loads(f.read_text())
            q=rec['q']
            if rec['verified']:
                assert rec['proof_sha256']==sha(place/f'q{q}.lrat')
                refs[q]=str(f.relative_to(HERE))
    qs=[q for q in range(K) if all(q+s not in refs for s in range(42-K))]
    (folder/'plan.json').write_text(json.dumps(dict(K=K,wider_certificates=refs,candidates=qs),indent=2))
    print('normalized candidates',qs,flush=True)
    image=json.loads((CERT/'result.json').read_text())['image']
    prep=HERE/'base'
    body=(prep/'payload').read_bytes()
    (folder/'solve.sh').write_bytes((HERE/'solve.sh').read_bytes())
    excluded=[-v for heads in schema['heads'] for v in heads[K:]]
    assert len(excluded)==(41-K)*1036
    def solve(q):
        unit=units(schema,q)+excluded
        h=f'p cnf 702982 {3372038+len(unit)}\n'.encode()
        trail=''.join(f'{v} 0\n' for v in unit).encode()
        (folder/f'q{q}.header').write_bytes(h);(folder/f'q{q}.units').write_bytes(trail)
        dig=hashlib.sha256(h);dig.update(body);dig.update(trail)
        cmd=['docker','run','--rm','--cpus=1','--memory=5g','--name',f'eyes-n1012-k{K}q{q}','--mount',f'type=bind,source={folder},target=/out','--mount',f'type=bind,source={prep},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',image,'/out/solve.sh',str(q)]
        start=time.monotonic()
        with (folder/f'q{q}.log').open('wb') as log:
            rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=340).returncode
        txt=(folder/f'q{q}.log').read_text(errors='replace')
        assert dig.hexdigest()+'  /tmp/case.cnf' in txt
        passed=rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
        rec=dict(q=q,rc=rc,verified=passed,seconds=time.monotonic()-start,cnf_sha256=dig.hexdigest(),proof_sha256=sha(folder/f'q{q}.lrat') if passed else None)
        (folder/f'q{q}.json').write_text(json.dumps(rec,indent=2))
        print(K,q,rc,passed,flush=True)
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        outcomes=list(pool.map(solve,qs))
    (folder/'result.json').write_text(json.dumps(outcomes,indent=2))
if __name__=='__main__':main()

