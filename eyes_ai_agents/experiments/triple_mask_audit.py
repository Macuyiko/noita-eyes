"""Independent endpoint census for the maximal guarded two-interval masks."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
source=here/'triple_rule_geometry.json'
given=json.loads(source.read_bytes())
N=83;allbits=(1<<N)-1
def shift(h,s):
    return ((h<<s)|(h>>(N-s)))&allbits
def canon(h):
    return min(shift(h,i) for i in range(N))
def main():
    listed={(s,int(h)) for s,h,_ in given['masks']}
    actual=set()
    for s in range(1,42):
        for a in range(1,s+1):
            for b in range(a+1,82):
                for c in range(b+1,min(82,b+s)+1):
                    # Runs [0,a),[b,c); distinct nonempty holes at both joins.
                    h=(1<<a)-1|(((1<<(c-b))-1)<<b)
                    if h&shift(h,s):continue
                    ends={82,a,b-1,c}
                    if any(not ((u:=h|(1<<i))&shift(u,s)) for i in ends):continue
                    if min(c,83-b+a)<=s:continue
                    actual.add((s,canon(h)))
    assert actual==listed
    print('independent maximal masks',len(actual))
    (here/'triple_mask_audit.json').write_text(json.dumps(dict(count=len(actual),scope='83-slot guarded read masks, two intervals, up to rotation/reflection',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
if __name__=='__main__':main()
