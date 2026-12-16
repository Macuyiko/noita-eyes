import hashlib,importlib.util,json,math
from collections import Counter
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('scalar_counter',P.parent/'homophonic_language/check.py');cm=importlib.util.module_from_spec(spec);spec.loader.exec_module(cm)
d=json.loads((P/'inputs.json').read_text());f=json.loads((P/'freeze.json').read_text());s=json.loads((P/'summary.json').read_text());proc=json.loads((P/'processes.json').read_text())
assert f['inputs_sha256']==s['inputs_sha256']==sha(P/'inputs.json') and proc['freeze_sha256']==sha(P/'freeze.json')
assert s['processes_sha256']==sha(P/'processes.json') and s['code_sha256']==sha(P/'evaluate.py')
assert s['counter_scorer_sha256']==sha(P.parent/'homophonic_language/check.py')
for n,h in f['code'].items():assert sha(P/n)==h
for n,h in f['metadata'].items():assert sha(P/n)==h
for n,h in d['dependencies'].items():assert sha(ROOT/n)==h
c=json.loads((ROOT/'data/corpus.json').read_text());assert d['input_sha256']==sha(ROOT/'data/corpus.json') and sum(map(len,c['full'].values()))==1036
rows=[c['full'][n] for n in d['names']];assert d['cases'][0]['full']==rows and d['cases'][1]['full']==d['control']['rows']
old=P.parent/'keyed_previous_omission';old_audit=json.loads((old/'audit.json').read_text())
assert d['prior_audit_sha256']==sha(old/'audit.json') and d['sources_sha256']==sha(old/'sources.json')
assert old_audit['engine_sha256']==sha(old/'engine.py') and old_audit['worker_sha256']==sha(old/'worker.py')
assert old_audit['checker_sha256']==sha(old/'check.py') and old_audit['counter_scorer_sha256']==s['counter_scorer_sha256']
assert old_audit['native_trace_audit']==dict(attempts=512,accepted=131,rejected=381,classes=[0,1,2,3])
src=json.loads((old/'sources.json').read_text());plant=src['sources']['en_letters'][0];model=cm.ScalarModel('en_letters')
assert model.normalized_sha256==src['models']['en_letters']['normalized_sha256']
def decode(full,C,F=None):
    rank={x:i for i,x in enumerate(C)};out=[]
    for a in full:
        b=[]
        for i,x in enumerate(a):
            k=rank[x]-(i>0 and rank[a[i-1]]<rank[x]);b.append(k if F is None else F[k])
        out.append(b)
    return out
def text(full):return [''.join(model.alphabet[v] for v in a) for a in full]
def close(a,b):
    for k in ['total','markov','monogram_prior','per_character']:assert math.isclose(a[k],b[k],abs_tol=1e-6)
    assert a['chars']==b['chars'] and a['windows']==b['windows']
def repeats(full):
    q=Counter(tuple(a[i:i+4]) for a in full for i in range(len(a)-3));return {k:v for k,v in q.items() if v>1}
control=d['control']['rows'];assert repeats(rows)==repeats(control)
assert sum(x!=y for a,b in zip(rows,control) for x,y in zip(a,b))==d['control']['changed']==501
assert d['control']['attempt']==1
for a,b in zip(rows,control):
    cut=2*len(a)//3
    for x,y in [(a[:cut],b[:cut]),(a[cut:],b[cut:])]:
        assert Counter(x)==Counter(y) and Counter(zip(x,x[1:]))==Counter(zip(y,y[1:])) and x[:4]==y[:4] and x[-4:]==y[-4:]
    # Every protected long path survives, including paths crossing the split.
    spans=[(i,i+3) for i in range(len(a)-3) if tuple(a[i:i+4]) in repeats(rows)];merged=[]
    for start,end in spans:
        if merged and start<=merged[-1][1]:merged[-1][1]=max(end,merged[-1][1])
        else:merged.append([start,end])
    for start,end in merged:
        word=a[start:end+1];count=lambda q:sum(q[i:i+len(word)]==word for i in range(len(q)-len(word)+1))
        assert count(b)>=count(a)
