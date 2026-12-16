"""Check the raw-2 subcases against literal positions, and aggregate only checked exclusions."""
import hashlib
import json
from pathlib import Path
from check import HERE,BASE,clauses,digest,load
FOLDER=HERE/'third39'
def main():
    meta=load(BASE/'actual_schema.json')
    rows=meta['rows']
    assert all(r[1:3]==[66,5] and r[0] not in (66,5) for r in rows) and len(set(r[0] for r in rows))==9
    K=39
    q=22
    possible={}
    unaffected=set()
    # Follow one labelled card's scalar position through the two swaps.
    for p in range(83):
        choices=set()
        for h in range(K):
            if p==h:
                continue
            v=(h+33)%83
            raw1=((h if p==v else p)+8)%83
            if raw1==q:
                continue
            raw2=((q if raw1==(q+33)%83 else raw1)+8)%83
            if raw2>=K:
                continue
            choices.add(raw2)
            if p!=v:
                unaffected.add(p)
        possible[p]=choices
    plan=load(FOLDER/'plan.json'); flat=sum(plan,[])
    assert len(set(flat))==len(flat) and set(flat)==unaffected
    previous=list(clauses(HERE/'window39/q22.units'))
    todo=[]
    for i,r in enumerate(load(FOLDER/'result.json')):
        group=plan[i]
        allowed=set.union(*(possible[p] for p in group))
        assert r['root5']==group and r['third']==sorted(allowed)
        full=list(clauses(FOLDER/f'q{i}.units'))
        assert full[:len(previous)]==previous
        suffix=full[len(previous):]
        # Each longer clause forbids binary value 5 at one outside root slot.
        root_clauses=[tuple((-v if (5>>j)&1 else v) for j,v in enumerate(bits)) for p,bits in enumerate(meta['root']) if p not in group]
        head_clauses=[(-v,) for path in meta['paths'] for h,v in enumerate(meta['heads'][path[2]][:K]) if h not in allowed]
        assert suffix==root_clauses+head_clauses
        if r['verified']:
            assert r['proof_sha256']==digest(FOLDER/f'q{i}.lrat') and (FOLDER/f'q{i}.log').read_text().count('s VERIFIED')==2
        else:
            todo+=group
    parent=load(HERE/'translations.json')
    all_widths=parent['survivors']
    if not todo:
        all_widths['39']=[]
    out=dict(widths=all_widths,width39_remaining_root5=sorted(todo),width39_checked_groups=sum(r['verified'] for r in load(FOLDER/'result.json')),
             hashes={str(f.relative_to(HERE)):digest(f) for f in (HERE/'translations.json',FOLDER/'result.json',FOLDER/'plan.json',HERE/'third.py',Path(__file__))})
    (HERE/'final.json').write_text(json.dumps(out,indent=2))
    print(out['width39_checked_groups'],out['width39_remaining_root5'],out['widths']['39'])
if __name__=='__main__':main()
