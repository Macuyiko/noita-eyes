"""Exact next-read test for the minimum-width repeated-trigger schedule."""
import hashlib,json
from pathlib import Path
from r3_e2_single_boundary import solve,HERE,ROOT

def main():
    prior=HERE/'r3_e2_repeated_boundary.json'
    src=ROOT/'data/corpus.json'
    rows=json.loads(src.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    body=rows['E2'][39:106];actual=rows['E2'][106]
    binding=dict(zip(body[:32],body[35:],strict=True));inverse={b:a for a,b in binding.items()}
    assert inverse[actual]==60
    def possible(k,s,j,c):
        options=[inverse[c]] if c in inverse else [a for a in range(83) if a not in binding]
        for a in options:
            for fires in (False,True):
                w=solve(body,k,s,j,inside=True,probe=(c,a,fires))
                if w:return w
        return None
    known=set(body)
    anon=min(set(range(83))-known)
    allowed=[c for c in sorted(known|{anon}) if possible(8,34,10,c)]
    allowed=sorted(set(allowed)|(set(range(83))-known if anon in allowed else set()))
    assert actual not in allowed
    # Check the next width giving a physical 68-cell replay, in increasing order.
    cases=json.loads(prior.read_bytes())['cases']
    first=None
    for k,s,js in cases:
        for j in js:
            if j=='None' or int(j)>=32:continue
            w=possible(k,s,int(j),actual)
            if w:
                first=w
                break
        if first:break
    assert first
    print('minimum',first['k'],first['s'],first['trigger'],'allowed',len(allowed),allowed)
    paths=[src,prior,Path(__file__),HERE/'r3_e2_single_boundary.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(allowed=allowed,first=first,actual=actual,
          coords='raw106 after E2 raw[39,106) retrospective; free next head including trigger',
          hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
