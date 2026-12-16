from pathlib import Path
import json,hashlib,random,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_irregular_bdd'))
from extension import counts
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return {r[0]:r[1:] for line in (HERE/name).read_text().splitlines() if (r:=list(map(int,line.split())))}
def literal(row,H,q):
    positions={(q+41)%83}
    for c in row[2:]:
        nxt=set()
        for p in positions:
            for head in H:
                if (head==p)!=(c==66):continue
                j=(head+33)%83;nxt.add(((j if p==head else head if p==j else p)+8)%83)
        positions=nxt
    return bool(positions)
def backwards(row,H):
    viable=set(range(83))
    for c in reversed(row[1:]):
        if c==66:viable={p for p in H if (p+41)%83 in viable}
        else:viable={p for p in range(83) if (p+8)%83 in viable or ((p-33)%83 in H and (p-25)%83 in viable)}
    return viable
def main():
    c=json.loads((ROOT/'data/corpus.json').read_text());rows=[c['full'][k] for k in c['names']]
    pl=json.loads((HERE/'plant.json').read_text());H=set(pl['mask'])
    for row,w in zip(pl['rows'],pl['words']):
        deck=pl['key'].copy();out=[]
        for h in w:
            out.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        assert out==row and set(w)<=H and w[1]==pl['q']
        assert pl['q'] in backwards(row,H)
    assert read('width40.txt')[3][:4]==[247,9880,93,62]
    assert read('full40.txt')[3][:3]==[247,9880,93]
    files=['width37.txt','full37.txt','plant37.txt']
    stats={}
    for f in files:
        x=read(f)
        for odd,(s,total,*_) in x.items():
            assert s*83==counts(83,37)[(83-odd)//2] and total==s*37
        stats[f]=list(map(sum,zip(*x.values())))
    # A literal physical enumerator also checks both directions for sample
    # actual and planted rows on independently constructed size37 masks.
    rng=random.Random(102101)
    for i in range(24):
        excess=[0]*37
        for _ in range(9):excess[rng.randrange(37)]+=1
        p=0;mask=set()
        for e in excess:mask.add(p);p=(p+41*(2+e))%83
        q=rng.choice(sorted(mask));row=(rows if i%2 else pl['rows'])[i%9]
        assert literal(row,mask,q)==(q in backwards(row,mask))
    a=dict(stats=stats,corpus_sha256=sha(ROOT/'data/corpus.json'),planted_key_sha256=hashlib.sha256(bytes(pl['key'])).hexdigest(),coordinates='zero-based, header-inclusive, half-open',hashes={f:sha(HERE/f) for f in [*files,'width40.txt','full40.txt','scan.cpp','full.cpp','prepare.py','check.py','plant.json','plant.hits','actual.hits']})
    (HERE/'result.json').write_text(json.dumps(a,indent=2));print(stats)
    n,total,bad,_,dead,_=stats['full37.txt']
    msg=f'All {n:,} size-37 read layouts survive up to rotation. Of {total:,} layout/second-head choices, {bad:,} fail the full nine-panel one-card test. First return alone rejects {stats["width37.txt"][2]:,}.'
    (HERE/'RESULTS.md').write_text('# Exact size-37 one-card screen\n\n'+msg+'\n\nThe mechanism has 83 cards, swap offset 33, right rotation 8, an arbitrary common starting deck and ordinary first inputs. Its 37 allowed positions prohibit doubles for every possible input. Distinct first symbols and the common second output force one shared second head. All 1036 previously exposed corpus cells are included. Each panel projects all other labels to a wildcard; different labels and panels may make inconsistent choices. No plaintext equalities or held-out predictions.\n\nEach chart is represented once as a rotation class of 37 cyclic step-41 gaps of minimum 2 totalling 83. The enumeration uses fixed-sum necklaces. The first-return dynamic program tracks the number of passive touches; the separate full-panel program works backwards in physical slots. The 40-position maximal census reproduces the previous 93 exceptions. The group totals also match independent odd-gap combinatorial counts. The full-length planted source retains its key and second head. Its other inputs are randomized, so differences in survival rates are descriptive. Counts by odd-gap stratum and file hashes are in result.json and the raw tables.\n')
    sys.path.insert(0,str(ROOT/'experiments/suffix_ring_tempering'))
    from register import register
    register('N1020',['N1021','Exact full-panel marked-card census over all size37 universally no-double charts','OBSERVED',msg+' ResultSHA256='+sha(HERE/'result.json'),'experiments/naugam_symbolic37/RESULTS.md','One-card reachability cannot eliminate a whole size37 shape here; this is a narrowing of conditional positions only.'],HERE,'result.json')
if __name__=='__main__':main()
