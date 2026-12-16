"""Reconstruct all added clauses via inverse slot tracing; check exported proof receipts."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT/'experiments/naugam_second_head_proofs'
BASE=ROOT/'experiments/naugam_eyes_included'
def load(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def origin(slot,inputs):
    for h in reversed(inputs):
        a=(slot-8)%83
        j=(h+33)%83
        slot=h if a==j else j if a==h else a
    return slot
def gate(root,p,h):
    before=(h,22)
    if h in (14,p) or origin(22,(h,))!=14:return None
    legal=[t for t in range(39) if origin(t,before)==p]
    assert len(legal)<=1
    return legal[0] if legal else None
def verify_channels(schema,rows,p):
    base=(PARENT/'window39/q22.units').read_bytes()
    data=(HERE/f'q{p}.units').read_bytes()
    assert data.startswith(base)
    clauses=[tuple(map(int,line.split())) for line in data[len(base):].splitlines()]
    assert all(cl[-1]==0 for cl in clauses)
    stream=iter([cl[:-1] for cl in clauses])
    assert list(next(stream)[0] for _ in range(7))==[(v if (5>>i)&1 else -v) for i,v in enumerate(schema['root'][p])]
    def eq(c,z):return 702983+(0 if c==48 else 83)+z
    for c in (48,49):
        assert next(stream)==tuple(eq(c,z) for z in range(83))
        for z,bits in enumerate(schema['root']):
            lits=[v if (c>>i)&1 else -v for i,v in enumerate(bits)]
            assert [next(stream) for _ in range(8)]==[(-eq(c,z),v) for v in lits]+[(eq(c,z),*[-v for v in lits])]
    typed=set()
    for path,row in zip(schema['paths'],rows):
        hs=[schema['heads'][e] for e in path[:4]]
        option=[set() for _ in range(39)]
        for h in range(39):
            t=gate(schema['root'],p,h)
            if t is None:
                assert next(stream)==(-hs[0][h],)
                continue
            typed.add(t)
            assert next(stream)==(-hs[0][h],hs[2][t])
            for v in range(39):
                z=origin(v,(h,22,t))
                assert next(stream)==(-hs[0][h],-hs[3][v],eq(row[3],z))
                option[v].add(z)
        for v,slots in enumerate(option):
            assert next(stream)==(-hs[3][v],*[eq(row[3],z) for z in sorted(slots)])
    assert next(stream,None) is None
    return len(clauses),sorted(typed)
def main():
    meta=load(BASE/'actual_schema.json')
    corpus=load(ROOT/'data/corpus.json')
    rows=[corpus['full'][n] for n in corpus['names']]
    assert rows==meta['rows']
    frozen=load(PARENT/'final.json')
    results=load(HERE/'result.json')
    positions=frozen['width39_remaining_root5']
    assert [r['root5'] for r in results]==positions
    body=(PARENT/'base/payload').read_bytes()
    opens={};proofs={};slices=[]
    for r in results:
        p=r['root5']
        count,third=verify_channels(meta,rows,p)
        assert len(third)==1
        header=(HERE/f'q{p}.header').read_bytes()
        assert header==f'p cnf 703148 {3372038+16+2072+count}\n'.encode()
        dig=hashlib.sha256(header);dig.update(body);dig.update((HERE/f'q{p}.units').read_bytes())
        assert dig.hexdigest()==r['cnf_sha256']
        if r['verified']:
            assert r['rc']==20 and sha(HERE/f'q{p}.lrat')==r['proof_sha256']
            log=(HERE/f'q{p}.log').read_text()
            assert log.count('s VERIFIED')==2 and 'verify_exit 20' in log
            proofs[p]=r['proof_sha256']
        else:
            assert r['rc']==124
            opens[p]=third[0]
        slices.append(count)
    out=dict(open_root_to_third=opens,proofs=proofs,clauses_per_slice=slices,hashes={str(f.relative_to(ROOT)):sha(f) for f in [ROOT/'data/corpus.json',PARENT/'final.json',HERE/'controls.json',HERE/'result.json',HERE/'run.py',Path(__file__)]})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2))
    print(len(proofs),'verified; unresolved',opens,flush=True)
if __name__=='__main__':main()
