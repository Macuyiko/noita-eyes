"""The remaining width-39 branch: partition by the root slot of card 5."""
import concurrent.futures,hashlib,itertools,json,subprocess,time
from check import physical_thirds
from run import HERE,ROOT,BASE,TOOLS,CERT,sha

K=39
Q=22
def main():
    parent=HERE/'window39'
    folder=HERE/'third39'
    folder.mkdir(exist_ok=True)
    meta=json.loads((BASE/'actual_schema.json').read_text())
    assert all(r[1:3]==[66,5] and r[0] not in (66,5) for r in meta['rows'])
    assert len({r[0] for r in meta['rows']})==9
    # Any legal physical branch has at least eight distinct first heads which do
    # not passively touch 5. Its representative common third head must be legal.
    perms=physical_thirds(Q)
    candidates=[]
    for p in range(83):
        ordinary={v for (h,g),v in perms.items() if g==p and h<K and (h+33)%83!=p and v<K}
        if not ordinary:
            continue
        assert len(ordinary)==1
        candidates.append((ordinary.pop(),p))
    candidates.sort()
    # Disjoint buckets of up to four root slots ordered by their ordinary third input.
    groups=[[p for _,p in candidates[i:i+4]] for i in range(0,len(candidates),4)]
    assert len(set(itertools.chain.from_iterable(groups)))==len(candidates)
    header=(parent/f'q{Q}.header').read_bytes()
    original=(parent/f'q{Q}.units').read_bytes()
    base=(HERE/'base/payload').read_bytes()
    image=json.loads((CERT/'result.json').read_text())['image']
    (folder/'solve.sh').write_bytes((HERE/'solve.sh').read_bytes())
    (folder/'plan.json').write_text(json.dumps(groups))
    def solve(item):
        i,group=item
        allowed={v for (h,g),v in perms.items() if h<K and g in group and v<K}
        add=[]
        for p,bits in enumerate(meta['root']):
            if p not in group:
                add.append(tuple(-v if (5>>j)&1 else v for j,v in enumerate(bits)))
        for path in meta['paths']:
            add.extend([(-v,) for h,v in enumerate(meta['heads'][path[2]]) if h<K and h not in allowed])
        suffix=original+b''.join((' '.join(map(str,c))+' 0\n').encode() for c in add)
        head=f'p cnf 702982 {int(header.split()[3])+len(add)}\n'.encode()
        (folder/f'q{i}.units').write_bytes(suffix);(folder/f'q{i}.header').write_bytes(head)
        dig=hashlib.sha256(head);dig.update(base);dig.update(suffix)
        cmd=['docker','run','--rm','--cpus=1','--memory=5g','--name',f'eyes-n1012-third{i}','--mount',f'type=bind,source={folder},target=/out','--mount',f'type=bind,source={HERE/"base"},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',image,'/out/solve.sh',str(i)]
        start=time.monotonic()
        with (folder/f'q{i}.log').open('wb') as log:
            rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=340).returncode
        txt=(folder/f'q{i}.log').read_text(errors='replace')
        assert dig.hexdigest()+'  /tmp/case.cnf' in txt
        passed=rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
        r=dict(i=i,rc=rc,verified=passed,root5=group,third=sorted(allowed),seconds=time.monotonic()-start,cnf_sha256=dig.hexdigest(),proof_sha256=sha(folder/f'q{i}.lrat') if passed else None)
        (folder/f'q{i}.json').write_text(json.dumps(r,indent=2))
        print(i,passed,rc,flush=True)
        return r
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        records=list(pool.map(solve,enumerate(groups)))
    (folder/'result.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':main()

