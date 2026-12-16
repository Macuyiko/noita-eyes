"""Independent replay, exact small projection oracles, selected support audits."""
import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def extract(data,n):
    shapes=set()
    for row in data:
        positions={c:[i for i,v in enumerate(row) if v==c] for c in set(row)}
        for times in positions.values():
            negative=set((-t)%n for t in times)
            if len(negative)>1:shapes.add(min(tuple(sorted((v+phase)%n for v in negative)) for phase in range(n)))
    return sorted(shapes,key=lambda p:(-len(p),p))
def valid(S,pats,n):return all(any(all((v+a)%n in S for v in pat) for a in range(n)) for pat in pats)
def check_projection(r,d):
    train=[row[:2*len(row)//3] for row in d['panels']];pats=extract(train,83)
    assert [list(p) for p in pats]==r['patterns'] and r['exit_code']==0
    assert 'num_workers: 1' in r['parameters'] and 'random_seed: 136' in r['parameters'] and 'max_time_in_seconds: 60' in r['parameters']
    assert len(r['greedy_profiles'])==8
    for profile in r['greedy_profiles']:assert 0 in profile and len(set(profile))==len(profile) and valid(set(profile),pats,83)
    S=r['support']
    if S is None:assert r['status']=='UNKNOWN';return
    assert r['status'] in ('FEASIBLE','OPTIMAL') and 0 in S and 1<=len(S)<=37 and len(S)==len(set(S)) and valid(set(S),pats,83)
    assert len(r['inclusion_witnesses'])==len(pats)
    for pat,a in zip(pats,r['inclusion_witnesses']):assert 0<=a<83 and all((v+a)%83 in S for v in pat)
def root_contradiction(data,S,n):
    # Independent occurrence-wise arc consistency. A contradiction is a sound
    # rejection certificate; survival alone never implies full compatibility.
    Q=[set(range(n)) for _ in range(n)];B=[set(range(n)) for _ in data];Q[0]={0};B[0]={0}
    relations=[(j,c,[t for t,v in enumerate(row) if v==c]) for j,row in enumerate(data) for c in set(row)]
    while True:
        old=[frozenset(d) for d in Q+B];singles=[next(iter(d)) for d in Q if len(d)==1]
        if len(set(singles))!=len(singles):return True
        for c in range(n):
            if len(Q[c])>1:Q[c]-=set(singles)
            if not Q[c]:return True
        for j,c,times in relations:
            pairs=[(q,b) for q in Q[c] for b in B[j] if all((q-b-t)%n in S for t in times)]
            if not pairs:return True
            Q[c]={q for q,b in pairs};B[j]={b for q,b in pairs}
        if old==[frozenset(d) for d in Q+B]:return False
def main():
    bindings=read(P/'bindings.json');report=read(P/'report.json');assert bindings==report['bindings'] and bindings['code_sha256']==sha(P/'run.py') and bindings['protocol_sha256']==sha(P/'PROTOCOL.md') and bindings['preflight_sha256']==sha(P/'preflight.json') and bindings['completion_sha256']==sha(ROOT/'experiments/progressive_identifiability/run.py')
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];cells=0
    for i,k in enumerate([26,37,26,37]):
        d=read(P/f'plant{i}.json');rng=random.Random(136001+i);q=list(range(83));rng.shuffle(q);S=sorted(rng.sample(range(83),k));bases=[rng.randrange(83) for _ in lengths];g=q[0];h=bases[0]
        assert d['key']=={'q':[(v-g)%83 for v in q],'beta':[(v-h)%83 for v in bases],'support':sorted((v+h-g)%83 for v in S)}
        for j,n in enumerate(lengths):
            previous=None
            for t in range(n):
                choices=[v for v in S if previous is None or q.index((v+bases[j]+t)%83)!=previous];code=rng.choice(choices);raw=q.index((code+bases[j]+t)%83)
                assert d['panels'][j][t]==raw and d['codes'][j][t]==(code+h-g)%83;previous=raw;cells+=1
        e=read(P/f'conjugate{i}.json');rename=list(range(83));random.Random(136100+i).shuffle(rename);assert e['panels']==[[rename[c] for c in row] for row in d['panels']]
        for j,row in enumerate(e['panels']):
            for t,c in enumerate(row):assert (e['key']['q'][c]-e['key']['beta'][j]-t)%83==e['codes'][j][t] in e['key']['support'];cells+=1
    pf=read(P/'preflight.json');assert len(pf['cases'])==32 and pf['zero_limit']=='UNKNOWN';masks=0
    for case in pf['cases']:
        pats=extract(case['data'],5);assert [list(p) for p in pats]==case['patterns'];minimum=5
        for mask in range(32):
            if mask&1:
                S={v for v in range(5) if mask>>v&1};masks+=1
                if valid(S,pats,5):minimum=min(minimum,len(S))
        assert minimum==case['minimum'] and case['status']==('INFEASIBLE' if minimum>2 else 'OPTIMAL')
    falsekeys=0
    for item in pf['projected_but_no_shift_completes']:
        data=pf['cases'][item['case']]['data'];S=set(item['support']);assert valid(S,extract(data,5),5)
        for phase in range(5):
            shifted={(v+phase)%5 for v in S}
            for tail in itertools.permutations(range(1,5)):
                q=[0,*tail]
                for beta in range(5):
                    falsekeys+=1
                    assert not all((q[c]-t-(beta if j else 0))%5 in shifted for j,row in enumerate(data) for t,c in enumerate(row))
    completion_count=0;summary=[]
    for result in report['results']:
        r=result['projection'];d=read(P/(r['label']+'.json'));assert r['input_sha256']==sha(P/(r['label']+'.json'));check_projection(r,d)
        train=[row[:2*len(row)//3] for row in d['panels']];keys=[]
        assert len(result['completion'])==(83 if r['support'] is not None else 0)
        for phase,c in enumerate(result['completion']):
            assert c['shift']==phase;S={(v+phase)%83 for v in r['support']};completion_count+=1
            if c['status']=='INFEASIBLE':assert root_contradiction(train,S,83),'Needs a non-root rejection certificate'
            elif c['status']=='UNKNOWN':assert c['reason'] in ('NODE_CAP','MATCHING_EDGE_CAP')
            else:
                assert c['status'] in ('UNIQUE','AMBIGUOUS')
                for key in c['keys']:
                    assert sorted(key['q'])==list(range(83)) and key['q'][0]==key['beta'][0]==0 and set(key['support'])==S
                    assert all((key['q'][v]-key['beta'][j]-t)%83 in S for j,row in enumerate(train) for t,v in enumerate(row));keys.append(key)
        chosen=min(keys,key=lambda k:(k['q'],k['beta'],k['support'])) if keys else None;assert result['selected_key']==chosen
        suffix=sum((chosen['q'][v]-chosen['beta'][j]-t)%83==d['codes'][j][t] for j,row in enumerate(d['panels']) for t,v in enumerate(row) if t>=2*len(row)//3) if chosen else None
        assert suffix==result['suffix_correct'] and result['recovery_pass']==(chosen==d['key'] and suffix==348) and result['planted_support_size']==len(d['key']['support'])
        summary.append({'label':r['label'],'status':r['status'],'selected_support_size':len(r['support']) if r['support'] else None,'planted_support_size':len(d['key']['support']),'completion_statuses':{s:sum(c['status']==s for c in result['completion']) for s in ('INFEASIBLE','UNKNOWN','UNIQUE','AMBIGUOUS')},'recovery_pass':result['recovery_pass']})
    assert not report['results'][-1]['recovery_pass'] or len(report['results'])==8
    result=report['results'][0];r=result['projection'];d=read(P/(r['label']+'.json'));damaged=0
    for which in range(3):
        bad=copy.deepcopy(r)
        if which==0:bad['patterns'].append([0,1])
        elif which==1:bad['greedy_profiles'][0]=[]
        elif bad['support'] is not None:bad['support']=[]
        else:bad['status']='INFEASIBLE'
        try:check_projection(bad,d)
        except AssertionError:damaged+=1
    assert damaged==3
    audit={'status':'PASS_BLIND_SUPPORT_PROJECTION_SOURCE_AND_COMPLETION_AUDIT','summary':summary,'source_cells':cells,'tiny_support_masks':masks,'false_projection_gauged_keys':falsekeys,'completion_checks':completion_count,'damage_cases':damaged,'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__)}
    (P/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
