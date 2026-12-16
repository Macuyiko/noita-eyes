"""Independent bitmask classification and card-location transport oracle."""
import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def evolve(loc,head,d,s):
    n=len(loc);partner=(head+d)%n
    return [((head+d+s)if x==head else(head+s)if x==partner else(x+s))%n for x in loc]

def main():
    result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='PASS'and not result['actual_fit']
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    tinysets=0;tinymoves=0
    for case in result['tiny']:
        n=case['n'];k=n//2;count=0;limit=(1<<n)-1
        for t in range(1,n):
            valid=[mask for mask in range(1<<n)if mask.bit_count()==k and not mask&(((mask<<t)|(mask>>(n-t)))&limit)]
            assert len(valid)==n;count+=len(valid)
            for mask in valid:
                order=[j for j in range(n)if mask>>(j*t%n)&1]
                gaps=[(order[(j+1)%k]-order[j])%n or n for j in range(k)]
                assert gaps.count(3)==1 and gaps.count(2)==k-1
                start=order[(gaps.index(3)+1)%k]*t%n
                a=-pow(2*t,-1,n)%n;f=[(k-1+a*(x-start))%n for x in range(n)]
                assert {f[x]for x in range(n)if mask>>x&1}==set(range(k))
                for d in range(n):
                    s=(t-d)%n
                    for h in range(n):
                        if not mask>>h&1:continue
                        before=list(range(n));after=evolve(before,h,d,s)
                        translated=evolve(f,f[h],a*d%n,a*s%n)
                        assert translated==[f[x]for x in after];tinymoves+=1
        assert count==case['sets'];tinysets+=count
    assert tinymoves==result['tiny_full_move_checks']
    seen=set();steps=0
    for case in result['fixtures']:
        t,r=case['t'],case['r'];assert(t,r)not in seen;seen.add((t,r))
        R=sorted({(r+2*t*j)%83 for j in range(41)});assert len(R)==41 and not set(R)&{(x+t)%83 for x in R}
        a=-pow(2*t,-1,83)%83;f=[(40+a*(x-r))%83 for x in range(83)]
        assert {f[x]for x in R}==set(range(41))
        d=(r+3*t)%83;s=(t-d)%83
        assert(case['d'],case['s'],case['normalized_d'],case['normalized_s'])==(d,s,a*d%83,a*s%83)
        assert (case['normalized_d']+case['normalized_s'])%83==41
        rng=random.Random(864000+83*t+r);key=list(range(83));rng.shuffle(key)
        assert hashlib.sha256(bytes(key)).hexdigest()==case['root_sha256']
        loc=[key.index(c)for c in range(83)];mapped=[f[x]for x in loc];outputs=[]
        for j in range(8):
            h=R[(7*j+r+t)%41];card=loc.index(h)
            assert mapped.index(f[h])==card
            loc=evolve(loc,h,d,s);mapped=evolve(mapped,f[h],a*d%83,a*s%83)
            assert mapped==[f[x]for x in loc];outputs.append(card);steps+=1
        assert outputs==case['outputs']
    assert seen=={(t,r)for t in range(1,83)for r in range(83)}
    assert len(seen)==result['full83_frames']==6806 and steps==result['full83_steps']==54448
    R=set(result['smaller37_maximal_read_set']);assert len(R)==37 and not R&{(x+1)%83 for x in R}
    assert all({(x-1)%83,(x+1)%83}&R for x in set(range(83))-R)
    assert not any(R<={(r+2*j)%83 for j in range(41)}for r in range(83))
    loc=list(range(83));card=loc.index(0);loc=evolve(loc,0,1,0);assert loc.index(1)==card
    assert result['invalid_read_set_double']==[card,card]
    censuspath=ROOT/'experiments/naugam_eyes_included3011/scope_census.json';census=json.loads(censuspath.read_bytes())
    assert census['status']=='PASS'
    for path,value in census['hashes'].items():assert sha(ROOT/path)==value,path
    assert all(c['k41_reflection_classes']==74 for c in census['cases'].values())
    audit=dict(status='PASS',tiny_maximum_sets=tinysets,tiny_full_moves=tinymoves,full83_frames=6806,full83_steps=steps,
        smaller37_not_extendable=True,maximum41_arbitrary_readset_normalized=True,actual_key_fit=False,
        caveat='model-conditional normalization; no claim all smaller alphabets covered or native UNSAT proof certified',
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'THEOREM.md',censuspath]})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
