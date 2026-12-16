import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
cert=json.loads((HERE/'certificate.json').read_bytes())
assign=cert['chart_nogood'];used=sorted({c for _,mask in assign for c in range(9) if mask>>c&1})
assert len(used)==5
masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]
index={mask:i for i,mask in enumerate(masks)}
clauses=set()
for images in itertools.permutations(range(9),len(used)):
    rename=dict(zip(used,images));clause=[]
    for token,mask in assign:
        image=sum(1<<rename[c] for c in used if mask>>c&1)
        clause.append(-(1+84*token+index[image]))
    clauses.add(tuple(clause))
assert len(clauses)==15120
raw=('p cnf 7056 '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in sorted(clauses))).encode()
(HERE/'physical_nogoods.cnf').write_bytes(raw)
files=['experiments/triple_partial_suffix/certificate.json','experiments/triple_partial_suffix/CUTS_NOTE.md',
    'experiments/triple_partial_suffix/cuts.py','experiments/incremental_triple_words/encoding.py',
    'data/corpus.json']
out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
    cnf_sha256=hashlib.sha256(raw).hexdigest(),clauses=len(clauses),max_variable=7056,
    matrix_convention='q[token][triple_index]=1+84*token+triple_index',
    used_cards=used,supplement_only=True,native_search_run=False)
(HERE/'cuts.json').write_text(json.dumps(out,indent=2)+'\n')
print('Exported',len(clauses),'supplemental physical clauses',out['cnf_sha256'])
