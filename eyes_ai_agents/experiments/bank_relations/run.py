"""Exact necessity checks, then fixed actual-prefix relaxation for all centers."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import time
import relations

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)

def decode(deck,k,rows):
    result=[]
    for row in rows:
        d=list(deck);ops=[]
        for c in row:p=d.index(c);ops.append(p);d.pop(p);d.insert(k,c)
        result.append(ops)
    return result

def check_assignment(problem,deck,k):
    assert not problem['structural'];left=set(deck[:k]);values=[]
    for group in problem['components']:
        colors={int(b in left) for b in group};assert len(colors)==1;values.append(colors.pop())
    assert all(sum(a*b for a,b in zip(e['coefficients'],values))==e['rhs'] for e in problem['equations'])

def main():
    start=time.monotonic();OUT.mkdir();tiny_source=ROOT/'experiments/order_completion/results/preflight.json'
    tiny=read(tiny_source);checks=[];compatible_count=0
    for i,case in enumerate(tiny['tiny_cases']):
        p=case['input'];r=relations.compile_relations(p['rows'],p['n'],p['H'],p['alignments'],p['allow_center']);elim=relations.eliminate(r);matches=0
        for deck in itertools.permutations(range(p['n'])):
            k=deck.index(p['H']);ops=decode(deck,k,p['rows']);used={x for row in ops for x in row}
            if len(used)>p['cap'] or (not p['allow_center'] and k in used):continue
            if not all(ops[a][s:s+l]==ops[b][t:t+l] for a,s,b,t,l in p['alignments']):continue
            check_assignment(r,deck,k);assert elim['status']=='REAL_CONSISTENT';matches+=1
        ablation=relations.compile_relations(p['rows'],p['n'],p['H'],[],p['allow_center'])
        assert len(ablation['components'])==p['n']-1 and ablation['equations']==[]
        checks.append(dict(case=i,compatible_physical_keys=matches,status=elim['status']));compatible_count+=matches
    spec=importlib.util.spec_from_file_location('n88_exposed_sources',ROOT/'experiments/bank_completion/inputs.py');I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)
    plants=[]
    for c in I.cases():
        r=relations.compile_relations(c['prefixes'],83,c['H'],c['alignments']);elim=relations.eliminate(r)
        deck=c['truth']['key']['deck'];k=c['truth']['key']['depth']
        assert deck[k]==c['H'];check_assignment(r,deck,k);assert elim['status']=='REAL_CONSISTENT'
        ops=decode(deck,k,c['prefixes']);assert all(ops[a][s:s+l]==ops[b][t:t+l] for a,s,b,t,l in c['alignments'])
        plants.append(dict(case=c['name'],problem=r,elimination=elim,source_hashes=c['source_hashes']))
    save(OUT/'preflight.json',dict(status='PASS',tiny_cases=checks,compatible_physical_keys=compatible_count,plants=plants,
        tiny_source_sha256=sha(tiny_source),binder_sha256=sha(ROOT/'experiments/bank_completion/inputs.py')))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];rows=[full[name][:-10] for name in names]
    assert sum(map(len,full.values()))==1036 and sum(map(len,rows))==946
    alignments=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
    save(OUT/'input.json',dict(rows=rows,n=83,alignments=alignments,allow_center=False,centers=list(range(83)),panel_order=names,coordinates='zero-based/header-inclusive/half-open',corpus_sha256=sha(corpus)))
    actual=[]
    for H in range(83):
        assert time.monotonic()-start<120,'N88deadline'
        p=relations.compile_relations(rows,83,H,alignments);actual.append(dict(problem=p,elimination=relations.eliminate(p)))
    counts={s:sum(x['elimination']['status']==s for x in actual) for s in ['STRUCTURAL_CONTRADICTION','RATIONAL_INCONSISTENT','REAL_CONSISTENT']}
    save(OUT/'report.json',dict(experiment='N88',actual=actual,status_counts=counts,elapsed=time.monotonic()-start,full_key_fits=0,meaning_claim=False,solution_claim=False,
        hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','relations.py','run.py']},input_sha256=sha(OUT/'input.json'),preflight_sha256=sha(OUT/'preflight.json')))
    print('N88',counts,'seconds',time.monotonic()-start,'preflight physical keys',compatible_count,flush=True)
    print('plants',[(x['case'],len(x['problem']['components']),x['elimination']['rank'],x['elimination']['nullity']) for x in plants],flush=True)
    print('actual consistent',[(x['problem']['H'],len(x['problem']['components']),x['elimination']['rank'],x['elimination']['nullity']) for x in actual if x['elimination']['status']=='REAL_CONSISTENT'],flush=True)

if __name__=='__main__':main()