assert len(s['records'])==len(proc['jobs'])==3
keys_checked=0
for case,record,process in zip(d['cases'],s['records'],proc['jobs']):
    name=case['name'];assert record['name']==process['name']==name
    meta_path=P/(name+'.input.json');meta=json.loads(meta_path.read_text());fit_path=P/(name+'.fit.json');fit=json.loads(fit_path.read_text())
    execution=json.loads((P/(name+'.execution.json')).read_text())
    assert execution['returncode']==0 and execution['timeout_killed_reaped'] is False
    assert process['fit_sha256']==record['fit_sha256']==sha(fit_path) and process['execution_sha256']==sha(P/(name+'.execution.json'))
    assert fit['engine_sha256']==sha(old/'engine.py') and fit['worker_sha256']==sha(old/'worker.py')
    assert fit['input_metadata_sha256']==sha(meta_path) and fit['input_npz_sha256']==meta['input_sha256']==sha(Path(meta['input_npz']))
    assert fit['model_npz_sha256']==meta['model_sha256']==d['model_sha256']==sha(Path(meta['model_npz']))
    assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['profiles'])==16
    full=plant['raw'] if name=='retained_plant' else case['full'];prefix=[a[:2*len(a)//3] for a in full]
    z=np.load(meta['input_npz']);assert z['raw'].tolist()==[x for a in prefix for x in a]
    assert z['prev'].tolist()==[x for a in prefix for x in [-1]+a[:-1]] and sum(z['lengths'])==688
    for profile in fit['profiles']:
        C,F=profile['C'],profile['F'];assert sorted(C)==list(range(83)) and len(F)==83 and all(0<=x<26 for x in F)
        assert profile['seed']==case['seed']+profile['restart'] and profile['proposals']==sum(profile['attempts_by_class'])==1000000
        assert all(0<=a<=b for a,b in zip(profile['accepted_by_class'],profile['attempts_by_class']))
        digest=hashlib.sha256(json.dumps(dict(C=C,F=F),sort_keys=True,separators=(',',':')).encode()).hexdigest();assert digest==profile['key_sha256']
        plain=decode(full,C,F);close(model.score(text([a[:2*len(a)//3] for a in plain])),profile['score']);keys_checked+=1
        for part in [False,True]:
            pa,pb=decode(rows,C,F),decode(control,C,F)
            aa=[x for a in pa for x in (a[2*len(a)//3:] if part else a[:2*len(a)//3])]
            bb=[x for a in pb for x in (a[2*len(a)//3:] if part else a[:2*len(a)//3])]
            assert Counter(aa)==Counter(bb)
    chosen=max(range(16),key=lambda i:fit['profiles'][i]['score']['total']);key=fit['profiles'][chosen]
    assert chosen==fit['selected_profile']==record['selected_profile'] and record['C']==key['C'] and record['F']==key['F']
    plain=decode(full,key['C'],key['F']);assert record['plaintext']==dict(zip(d['names'],text(plain)))
    close(record['training'],model.score(text([a[:2*len(a)//3] for a in plain])))
    close(record['reserve'],model.score(text([a[2*len(a)//3:] for a in plain])))
    if name=='retained_plant':
        assert record['training_correct']==sum(x==y for a,b in zip(plain,plant['plain']) for x,y in zip(a[:2*len(a)//3],b[:2*len(a)//3]))
        assert record['reserve_correct']==sum(x==y for a,b in zip(plain,plant['plain']) for x,y in zip(a[2*len(a)//3:],b[2*len(a)//3:]))==92
out=dict(status='PASS',summary_sha256=sha(P/'summary.json'),audit_code_sha256=sha(Path(__file__)),keys_checked=keys_checked,
         terminal_jobs=3,proposals=48000000,control_changed=501,reserved_plant_correct=92,
         prior_trace='Hash-bound512-step receipt reused, not replayed here',scope='Saved keys/scores/outputs/mechanics/control; not every native proposal or global optimum')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
