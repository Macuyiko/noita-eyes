from pathlib import Path
import hashlib, itertools, json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
receipt=json.loads((HERE/'result.json').read_text())
corpus=json.loads((ROOT/'data/corpus.json').read_text())
rows=corpus['full']
assert sum(map(len,rows.values()))==1036
for name,digest in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest

def roots_for(rows,h,prefix,n=83,tree=None):
    parents=list(range(2*n))
    def root(v):
        while parents[v]!=v:
            v=parents[v]
        return v
    def join(a,b):
        parents[root(a)]=root(b)
    if tree is not None:
        for name,i,a,b in tree:
            row=rows[name]
            limit=len(row)*2//3 if prefix else len(row)
            assert h<=i<limit-1
            assert a==2*row[i]+1 and b==2*row[i+1]
            assert root(a)!=root(b)
            join(a,b)
    else:
        for name,row in rows.items():
            limit=len(row)*2//3 if prefix else len(row)
            for i in range(h,limit-1):join(row[i]*2+1,row[i+1]*2)
    return [root(v) for v in range(2*n)]

def partition(roots):
    return {frozenset(v for v in range(len(roots)) if roots[v]==r) for r in roots}

plant=receipt['plant']
for name,value in [('rows',plant['rows']),('key',plant['pair_key'])]:
    assert hashlib.sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()==plant[name+'_sha256']
known=[v for pair in plant['pair_key'] for v in pair]
plant_counts=[]
for h in [0,1]:
    for prefix in [True,False]:
        roots=roots_for(plant['rows'],h,prefix)
        assert all(known[v]==known[roots[v]] for v in range(166))
        plant_counts.append(len(set(roots)))
assert plant_counts==receipt['recovery_component_counts']

for h in [0,1]:
    for prefix in [True,False]:
        key=f'h{h}_'+('prefix' if prefix else 'full')
        full_roots=roots_for(rows,h,prefix)
        saved=receipt['actual'][key]
        assert partition(full_roots)=={frozenset(c) for c in saved['components']}
        tree_roots=roots_for(rows,h,prefix,tree=saved['tree'])
        assert partition(tree_roots)==partition(full_roots)
        assert len(saved['tree'])==165 and len(set(full_roots))==1
        for c in receipt['controls']:
            rename=c['rename']; assert sorted(rename)==list(range(83))
            changed={name:[rename[v] for v in row] for name,row in rows.items()}
            assert len(set(roots_for(changed,h,prefix)))==c['counts'][key]==1

count=0
for n in [1,2,3]:
    for row in itertools.product(range(n),repeat=4):
        roots=roots_for({'t':row},0,False,n=n)
        for letters in itertools.product(range(2),repeat=2*n):
            direct=all(letters[2*row[i]+1]==letters[2*row[i+1]] for i in range(3))
            grouped=all(letters[v]==letters[roots[v]] for v in range(2*n))
            assert direct==grouped
            count+=1
assert count==receipt['tiny_assignments_checked']==5444
result={'status':'PASS','actual_certificates':4,'source_edges_per_certificate':165,
        'global_rename_checks':64,'independent_tiny_assignments':count,
        'scope':'Graph consistency and certificate validation, not cipher identification.',
        'result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
        'checker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(HERE/'check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
