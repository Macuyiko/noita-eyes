"""Independent echelon/back-substitution and integer parity certificates."""
from fractions import Fraction
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
spec=importlib.util.spec_from_file_location('n89_independent_relations_audit',ROOT/'experiments/bank_relations/check.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def solve(problem):
    basis={};cols=len(problem['components'])
    for e in problem['equations']:
        a=list(map(Fraction,e['coefficients']+[e['rhs']]))
        for j,old in sorted(basis.items()):
            if a[j]:
                factor=a[j]/old[j];a=[x-factor*y for x,y in zip(a,old)]
        j=next((i for i,x in enumerate(a[:-1]) if x),None)
        if j is None:
            if a[-1]:return [],[],0
        else:basis[j]=a
    free=[j for j in range(cols) if j not in basis]
    if len(free)>16:return None,free,0
    answer=[]
    for bits in itertools.product([0,1],repeat=len(free)):
        x=[Fraction(0)]*cols
        for j,v in zip(free,bits):x[j]=v
        for j,a in sorted(basis.items(),reverse=True):x[j]=(a[-1]-sum(a[i]*x[i] for i in range(j+1,cols)))/a[j]
        if all(v in (0,1) for v in x):answer.append(list(map(int,x)))
    return answer,free,2**len(free)

def bound(rows,n,H,left):
    result=[{},{}];left=set(left)
    for i,row in enumerate(rows):
        token_to_card={b:b for b in range(n) if b!=H};center=H;history=[]
        for j,c in enumerate(row):
            if c==center:token=None
            else:token=next(b for b,v in token_to_card.items() if v==c);token_to_card[token]=center;center=c
            if token is not None and token in history:
                previous=max(t for t,v in enumerate(history) if v==token)
                between={v for v in history[previous+1:] if v is not None};isleft=token in left
                rank=1+sum((v in left)==isleft for v in between);side=0 if isleft else 1
                result[side].setdefault(str(rank),[i,j])
            history.append(token)
    return dict(left_ranks=sorted(map(int,result[0])),right_ranks=sorted(map(int,result[1])),lower_bound=sum(map(len,result)),rank_witnesses=result)

def main():
    r=read(OUT/'report.json');pre=read(OUT/'preflight.json');cert=read(OUT/'parity_certificates.json')
    for f,h in r['hashes'].items():assert sha(HERE/f)==h
    for f,h in [('report.json',r['source_report_sha256']),('input.json',r['source_input_sha256'])]:assert sha(ROOT/'experiments/bank_relations/results'/f)==h
    assert sha(ROOT/'experiments/bank_relations/relations.py')==r['relation_kernel_sha256']
    assert sha(OUT/'preflight.json')==r['preflight_sha256'] and sha(HERE/'certify.py')==cert['script_sha256']
    source=read(ROOT/'experiments/bank_relations/results/report.json');data=read(ROOT/'experiments/bank_relations/results/input.json')
    assert cert['source_sha256']==r['source_report_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];assert data['rows']==[full[name][:-10] for name in data['panel_order']] and sum(map(len,full.values()))==1036
    assert data['alignments']==[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
    parity_lengths=[];examples=[]
    for H,(old,record,certificate) in enumerate(zip(source['actual'],r['actual'],cert['certificates'])):
        assert H==old['problem']['H']==record['H']==certificate['H']
        prob=B.build(data['rows'],83,H,data['alignments']);assert prob==old['problem']
        if prob['structural']:
            assert certificate['kind']=='STRUCTURAL' and certificate['witness'] in prob['structural'] and record['status']=='STRUCTURAL_CONTRADICTION'
            assert record['binary'] is None and record['partitions']==[];continue
        assert certificate['kind']=='ODD_ROW_SUM'
        indices=certificate['equation_indices'];assert len(set(indices))==len(indices)
        sums=[sum(prob['equations'][i]['coefficients'][j] for i in indices) for j in range(len(prob['components']))]
        rhs=sum(prob['equations'][i]['rhs'] for i in indices)
        assert all(x%2==0 for x in sums) and rhs%2==1
        expected,free,tested=solve(prob);assert expected==[] and record['binary']['solutions']==[] and record['partitions']==[]
        assert record['binary']['free']==free and record['binary']['tested']==tested and record['status']=='COMPLETE'
        parity_lengths.append(len(indices));examples.append(dict(H=H,indices=indices,even_coefficients=sums,odd_rhs=rhs,
            relation_cells=[prob['equations'][i]['cells'] for i in indices]))
    assert len(parity_lengths)==74 and r['binary_partition_count']==r['passes_repeat_cap']==r['unknown_centers']==0 and r['all_centers_obstructed']
    tiny_path=ROOT/'experiments/order_completion/results/preflight.json';assert sha(tiny_path)==pre['tiny_sha256'];tiny=read(tiny_path)
    physical_count=0
    for fixture,record in zip(tiny['tiny_cases'],pre['tiny_cases']):
        p=fixture['input'];prob=B.build(p['rows'],p['n'],p['H'],p['alignments'],p['allow_center']);solutions,free,tested=solve(prob)
        brute=[list(x) for x in itertools.product([0,1],repeat=len(prob['components'])) if all(sum(a*b for a,b in zip(e['coefficients'],x))==e['rhs'] for e in prob['equations'])]
        assert sorted(solutions)==sorted(brute) and record['binary_solutions']==len(brute)
        count=0
        for d in itertools.permutations(range(p['n'])):
            k=d.index(p['H']);q=B.physical(d,k,p['rows']);used={v for row in q for v in row}
            if len(used)>p['cap'] or (not p['allow_center'] and k in used):continue
            if not all(q[a][s:s+l]==q[b][t:t+l] for a,s,b,t,l in p['alignments']):continue
            B.satisfy(prob,d,k);x=[int(g[0] in d[:k]) for g in prob['components']];assert x in solutions
            assert bound(p['rows'],p['n'],p['H'],d[:k])['lower_bound']<=p['cap'];count+=1
        assert count==record['physical_keys'];physical_count+=count
    assert physical_count==pre['physical_keys']==214
    prior_path=ROOT/'experiments/bank_relations/results/preflight.json';assert sha(prior_path)==pre['source_preflight_sha256'];prior=read(prior_path)
    for old,record in zip(prior['plants'],pre['plants']):
        solutions,free,tested=solve(old['problem']);assert record['binary']['solutions']==solutions and record['binary']['free']==free and record['binary']['tested']==tested
        paths=list(old['source_hashes'])
        for f,h in old['source_hashes'].items():assert sha(ROOT/f)==h
        truth=read(ROOT/paths[0]);input_data=read(ROOT/paths[1]);key=truth['key'];left=key['deck'][:key['depth']]
        assert record['true_support']==bound(input_data['rows'],83,old['problem']['H'],left) and record['true_support']['lower_bound']<=26
        if solutions is not None:
            x=[int(g[0] in left) for g in old['problem']['components']];assert x in solutions and record['truth_partition_retained']
    shortest=min(examples,key=lambda a:len(a['indices']))
    audit=dict(status='PASS',checker_sha256=sha(__file__),independent_relations_checker_sha256=sha(ROOT/'experiments/bank_relations/check.py'),report_sha256=sha(OUT/'report.json'),
        parity_certificate_sha256=sha(OUT/'parity_certificates.json'),structural_obstructions=9,parity_obstructions=74,parity_row_count_range=[min(parity_lengths),max(parity_lengths)],
        shortest_example=shortest,tiny_physical_keys=214,full_known_positive_partitions=3,unaligned_calibration='UNKNOWN_DIMENSION not exclusion',
        exact_scope='No shared83-card fixed-insertion emit-selected/remove/reinsert reset with ordinary firsts and forbidden center can satisfy ALL3specified equal-selector windows on this946cellprefix. Contradiction already precedes cap26/order/plaintext. Does not exclude identity-allowed/body-only/other-window/other-mechanism variants.',
        limitation='Same-agent independently implemented arithmetic/physical audit; not external replication or a Noita solution. Original run exit1 at cosmetic empty min after report saved.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))

if __name__=='__main__':main()
