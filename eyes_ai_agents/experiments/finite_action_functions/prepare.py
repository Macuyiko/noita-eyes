import hashlib,itertools,json,random
from pathlib import Path
from encoding import solve
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def replay(text,deck,perms):
    out=[]
    for c in text:deck=[deck[p] for p in perms[c]];out.append(deck[0])
    return out

def oracle(job):
    n=job['degree'];alphabet=sorted(set(''.join(job['plain'].values())));ps=list(itertools.permutations(range(n)))
    assert len(job['plain'])==1
    name=next(iter(job['plain']));text=job['plain'][name];raw=job['raw'][name]
    for choices in itertools.product(ps,repeat=len(alphabet)):
        if len({p[0] for p in choices})!=len(alphabet):continue
        permutations=dict(zip(alphabet,choices))
        for deck in ps:
            if replay(text,list(deck),permutations)==raw:return True
    return False

def validate_sat(job,result):
    n=job['degree'];assert len({p[0] for p in result['permutations'].values()})==len(result['permutations'])
    for table in [*result['permutations'].values(),*result['frames'].values(),*result['initials'].values()]:assert sorted(table)==list(range(n))
    for name,text in job['plain'].items():assert replay(text,result['initials'][name],result['permutations'])==job['raw'][name]

def plant(shapes,seed):
    rng=random.Random(seed);alphabet='abcdefghi';heads=rng.sample(range(1,83),9);perms={}
    for c,head in zip(alphabet,heads):
        rest=[p for p in range(83) if p!=head];rng.shuffle(rest);perms[c]=[head]+rest
    plain={};initials={};full={}
    for name,length in shapes.items():
        text=''.join(rng.choice(alphabet) for _ in range(length-1));deck=rng.sample(range(83),83)
        plain[name]=text;initials[name]=deck;full[name]=[rng.randrange(83)]+replay(text,deck,perms)
    key=dict(permutations=perms,initials=initials)
    return dict(seed=seed,key=key,key_sha256=sha(canonical(key)),plain=plain,full=full)

def main():
    assert not (P/'inputs.json').exists();corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());full=corpus['full'];assert sum(map(len,full.values()))==1036
    rng=random.Random(361800);tiny=[]
    for index in range(24):
        n=2+index%3;text=''.join(rng.choice('ab') for _ in range(4+index%3));raw=[rng.randrange(n) for _ in text]
        job=dict(degree=n,plain={'toy':text},raw={'toy':raw},timeout_ms=5000);expected=oracle(job);answer=solve(job)
        assert answer['status']!='UNKNOWN' and (answer['status']=='SAT')==expected
        if answer['status']=='SAT':validate_sat(job,answer)
        tiny.append(dict(job=job,expected=expected,result=answer))
    for raw,expected in [([0,1,2,0],True),([0,0,1,2],False)]:
        job=dict(degree=3,plain={'toy':'aaaa'},raw={'toy':raw},timeout_ms=5000);assert oracle(job)==expected;answer=solve(job);assert (answer['status']=='SAT')==expected
        if expected:validate_sat(job,answer)
        tiny.append(dict(job=job,expected=expected,result=answer))
    (P/'preflight.json').write_bytes(canonical(dict(cases=tiny))+b'\n')
    shapes={name:len(row) for name,row in full.items()};sources=[plant(shapes,361001+i) for i in range(2)];jobs=[]
    for i,source in enumerate(sources):jobs.append(dict(name=f'source{i}',kind='fresh_known_answer',payload=dict(degree=83,plain=source['plain'],raw={n:r[1:] for n,r in source['full'].items()},timeout_ms=30000)))
    pp=R/'experiments/book_arbitrary_iv/result.json';rp=R/'experiments/return_word_folding/result.json';prior=json.loads(pp.read_bytes());returns=json.loads(rp.read_bytes())
    ci_path=R/'experiments/omission_actual/inputs.json';ci=json.loads(ci_path.read_bytes());control=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    oldselected=[c for c in returns['cases'] if c['result']['status']=='NO_FORCED_CONTRADICTION'];assert len(oldselected)==2
    for selected in oldselected:
        source=next(c for c in prior['cases'] if (c['name'],c['profile'])==(selected['name'],selected['profile']))
        data=full if source['name']=='actual' else control;name=source['name']+'_'+source['profile']
        jobs.append(dict(name=name,kind='frozen_exploratory',old_name=source['name'],profile=source['profile'],payload=dict(degree=83,plain=source['result']['passages'],raw={n:r[1:] for n,r in data.items()},timeout_ms=30000)))
    paths=[corpuspath,pp,rp,ci_path,R/'experiments/degree83_distinguishability/result.json',R/'experiments/word_feedback/runtime.py',P/'PLAN.md',P/'encoding.py',P/'prepare.py',P/'worker.py',P/'driver.py']
    inputs=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p.read_bytes()) for p in paths},sources=sources,jobs=jobs,preflight_sha256=sha((P/'preflight.json').read_bytes()))
    (P/'inputs.json').write_bytes(canonical(inputs)+b'\n')
    for job in jobs:(P/(job['name']+'.job.json')).write_bytes(canonical(job['payload'])+b'\n')
    print(json.dumps(dict(tiny_cases=len(tiny),tiny_sat=sum(c['expected'] for c in tiny),jobs=[dict(name=j['name'],letters=len(set(''.join(j['payload']['plain'].values()))),body_cells=sum(map(len,j['payload']['raw'].values()))) for j in jobs])),flush=True)

if __name__=='__main__':main()
