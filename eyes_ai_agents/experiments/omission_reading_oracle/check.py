"""No fitter import: direct rank formula checks literal-deletion producer."""
import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes())
priorpath=ROOT/'experiments/omission_block_moves/result.json'
for f,p in [('corpus_sha256',ROOT/'data/corpus.json'),('prior_sha256',priorpath),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md')]:assert r[f]==sha(p.read_bytes())
prior=json.loads(priorpath.read_bytes());corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert r['terminal'] and len(r['cases'])==8 and sum(map(len,corpus.values()))==1036
def direct(rows,C,U):
    q={c:i for i,c in enumerate(C)};F=[U[c] for c in C]
    return [[F[q[c]-int(t>0 and q[row[t-1]]<q[c])] for t,c in enumerate(row)] for row in rows]
summaries=[]
for case in r['cases']:
    p=prior['plants'][case['lang']][case['index']]
    ren=lambda c:(17*c+7)%83 if case['renamed'] else c
    C=[ren(c) for c in p['C']];rows=[[ren(c) for c in row] for row in p['rows']];truth=p['plaintext']
    assert list(map(len,rows))==list(map(len,corpus.values()))
    assert sha(dump(rows))==case['input_sha256']
    U=[p['F'][C.index(c)] for c in range(83)];L=[p['F'][C.index(c)-1] for c in range(83)]
    assert sha(dump([U,L]))==case['reading_sha256']
    assert direct(rows,C,U)==truth
    tp=[a[:2*len(a)//3] for a in truth]
    assert sha(dump(tp))==case['training_plaintext_sha256']
    expected_edges=set()
    for row,txt in zip(rows,truth):
        for t in range(1,2*len(row)//3):
            a,b=row[t-1],row[t];ch=txt[t]
            assert ch in (U[b],L[b])
            if U[b]!=L[b]:expected_edges.add((b,a) if ch==U[b] else (a,b))
    counts=[]
    for name,decoded_field in [('fit','decoded'),('wrong_suffix_diagnostic','diagnostic_decoded')]:
        fit=case[name];assert fit['status']=='SAT' and fit['nodes']<=1000000
        order=fit['C'];assert sorted(order)==list(range(83))
        assert fit['key_sha256']==sha(dump(order))
        assert {tuple(e) for e in fit['edges']}==expected_edges
        q={c:i for i,c in enumerate(order)}
        assert all(q[a]<q[b] for a,b in expected_edges)
        assert all(U[a]==L[b] for a,b in zip(order,order[1:]))
        decoded=direct(rows,order,U);assert decoded==case[decoded_field]
        wrong=[]
        for panel,(row,actual) in enumerate(zip(decoded,truth)):
            cut=2*len(row)//3;assert row[:cut]==actual[:cut]
            wrong.extend([panel,t] for t in range(cut,len(row)) if row[t]!=actual[t])
        counts.append(348-len(wrong))
        if name=='fit':
            assert case['suffix_correct']==348-len(wrong) and case['suffix_total']==348
            assert case['true_order_equal']==(order==C)
        else:assert wrong
    summaries.append(dict(lang=case['lang'],index=case['index'],renamed=case['renamed'],primary_correct=counts[0],diagnostic_correct=counts[1],primary_true_order=case['true_order_equal']))
# Complete tiny-order equivalence using direct rank decoding and explicit pair constraints.
tiny=0
for n in (3,4,5):
    C=list(reversed(range(n)))
    for F in ([i%2 for i in range(n)],[0]*n):
        U=[F[C.index(c)] for c in range(n)];L=[F[C.index(c)-1] for c in range(n)]
        rows=[list(range(n))+[0,1]];truth=direct(rows,C,U)
        for perm in itertools.permutations(range(n)):
            q={c:i for i,c in enumerate(perm)};color=all(U[a]==L[b] for a,b in zip(perm,perm[1:]))
            allowed=color and U[rows[0][0]]==truth[0][0]
            for t in range(1,len(rows[0])):
                a,b=rows[0][t-1:t+1];ch=truth[0][t]
                allowed=allowed and ch in (U[b],L[b])
                if U[b]!=L[b]:allowed=allowed and ((q[b]<q[a]) if ch==U[b] else (q[a]<q[b]))
            assert bool(allowed)==(color and direct(rows,list(perm),U)==truth)
            tiny+=1
assert tiny==r['tiny_orders']==300
receipt=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),cases=summaries,returned_orders=16,tiny_orders=tiny,status='SAT_WITNESSES_AND_ORACLE_SCOPE_CHECKED')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
