import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/twisted_odd_certificate/audit.py'
spec=importlib.util.spec_from_file_location('frozen_independent_formula',HELPER);A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);A.HERE=HERE
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['complete']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    prior=json.loads((ROOT/'experiments/twisted_odd_certificate/audit.json').read_bytes())
    standard=json.loads((ROOT/'experiments/ordered_rup_repair/audit.json').read_bytes())
    assert prior['status']=='PASS' and prior['certified'] and standard['status']=='PASS' and standard['certified']
    assert prior['auditor_sha256']==sha(HELPER)
    assert prior['result_sha256']==sha(ROOT/'experiments/twisted_odd_certificate/result.json')
    assert standard['result_sha256']==sha(ROOT/'experiments/ordered_rup_repair/result.json')
    assert sha(HERE/'encoding.py')==sha(ROOT/'experiments/twisted_odd_certificate/encoding.py')
    assert sha(HERE/'engine.py')==sha(ROOT/'experiments/twisted_odd_certificate/run.py')
    sources=json.loads((HERE/'sources.json').read_bytes());assert sha(HERE/'sources.json')==r['sources_sha256']
    receipts=[x['receipt'] for x in r['tiny']]+r['controls']+r['actual'];total=0
    for fit in receipts:
        name=fit['name'];meta,maps,left,right,g,inv,xors,clauses=A.formula(name);total+=len(clauses)
        assert sha(HERE/(name+'.cnf'))==fit['cnf_sha256'] and sha(HERE/(name+'.meta.json'))==fit['meta_sha256']
        if fit['status']=='SAT':
            modelpath=HERE/(name+'.model.json');assert sha(modelpath)==fit['model_sha256'];m=json.loads(modelpath.read_bytes());truth={v for v in m['values'] if v>0}
            assert all(any(l in truth if l>0 else -l not in truth for l in c) for c in clauses)
            A.replay({int(c):p for c,p in m['chart'].items()},m['actions'],maps,meta['signs'],meta['last'])
        if name.startswith('source'):
            source=sources[int(name[-1])];chart={int(c):p for c,p in source['chart'].items()};fixed=sorted(c for c,d in maps[-1].items() if c==d)
            if fixed and chart[fixed[0]][0]>chart[fixed[0]][1]:chart={c:p[::-1] for c,p in chart.items()}
            values=[False]*(meta['top']+1)
            for c,(a,b) in chart.items():values[left[c][a]]=True;values[right[c][b]]=True
            for j,p in enumerate(source['actions'][:-1]):
                for a,b in enumerate(p):values[g[j][a][b]]=True
                for v,(a,b) in zip(inv[j],itertools.combinations(range(9),2)):values[v]=p[a]>p[b]
            for z,a,b in xors:values[z]=values[a]!=values[b]
            assert all(any(values[abs(l)]==(l>0) for l in c) for c in clauses)
    tiny=[];pairs=list(itertools.permutations(range(3),2));perms=list(itertools.permutations(range(3)))
    for t in r['tiny']:
        maps=[{int(c):d for c,d in m.items()} for m in t['maps']]
        count=sum(all(A.action(t['last'],q[c])==q[d] for c,d in maps[-1].items()) and any(all(A.action(p,q[c])==q[d] for c,d in maps[0].items()) for p in perms if not A.sign(p)) for q in itertools.permutations(pairs))
        assert count==t['valid_charts'];tiny.append(count)
    cases={(tuple([0,a,b]),tuple(p)) for a,b,p in itertools.product((0,1),(0,1),A.STUTTERS) if a or b}
    assert {(tuple(c['signs']),tuple(c['last'])) for c in r['cases']}==cases
    oldcases={(tuple(c['signs']),tuple(c['last'])) for c in json.loads((ROOT/'experiments/twisted_odd_certificate/result.json').read_bytes())['cases']}
    evencases={(tuple([0,0,0]),tuple(p)) for p in A.STUTTERS}
    assert len(cases|oldcases|evencases)==16 and not cases&oldcases and not cases&evencases
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    labels=set(r['actual_labels']);assert len(labels)==68
    fullmaps=[dict(zip(raw[a][s:e],raw[b][t:t+e-s])) for a,s,e,b,t in A.W]
    maps=[{c:d for c,d in m.items() if c in labels} for m in fullmaps]
    assert maps==[{int(c):d for c,d in m.items()} for m in r['actual_maps']]
    oddrecord=json.loads((ROOT/'experiments/twisted_odd_certificate/result.json').read_bytes())
    assert maps==[{int(c):d for c,d in m.items()} for m in oddrecord['actual_maps']] and set(oddrecord['actual_labels'])==labels
    standardmeta=json.loads((ROOT/'experiments/ordered_unsat_proof/actual.meta.json').read_bytes())
    assert maps==[{int(c):d for c,d in m.items()} for m in standardmeta['maps']] and set(standardmeta['labels'])==labels
    assert all(p in standardmeta['stutters'] for p in A.STUTTERS)
    for c,s in zip(r['cases'],sources):
        for prefix in ('source','actual'):
            f=next(x for x in receipts if x['name']==f'{prefix}{c["index"]}')
            assert f['signs']==c['signs'] and f['last']==c['last'] and f['limit']==180 and f['conflict_cap']==900000
            meta=json.loads((HERE/(f['name']+'.meta.json')).read_bytes())
            expected=maps if prefix=='actual' else [{int(c):d for c,d in m.items()} for m in s['maps']]
            assert [{int(k):v for k,v in m.items()} for m in meta['maps']]==expected
    verified=[]
    for check in [t['check'] for t in r['tiny'] if t['check']]+r['checks']:
        if not check['verified']:continue
        name=check['name'];f=next(x for x in receipts if x['name']==name)
        assert sha(HERE/(name+'.cnf'))==check['cnf_sha256']==f['cnf_sha256']
        assert sha(HERE/(name+'.drup'))==check['proof_sha256']==f['proof_sha256']
        assert sha(HERE/(name+'.check.log'))==check['log_sha256']
        assert sha(ROOT/'experiments/ordered_unsat_proof/drat-trim.exe')==check['checker_sha256']
        assert any(line.strip()=='s VERIFIED' for line in (HERE/(name+'.check.log')).read_text().splitlines());verified.append(name)
    for ext in r['extensions']:
        q=ext['full_chart'];ps=ext['actions'];assert sorted(q)==list(range(83))
        for m,p in zip(fullmaps,ps):
            for c,d in m.items():
                s=q[c]
                if s>=81:assert q[d]==s
                else:
                    a,b=divmod(s,9);a,b=A.action(p,(a,b));assert q[d]==9*a+b
        assert ext['prefix_signs_not_imposed']
    certified=len(r['actual'])==6 and all(x['status']=='UNSAT' for x in r['actual']) and all(f'actual{i}' in verified for i in range(6))
    assert r['all_remaining_certified']==certified
    out=dict(status='PASS',semantically_regenerated_clauses=total,tiny_oracle_counts=tiny,verified_certificates=verified,
             remaining_six_certified=certified,whole_twisted_readout_certified=certified and prior['certified'] and standard['certified'],
             full_readout_witnesses=len(r['extensions']),complete_16_case_cover=True,result_sha256=sha(HERE/'result.json'),
             auditor_sha256=sha(Path(__file__)),formula_auditor_sha256=sha(HELPER),
             scope='Independent formula-indexed audit helper/full clauses/models/oracles/raw maps/case union/proof receipts; no physical key or plaintext')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
