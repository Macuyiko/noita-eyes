"""Independent gate regeneration, physical witnesses, and ordered-block screen."""
from collections import Counter
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p

def spec(n,L):
    x=[[1+k*n+c for c in range(n)] for k in range(L+1)]
    offset=n*(L+1)
    y=[[1+offset+p*n+c for c in range(n)] for p in range(n)];offset+=n*n
    score=[[1+offset+p*L+k for k in range(L)] for p in range(n)];offset+=n*L
    v=[1+offset+p for p in range(n)];clauses=[]
    for row in x:
        clauses += [[-a for a in s] for s in itertools.combinations(row,4)]
        clauses += [list(s) for s in itertools.combinations(row,n-2)]
    for row in y+list(map(list,zip(*y))):
        clauses.append(row);clauses += [[-a,-b] for a,b in itertools.combinations(row,2)]
    for p in range(n):
        for c in range(n):
            for k in range(L+1):
                output=score[p][k] if k<L else v[p]
                # Prohibit the two assignments where the chosen card's bit
                # differs from its linked bit at the final head position.
                clauses += [[-y[p][c],x[k][c],-output],[-y[p][c],-x[k][c],output]]
    for p in range(n-1):
        comparison=set()
        # Enumerate bad numerical pairs, then their shared first-difference
        # implicate, instead of enumerating high-bit prefixes.
        for a in range(1<<L):
            for b in range(a+1,1<<L):
                k=(a^b).bit_length()-1;clause=[score[p][k],-score[p+1][k]]
                for j in range(k+1,L):
                    sign=-1 if a>>j&1 else 1
                    clause += [sign*score[p][j],sign*score[p+1][j]]
                comparison.add(tuple(sorted(clause)))
        clauses+=list(map(list,comparison))
    triples=list(itertools.combinations(range(n),3));bad={(0,1,2)}
    for chosen in triples[1:]:
        head=list(chosen)+[c for c in range(n) if c not in chosen]
        bad.add(tuple(sorted(head.index(c) for c in range(3))))
    clauses += [[-v[p] for p in pos] for pos in bad]
    return dict(x=x,y=y,score=score,v=v,top=offset+n,clauses=clauses,bad=bad)

def witness(model,masks,head):
    val=[False]*(model['top']+1)
    for row,mask in zip(model['x'],masks):
        for c,var in enumerate(row):val[var]=bool(mask>>c&1)
    for p,c in enumerate(head):
        val[model['y'][p][c]]=True
        for k,mask in enumerate(masks[:-1]):val[model['score'][p][k]]=bool(mask>>c&1)
        val[model['v'][p]]=bool(masks[-1]>>c&1)
    assert all(any(val[abs(v)]==(v>0) for v in clause) for clause in model['clauses'])

m9=spec(9,4);assert m9['top']==171 and len(m9['clauses'])==2410
raw=(HERE/'negative.cnf').read_bytes();assert hashlib.sha256(raw).hexdigest()==r['negative_cnf_sha256']
lines=raw.decode().splitlines();assert lines.pop(0)=='p cnf 171 2455'
cnf=[list(map(int,line.split()))[:-1] for line in lines]
norm=lambda a:Counter(tuple(sorted(c)) for c in a)
assert norm(cnf[:2410])==norm(m9['clauses'])
cert=json.loads((ROOT/'experiments/triple_partial_suffix/certificate.json').read_bytes())
negative=[c['mask'] for c in cert['cells']]
units=[a if mask>>c&1 else -a for row,mask in zip(m9['x'],negative) for c,a in enumerate(row)]
assert cnf[2410:]==[[u] for u in units]
assert hashlib.sha256((HERE/'negative.drup').read_bytes()).hexdigest()==r['negative_proof_sha256']
assert 's VERIFIED' in (HERE/'proof_check.log').read_text()
# A separate plain-Python reverse-unit-propagation replay. Retaining deleted
# clauses is sound because all retained lemmas were already proved from the
# original formula. Thus no native proof-checker code is an audit dependency.
def rup(formula,lemma):
    value={}
    for lit in lemma:
        var=abs(lit);wanted=-1 if lit>0 else 1
        if var in value and value[var]!=wanted:return True
        value[var]=wanted
    while True:
        changed=False
        for clause in formula:
            if any(value.get(abs(v),0)==(1 if v>0 else -1) for v in clause):continue
            unknown=[v for v in clause if abs(v) not in value]
            if not unknown:return True
            if len(unknown)==1:
                v=unknown[0];value[abs(v)]=1 if v>0 else -1;changed=True
        if not changed:return False
