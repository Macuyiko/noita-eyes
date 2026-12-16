"""Calibrate exact binary necessity, then enumerate fixed actual systems."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
E=module('n89_enum',HERE/'enumerate.py');R=module('n89_relations',ROOT/'experiments/bank_relations/relations.py')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def left_of(problem,x):return sorted(b for group,v in zip(problem['components'],x) if v for b in group)
def decode(deck,k,rows):
    out=[]
    for row in rows:
        d=list(deck);ops=[]
        for c in row:p=d.index(c);ops.append(p);d.pop(p);d.insert(k,c)
        out.append(ops)
    return out

def main():
    started=time.monotonic();OUT.mkdir();tiny_path=ROOT/'experiments/order_completion/results/preflight.json';tiny=read(tiny_path);checks=[];physical=0
    for case in tiny['tiny_cases']:
        p=case['input'];prob=R.compile_relations(p['rows'],p['n'],p['H'],p['alignments'],p['allow_center']);r=E.binary(prob)
        brute=[list(x) for x in itertools.product([0,1],repeat=len(prob['components'])) if all(sum(c*v for c,v in zip(e['coefficients'],x))==e['rhs'] for e in prob['equations'])]
        assert r['status']=='COMPLETE' and sorted(r['solutions'])==sorted(brute)
        keys=0
        for deck in itertools.permutations(range(p['n'])):
            k=deck.index(p['H']);ops=decode(deck,k,p['rows']);used={x for row in ops for x in row}
            if len(used)>p['cap'] or (not p['allow_center'] and k in used):continue
            if not all(ops[a][s:s+l]==ops[b][t:t+l] for a,s,b,t,l in p['alignments']):continue
            left=set(deck[:k]);values=[int(group[0] in left) for group in prob['components']]
            assert values in r['solutions'] and all(all(int(b in left)==v for b in group) for group,v in zip(prob['components'],values))
            assert E.repeated_support(p['rows'],p['n'],p['H'],left)['lower_bound']<=p['cap'];keys+=1
        physical+=keys;checks.append(dict(binary_solutions=len(brute),physical_keys=keys))
    source=ROOT/'experiments/bank_relations/results/preflight.json';cal=read(source);plants=[]
    for plant in cal['plants']:
        prob=plant['problem'];r=E.binary(prob);paths=list(plant['source_hashes']);truth=read(ROOT/paths[0]);old=read(ROOT/paths[1]);key=truth['key'];left=set(key['deck'][:key['depth']])
        if plant['case']=='N80plant0':assert r['status']=='UNKNOWN_DIMENSION'
        else:
            assert r['status']=='COMPLETE';partitions=[left_of(prob,x) for x in r['solutions']];assert sorted(left) in partitions
            truebound=E.repeated_support(old['rows'],83,prob['H'],left);assert truebound['lower_bound']<=26
        plants.append(dict(case=plant['case'],binary=r,truth_partition_retained=(None if r['solutions'] is None else sorted(left) in [left_of(prob,x) for x in r['solutions']]),
                           true_support=E.repeated_support(old['rows'],83,prob['H'],left)))
    save(OUT/'preflight.json',dict(status='PASS',tiny_cases=checks,physical_keys=physical,plants=plants,tiny_sha256=sha(tiny_path),source_preflight_sha256=sha(source)))
    source_report=ROOT/'experiments/bank_relations/results/report.json';source_input=ROOT/'experiments/bank_relations/results/input.json';src=read(source_report);data=read(source_input)
    actual=[]
    for case in src['actual']:
        assert time.monotonic()-started<120
        prob=case['problem'];H=prob['H']
        if prob['structural']:actual.append(dict(H=H,status='STRUCTURAL_CONTRADICTION',binary=None,partitions=[]));continue
        r=E.binary(prob);parts=[]
        if r['solutions'] is not None:
            for x in r['solutions']:
                left=left_of(prob,x);bound=E.repeated_support(data['rows'],83,H,left)
                parts.append(dict(colors=x,left=left,support=bound,passes_repeat_cap=bound['lower_bound']<=26))
        actual.append(dict(H=H,status=r['status'],binary=r,partitions=parts))
    binary_count=sum(len(c['partitions']) for c in actual);survivors=sum(p['passes_repeat_cap'] for c in actual for p in c['partitions']);unknown=sum(c['status'].startswith('UNKNOWN') for c in actual)
    report=dict(experiment='N89',actual=actual,binary_partition_count=binary_count,passes_repeat_cap=survivors,unknown_centers=unknown,
        all_centers_obstructed=(survivors==0 and unknown==0),elapsed=time.monotonic()-started,key_fits=0,suffix_scores=0,solution_claim=False,
        hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','enumerate.py','run.py']},source_report_sha256=sha(source_report),source_input_sha256=sha(source_input),
        relation_kernel_sha256=sha(ROOT/'experiments/bank_relations/relations.py'),preflight_sha256=sha(OUT/'preflight.json'))
    save(OUT/'report.json',report)
    print('N89 partitions',binary_count,'passrepeatcap',survivors,'unknowncenters',unknown,'elapsed',report['elapsed'],flush=True)
    print('plants',[(p['case'],p['binary']['status'],None if p['binary']['solutions'] is None else len(p['binary']['solutions']),p['true_support']['lower_bound']) for p in plants])
    print('boundrange',min(p['support']['lower_bound'] for c in actual for p in c['partitions']),max(p['support']['lower_bound'] for c in actual for p in c['partitions']))

if __name__=='__main__':main()
