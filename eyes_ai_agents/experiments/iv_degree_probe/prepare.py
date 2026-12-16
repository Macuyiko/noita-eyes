import hashlib,importlib.util,json,random
from collections import Counter
from pathlib import Path
from validation import tokens
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('small_prior_source_generator',P.parent/'iv_lazy_columns/prepare.py');old_source=importlib.util.module_from_spec(spec);spec.loader.exec_module(old_source);source=old_source.source

def control_bank(names,actual):
    old=ROOT/'experiments/finnish_fixed_top';data=json.loads((old/'inputs.json').read_text());audit=json.loads((old/'audit.json').read_text());assert audit['status']=='PASS_FINNISH_FIXED_TOP_IV_AUDIT' and audit['inputs_sha256']==sha(old/'inputs.json') and audit['report_sha256']==sha(old/'report.json') and audit['checker_sha256']==sha(old/'check.py');maskfile=ROOT/'results/conditional_gap.json';assert sha(maskfile)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';masks=json.loads(maskfile.read_text())['mask_fixed_indices'];controls=[];seen={digest(actual)};panel_checks=0
    for c in data['controls'][:2]:
        assert c['admitted'] and digest(c['rows'])==c['raw_sha256'] and c['raw_sha256'] not in seen;seen.add(c['raw_sha256']);changes=0;mapping={}
        for name,row,other in zip(names,actual,c['rows']):
            pi=c['permutations'][name];assert sorted(pi)==list(range(83)) and other==[pi[x] for x in row] and other[0]==row[0];cut=2*len(row)//3;assert Counter(row[:cut])==Counter(other[:cut]) and Counter(row[cut:])==Counter(other[cut:]) and all(row[t]==other[t] for t in masks[name]) and all(a!=b for a,b in zip(other,other[1:]));changes+=sum(a!=b for a,b in zip(row,other))
            for a,b in zip(row,other):mapping.setdefault(a,set()).add(b)
            for u in range(83):
                a=tokens(row,u,83);b=tokens(other,u,83);assert Counter(a[:cut-1])==Counter(b[:cut-1]) and Counter(a[cut-1:])==Counter(b[cut-1:]) and all(a[t-1]==b[t-1] for t in masks[name] if t>0);panel_checks+=1
        assert changes==c['changed_cells'] and any(len(v)>1 for v in mapping.values());controls.append(dict(name=c['name'],rows=c['rows']))
    bounds=ROOT/'experiments/iv_reserve_bounds';b=json.loads((bounds/'report.json').read_text());a=json.loads((bounds/'audit.json').read_text());assert a['status']=='PASS_IV_RESERVE_BOUNDS_AUDIT' and a['report_sha256']==sha(bounds/'report.json') and b['bindings']['experiments/finnish_fixed_top/inputs.json']==sha(old/'inputs.json');pi=b['global_permutation'];assert sorted(pi)==list(range(83));controls.append(dict(name='global',rows=[[pi[x] for x in row] for row in actual],pi=pi));return controls,panel_checks

def main():
    assert not (P/'inputs.json').exists();proof=json.loads((P/'proof_audit.json').read_text());assert proof['status']=='PASS_INDEPENDENT_EAGER_DEGREE_FIXTURES' and proof['proof_sha256']==sha(P/'proof.json');old=ROOT/'experiments/iv_native_cardinality';assert (P/'process.py').read_bytes()==(old/'process.py').read_bytes();runtime=json.loads((old/'inputs.json').read_text())['runtime']
    for p,h in runtime.items():assert sha(Path(p))==h
    corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];actual=[corpus['full'][name] for name in names];lengths=list(map(len,actual));assert sum(lengths)==1036;controls,panelchecks=control_bank(names,actual);datasets=[dict(name='actual',rows=actual)]+controls;sources=[source(lengths,206001),source(lengths,206002)];views=[]
    for i,s in enumerate(sources):
        views.append(dict(name=f'source{i}',rows=s['rows']));pi=list(range(83));random.Random(206101+i).shuffle(pi);views.append(dict(name=f'source{i}_global',rows=[[pi[x] for x in row] for row in s['rows']],pi=pi))
    rng=random.Random(206800);booleans=[[[v if rng.randrange(2) else -v for v in rng.sample(range(1,7),3)] for _ in range(12)] for i in range(64)];rng=random.Random(206700);cards=[]
    for i in range(128):
        n=1+i%8;cards.append(dict(lits=[j+1 if rng.randrange(2) else -(j+1) for j in range(n)],bound=i%(n+1),bits=[bool(rng.randrange(2)) for _ in range(n)]))
    rng=random.Random(206900);tiny=[]
    for i in range(32):
        cap=1+i%2
        if i<16:rows=source([7,7],206900+i,4,cap)['rows']
        else:
            rows=[]
            for _ in range(2):
                raw=[rng.randrange(4)]
                for _ in range(6):raw.append(rng.choice([x for x in range(4) if x!=raw[-1]]))
                rows.append(raw)
        tiny.append(dict(mode='cipher',name=f'tiny{i}',n=4,cap=cap,rows=rows))
    jobs=dict(zero=dict(mode='spin'),spin=dict(mode='spin'),php=dict(mode='php'),batch=dict(mode='batch',booleans=booleans,cards=cards,tiny=tiny))
    for d in views+datasets:jobs[d['name']]=dict(mode='cipher',name=d['name'],n=83,cap=30,rows=[row[:2*len(row)//3] for row in d['rows']])
    (P/'jobs').mkdir(exist_ok=True);files={}
    for name,job in jobs.items():
        path=P/'jobs'/(name+'.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');files[name]=dict(path=str(path.relative_to(P)).replace('\\','/'),sha256=sha(path))
    deps=[ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'model.py',P/'edges.py',P/'degree.py',P/'proof.py',P/'proof.json',P/'check_proof.py',P/'proof_audit.json',P/'worker.py',P/'process.py',P/'prepare.py',P/'run.py',P/'validation.py',old/'process.py',ROOT/'experiments/iv_lazy_hall/check.py',ROOT/'experiments/iv_lazy_hall/audit.json',ROOT/'experiments/iv_lazy_columns/prepare.py',ROOT/'experiments/iv_lazy_columns/proof_audit.json',ROOT/'experiments/iv_lazy_columns/check.py',ROOT/'experiments/iv_lazy_columns/audit.json',ROOT/'experiments/finnish_fixed_top/inputs.json',ROOT/'experiments/finnish_fixed_top/audit.json',ROOT/'experiments/iv_reserve_bounds/report.json',ROOT/'experiments/iv_reserve_bounds/audit.json',ROOT/'results/conditional_gap.json'];out=dict(names=names,sources=sources,views=views,datasets=datasets,control_conditional_panel_checks=panelchecks,jobs=files,runtime=runtime,bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps});(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print('Frozen N206 source and exploratory actual/control jobs; controls validated',panelchecks)
if __name__=='__main__':main()