proof_formula=[c[:] for c in cnf];lemmas=0;last=None
for line in (HERE/'negative.drup').read_text().splitlines():
    if not line or line.startswith('d '):continue
    values=list(map(int,line.split()));assert values[-1]==0
    lemma=values[:-1];assert rup(proof_formula,lemma)
    proof_formula.append(lemma);lemmas+=1;last=lemma
assert last==[]

m5=spec(5,2);tiny=json.loads((HERE/'tiny.json').read_bytes());assert len(tiny)==1000
for masks,expected in tiny:
    found=None
    for initial in itertools.permutations(range(5)):
        head=list(initial)
        for mask in masks[:-1]:
            head=[c for c in head if mask>>c&1]+[c for c in head if not mask>>c&1]
        pos=tuple(i for i,c in enumerate(head) if masks[-1]>>c&1)
        if pos not in m5['bad']:found=head;break
    assert (found is not None)==expected
    if found is not None:witness(m5,masks,found)

def paths(rows):
    out={}
    for n,row in rows.items():
        board=[-1]+list(range(83));empty=0;events=[]
        for c in row:
            new=board.index(c);events.append((empty,new));board[empty],board[new]=board[new],board[empty];empty=new
        out[n]=events
    return out

T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T]
sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_bytes())
supplied=json.loads((ROOT/'experiments/triple_action_cnf/supplied.json').read_bytes());source_count=0
for j,s in enumerate(sources):
    chart=supplied[j]['chart'];rename={int(k):v for k,v in supplied[j]['rename'].items()}
    traces=paths(s['panels']);count=0
    for n,row in s['panels'].items():
        head=[rename[c] for c in range(9)]
        for i,(_,token) in enumerate(traces[n]):
            mask=chart[token]
            pos=tuple(p for p,c in enumerate(head) if mask>>c&1);assert pos not in m9['bad']
            if i>=4:
                masks=[chart[t] for _,t in traces[n][i-4:i+1]]
                witness(m9,masks,head);count+=1
            head=[c for c in head if mask>>c&1]+[c for c in head if not mask>>c&1]
    assert count==r['source_receipts'][j]['windows']==1000;source_count+=count

def valid_window(masks):
    groups=[set(range(9))]
    for mask in masks[:-1]:
        selected=set(T[M.index(mask)])
        groups=[g&selected for g in groups if g&selected]+[g-selected for g in groups if g-selected]
    selected=set(T[M.index(masks[-1])]);offset=0;ways=[()]
    for g in groups:
        ways=[a+b for a in ways for b in itertools.combinations(range(offset,offset+len(g)),len(g&selected))];offset+=len(g)
    return any(p not in m9['bad'] for p in ways)

ref=ROOT/'experiments/triple_physical_refinement';data=json.loads((ref/'inputs.json').read_bytes())['datasets']
assert data['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
windows=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
summary={}
for name in ['actual','source1']:
    traces=paths(data[name]['full']);active={0}
    for wi in [0,2,3]:
        a,s,e,b,t=windows[wi]
        for k in range(e-s):active.update(traces[a][s+k]+traces[b][t+k])
    previous=json.loads((ref/(name+'_result.json')).read_bytes());counts=[0,0,0]
    for rec in previous['iterations']:
        if rec['native_status']!='SAT':continue
        content=(ref/rec['model']).read_bytes();assert hashlib.sha256(content).hexdigest()==rec['model_sha256']
        chart=json.loads(content)['chart'];first=None;activefirst=None
        for panel,path in traces.items():
            for start in range(len(path)-4):
                tokens=[q for _,q in path[start:start+5]];masks=[chart[q] for q in tokens]
                if valid_window(masks):continue
                entry=dict(panel=panel,start=start,tokens=tokens,masks=masks)
                if first is None:first=entry
                if activefirst is None and all(q in active for q in tokens):activefirst=entry
        expected=next(c for c in r['coverage'] if c['dataset']==name and c['proposal']==rec['iteration'])
        assert expected['first']==first and expected['active_first']==activefirst
        counts[0]+=1;counts[1]+=first is not None;counts[2]+=activefirst is not None
    summary[name]=dict(models=counts[0],full_rejected=counts[1],active_rejected=counts[2])
out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),tiny_cases=1000,
    positive_windows=source_count,coverage=summary,negative_proof_receipt_checked=True,
    independent_rup_lemmas=lemmas,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
