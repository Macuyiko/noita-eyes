import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def sign(p):
    seen=set();cycles=0
    for a in range(len(p)):
        if a in seen:continue
        cycles+=1;x=a
        while x not in seen:seen.add(x);x=p[x]
    return (len(p)-cycles)%2


def action(p,pair):
    mapped=tuple(p[x] for x in pair)
    return tuple(reversed(mapped)) if sign(p) else mapped


def validate(maps,chart,actions):
    assert len(set(map(tuple,chart.values())))==len(chart)
    n=len(actions[0]);assert all(len(q)==2 and 0<=q[0]<n and 0<=q[1]<n and q[0]!=q[1] for q in chart.values())
    for m,p in zip(maps,actions):
        assert sorted(p)==list(range(n))
        for c,d in m.items():assert action(p,chart[c])==tuple(chart[d])


def prototype():
    n=4;heads=list(itertools.permutations(range(n)));ops=[('pair',i,j) for i,j in itertools.permutations(range(1,n),2)]+[('diag',i) for i in range(1,n)]+[('aux',i) for i in range(2)]
    def step(head,op):
        pos=[head.index(x) for x in range(n)];old=pos[:]
        if op[0]=='aux':return op,pos
        i=op[1];x=pos.index(i);pivot=pos.index(0)
        if op[0]=='pair':
            j=op[2];y=pos.index(j);eye=(x,y) if not sign(pos) else (y,x)
            pos[x],pos[y],pos[pivot]=0,i,j
        else:eye=(x,x);pos[x],pos[pivot]=0,i
        pos=[2 if z==1 else 1 if z==2 else z for z in pos]
        decoded=(old.index(i),old.index(op[2])) if op[0]=='pair' else (old.index(i),)*2
        assert (eye[::-1] if sign(old) else eye)==decoded
        return eye,pos
    covariance=0;taboo=0;auxdoubles=0
    for h,k in itertools.product(heads,repeat=2):
        rel=[k[h.index(x)] for x in range(n)]
        for op in ops:
            eye,a=step(h,op);other,b=step(k,op)
            expected=eye if op[0]=='aux' else action(rel,eye)
            assert other==expected
            assert all(b[rel[x]]==a[x] for x in range(n));covariance+=1
    for h in heads:
        for op in ops:
            eye,pos=step(h,op);after=[pos.index(i) for i in range(n)]
            if op[0]=='aux':assert step(after,op)[0]==eye;auxdoubles+=1;continue
            for nextop in ops:
                if nextop[0]==op[0]:assert step(after,nextop)[0]!=eye;taboo+=1
    return dict(covariance_steps=covariance,normal_diagonal_no_double_checks=taboo,auxiliary_doubles=auxdoubles)


def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['complete']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    sources=json.loads((HERE/'sources.json').read_bytes());assert sha(HERE/'sources.json')==r['sources_sha256']
    for record in r['mechanics']['cycle_inventory']:
        p=[]
        for size in record['part']:
            for i in range(size):p.append(len(p)-i+(i+1)%size)
        assert sign(p)==record['odd']
        fixed=sum(action(p,q)==q for q in itertools.permutations(range(9),2));assert fixed==record['fixed']
    tiny=[];perms=list(itertools.permutations(range(3)));pairs=list(itertools.permutations(range(3),2))
    for item in r['tiny']:
        maps=[{int(k):v for k,v in m.items()} for m in item['maps']]
        count=sum(all(any(all(action(p,chart[x])==chart[y] for x,y in m.items()) for p in perms) for m in maps) for chart in itertools.permutations(pairs))
        assert count==item['charts'];tiny.append(count)
        f=item['fit'];assert sha(HERE/(f['name']+'.log'))==f['log_sha256']
        if 'chart' in f:validate(maps,{int(k):v for k,v in f['chart'].items()},f['actions'])
        assert ('chart' in f)==bool(count)
    for i,s in enumerate(sources):
        maps=[{int(k):v for k,v in m.items()} for m in s['maps']]
        validate(maps,dict(enumerate(s['chart'])),s['actions'])
        if i<len(r['phases']):
            f=r['phases'][i];assert f['workers']==16 and f['budget']==120
            if 'chart' in f:validate(maps,{int(k):v for k,v in f['chart'].items()},f['actions'])
            assert sha(HERE/(f['name']+'.log'))==f['log_sha256']
    if r['actual'] is not None:
        raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
        labels=set(r['actual_labels']);assert len(labels)==68
        maps=[{x:y for x,y in zip(raw[a][s:e],raw[b][t:t+e-s]) if x in labels} for a,s,e,b,t in WINDOWS]
        assert maps==[{int(k):v for k,v in m.items()} for m in r['actual_maps']]
        f=r['actual'];assert f['workers']==16 and f['budget']==180
        if 'chart' in f:
            validate(maps,{int(k):v for k,v in f['chart'].items()},f['actions'])
            assert any(sign(p) for p in f['actions'][:-1]) # Otherwise N739ordinary representation would also fit.
        assert sha(HERE/'actual.log')==f['log_sha256']
    for f in r['phases']+([r['actual']] if r['actual'] else []):
        log=(HERE/(f['name']+'.log')).read_text();assert f['search_start_lines']==[line for line in log.splitlines() if 'Starting search at' in line]
        if 'parities' in f:assert f['parities']==list(map(sign,f['actions']))
    matched=json.loads((HERE/'matched_controls.json').read_bytes());msources=json.loads((HERE/'matched_sources.json').read_bytes())
    assert sha(HERE/'matched_sources.json')==matched['sources_sha256']
    assert sha(HERE/'matched_controls.py')==matched['script_sha256'] and sha(HERE/'CONTROL_ADDENDUM.md')==matched['addendum_sha256']
    for s,f in zip(msources,matched['fits']):
        maps=[{int(k):v for k,v in m.items()} for m in s['maps']];validate(maps,dict(enumerate(s['chart'])),s['actions'])
        assert f['workers']==16 and f['budget']==180
        if 'chart' in f:validate(maps,{int(k):v for k,v in f['chart'].items()},f['actions'])
        assert sha(HERE/(f['name']+'.log'))==f['log_sha256']
        if 'parities' in f:assert f['parities']==list(map(sign,f['actions']))
    out=dict(status='PASS',tiny_valid_chart_counts=tiny,prototype=prototype(),matched_control_statuses=[f['status'] for f in matched['fits']],
             matched_controls_sha256=sha(HERE/'matched_controls.json'),result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             scope='Independent cycle-parity action/oracles/prototype inverse-position covariance/raw-map/witness/log audit; no native UNSAT proof or full Eyes key')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
