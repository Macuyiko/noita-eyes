"""Validate empty-domain exclusions using position-indexed label sets and literal swaps."""
from run import HERE, ROOT, shapes, plant, N, ALL
import hashlib,json
from functools import lru_cache
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def suffix_labels(row,H):
    nxt=[ALL]*N
    for c in reversed(row[2:]):
        bit=1<<c;other=ALL^bit
        prev=[]
        for p in range(N):
            # A different input can always leave this card unswapped.
            possible=nxt[(p+8)%N]
            h=(p-33)%N
            if H>>h&1:possible|=nxt[(h+8)%N]
            possible&=other
            if H>>p&1:possible|=bit&nxt[(p+41)%N]
            prev.append(possible)
        nxt=prev
    return nxt
def validate(rows,H,q,tails):
    common=rows[0][1]
    def after(r):
        p=(r+8)%83
        j=(q+33)%83
        return (((j if p==q else q if p==j else p)+8)%83, (1<<common) if p==q else ALL^(1<<common))
    m=[after(r) for r in range(83)]
    support=0
    for r in range(N):
        # No first-panel passive exception yet, or exactly one used.
        clean=ALL;used=0
        for row,tail in zip(rows,tails):
            a=1<<row[0]
            def ok(u):
                pos,bits=m[u];return tail[pos]&bits
            normal=(ok(r)&~a)|((ok((r+33)%83)&a) if H>>r&1 else 0)
            h=(r-33)%83
            special=(ok(h)&~a) if H>>h&1 else 0
            clean,used=clean&normal,(used&normal)|(clean&special)
        support|=clean|used
    return support
def main():
    data=json.loads((ROOT/'data/corpus.json').read_text());real=[data['full'][n] for n in data['names']]
    plantfile=json.loads((HERE/'plant.json').read_text())
    shapeset=dict(shapes());sig=tuple(plantfile['plant_shape']);source,key,q=plant(shapeset[sig],list(map(len,real)))
    assert hashlib.sha256(bytes(key)).hexdigest()==plantfile['key_sha256']
    audit={}
    for name,rows in [('actual',real),('plant',source)]:
        rec=json.loads((HERE/(name+'.json')).read_text())
        assert rec['rows_sha256']==hashlib.sha256(bytes(sum(rows,[]))).hexdigest()
        assert {tuple(x['shape']) for x in rec['results']}==set(shapeset)
        exclusions=[];passed=0
        for s in rec['results']:
            H=shapeset[tuple(s['shape'])]
            remaining=set(s['surviving_second'])
            assert all(H>>h&1 for h in remaining)
            failed=[h for h in range(N) if H>>h&1 and h not in remaining]
            assert len(failed)==s['empty_domain']
            if failed:
                tails=[suffix_labels(row,H) for row in rows]
                for h in failed:
                    missing=ALL^validate(rows,H,h,tails)
                    assert missing
                    exclusions.append([s['shape'],h,(missing&-missing).bit_length()-1])
            passed+=bool(remaining)
        audit[name]=dict(shapes_retained=passed,empty_domain_certificates=exclusions,surviving_cases=9880-len(exclusions),input_sha256=digest(HERE/(name+'.json')))
    audit['hashes']={p.name:digest(p) for p in [ROOT/'data/corpus.json',HERE/'run.py',HERE/'check.py']}
    (HERE/'audit.json').write_text(json.dumps(audit,separators=(',',':')))
    print({k:(v['shapes_retained'],v['surviving_cases']) for k,v in audit.items() if k!='hashes'})
if __name__=='__main__':main()
