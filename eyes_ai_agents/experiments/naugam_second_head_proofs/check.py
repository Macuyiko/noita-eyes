"""Independent unit-clause and added transport-channel check, including exceptional moves."""
from pathlib import Path
import hashlib
import itertools
import json
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_eyes_included'
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def clauses(p):
    for line in p.read_text().splitlines():
        v=list(map(int,line.split()))
        assert v.pop()==0
        yield tuple(v)
def physical_thirds(q):
    result={}
    for h in range(41):
        before=list(range(83))
        first=before[h]
        j=(h+33)%83;before[j],before[h]=before[h],before[j];before=before[-8:]+before[:-8]
        second=before[q]
        j=(q+33)%83;before[j],before[q]=before[q],before[j];before=before[-8:]+before[:-8]
        for third,g in enumerate(before):
            if third<41 and g not in (first,second):
                result[h,g]=third
    return result

def validate_transport(schema,q,original):
    file=HERE/'transport'/f'q{q}.units'
    data=list(clauses(file))
    assert data[:16]==original
    it=iter(data[16:])
    def slotvar(i,c):return schema['variables']+1+83*i+c
    # Each equality is equivalent to its complete binary card ID.
    for i,bits in enumerate(schema['root']):
        for c in range(83):
            eq=slotvar(i,c)
            block=list(itertools.islice(it,8))
            positive=[v if ((c>>j)&1) else -v for j,v in enumerate(bits)]
            assert set(block)==set([(-eq,v) for v in positive]+[(eq,*[-v for v in positive])])
    for c in range(83):assert next(it)==tuple(slotvar(p,c) for p in range(83))
    for path,row in zip(schema['paths'],schema['rows']):
        for i,h in enumerate(schema['heads'][path[0]]):
            eq=slotvar(i,row[0]);assert next(it)==(-h,eq) and next(it)==(-eq,h)
    remaining=list(it)
    physical=physical_thirds(q)
    checks=0
    for path in schema['paths']:
        first=schema['heads'][path[0]];third=schema['heads'][path[2]]
        ids=set(first+third)
        group=[cl for cl in remaining if any(abs(v) in ids for v in cl)]
        pure=[cl for cl in remaining if len(cl)==1]
        group.extend(pure)
        # Test the true physical value for each legal triple against every extra clause.
        # Check positive and negative guards directly using the active variable IDs.
        for (h,p),t in physical.items():
            active={first[h],third[t],slotvar(p,5)}
            for cl in group:
                assert any((abs(lit) in active)==(lit>0) for lit in cl)
            checks+=1
    return checks

def main():
    schema=load(BASE/'actual_schema.json')
    data=load(ROOT/'data/corpus.json')
    rows=[data['full'][n] for n in data['names']]
    assert schema['rows']==rows and sum(map(len,rows))==1036
    initial=load(HERE/'result.json')
    secondary=load(HERE/'transport/result.json')
    setup=load(HERE/'setup.json')
    assert sha_base()==setup['original_sha256']
    cover=load(HERE/'cover/result.json')
    assert cover['verified'] and digest(HERE/'cover/cover.cnf')==cover['cnf_sha256'] and digest(HERE/'cover/cover.lrat')==cover['proof_sha256']
    accepted={};unchecked=[]
    verify_count=0
    for rec in sorted(initial,key=lambda x:x['q']):
        q=rec['q'];u=list(clauses(HERE/f'q{q}.units'))
        assert len(u)==16 and all(len(v)==1 for v in u)
        for path,row,cl in zip(schema['paths'],rows,u[:9],strict=True):
            e=path[1];assert schema['edges'][e][1]==row[1]==66 and cl==(schema['heads'][e][q],)
        root=schema['root'][(q-8)%83]
        assert [abs(v[0]) for v in u[9:]]==root and sum((v[0]>0)<<i for i,v in enumerate(u[9:]))==66
        sub=next((r for r in secondary if r['q']==q),None)
        if sub is not None:
            assert not rec['verified']
            # Same code generator for all shards; verify semantic clauses on each.
            verify_count+=validate_transport(schema,q,u)
        match=rec if rec['verified'] else sub
        if match is not None and match['verified']:
            f=HERE if rec['verified'] else (HERE/'transport')
            assert digest(f/f'q{q}.lrat')==match['proof_sha256'] and (f/f'q{q}.log').read_text().count('s VERIFIED')==2
            accepted[q]='original' if rec['verified'] else 'transport'
        else:unchecked.append(q)
    assert len(accepted)+len(unchecked)==41
    result=dict(accepted=accepted,open=unchecked,transport_cases=verify_count,
         hashes={str(f.relative_to(HERE)):digest(f) for f in [HERE/n for n in ['run.py','transport.py','check.py','solve.sh','result.json','setup.json','cover.py','cover/result.json','transport/result.json','transport/control.json']]})
    (HERE/'audit.json').write_text(json.dumps(result,indent=2))
    print('Certified',len(accepted),'open',unchecked,'case checks',verify_count)
def sha_base():return digest(BASE/'actual.cnf')
if __name__=='__main__':main()
