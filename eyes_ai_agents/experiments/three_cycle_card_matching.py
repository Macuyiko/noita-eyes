import hashlib
import json
from pathlib import Path
from three_cycle_saturated import ROOT,expand

def match(rows,frame,p,q,w,H):
    a,b=expand(p,q,w)
    N=(1<<83)-1
    ends=[sum(w[:i])-1 for i in (1,2,3)]
    edge=[(1<<j,(1<<a[j])|(1<<b[j])) for j in ends]
    linear=N^sum(bit for bit,_ in edge)
    allowed=[]
    for c in range(83):
        roots=N
        for row in rows:
            live=N
            for y in reversed(row[frame:]):
                if y==c:live&=~H
                live=((live>>1)&linear)|sum(bit for bit,d in edge if d&live)
                if y==c:live&=H
            roots&=live
        allowed.append(roots)
    owner={}
    def augment(c,seen):
        bits=allowed[c]
        while bits:
            bit=bits&-bits;bits-=bit
            if bit in seen:continue
            seen.add(bit)
            if bit not in owner or augment(owner[bit],seen):
                owner[bit]=c;return True
        return False
    for c in sorted(range(83),key=lambda c:allowed[c].bit_count()):augment(c,set())
    return len(owner)

def main():
    source=ROOT/'data/corpus.json'
    first=Path(__file__).with_name('three_cycle_saturated.json')
    second=first.with_name('three_cycle_card_paths.json')
    orig=json.loads(first.read_text())
    rows=list(json.loads(source.read_text())['full'].values())
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in orig['order']),[])+r[97:] for r in rows]
    results=[]
    for z,layouts in enumerate(json.loads(second.read_text())['survivors']):
        sizes=[match(rows if z<2 else ctrl,z%2,*case) for case in layouts]
        results.append(sizes)
        print(z,sizes,flush=True)
    file=Path(__file__)
    file.with_suffix('.json').write_text(json.dumps(dict(match_sizes=results,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (file,first,second,source,file.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()
