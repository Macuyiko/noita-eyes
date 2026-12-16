import collections,hashlib,importlib.util,itertools,json,math,random
from pathlib import Path
from encoding import solve
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def encode(text,deck,perms):
    out=[]
    for c in text:deck=[deck[p] for p in perms[c]];out.append(deck[0])
    return out

def normalize(plain,perms,initials,reference):
    n=len(next(iter(initials.values())));Q=[initials[reference][perms[plain[reference][0]][j]] for j in range(n)];u=Q[0]
    S=list(range(n));S[0],S[u]=S[u],S[0];h=[S[x] for x in Q];inv=[h.index(i) for i in range(n)];assert h[0]==0
    newp={c:[h[p[inv[j]]] for j in range(n)] for c,p in perms.items()};newd={name:[deck[inv[j]] for j in range(n)] for name,deck in initials.items()}
    assert [newd[reference][newp[plain[reference][0]][j]] for j in range(n)]==S
    return newp,newd,h

def gauge_preflight():
    result=[]
    for n in (2,3,4):
        tables=list(itertools.permutations(range(n)));counts=collections.Counter();digest=hashlib.sha256();cases=0;plain=dict(A='abba',B='baab')
        for a,b in itertools.product(tables,repeat=2):
            if a[0]==b[0]:continue
            perms=dict(a=list(a),b=list(b))
            for A,B in itertools.product(tables,repeat=2):
                initial=dict(A=list(A),B=list(B));newp,newd,h=normalize(plain,perms,initial,'A')
                before=[encode(plain[name],initial[name],perms) for name in ('A','B')];after=[encode(plain[name],newd[name],newp) for name in ('A','B')];assert before==after
                oldflat=tuple(a)+tuple(b)+tuple(A)+tuple(B);flat=tuple(newp['a']+newp['b']+newd['A']+newd['B']);counts[flat]+=1;cases+=1
                digest.update(bytes(oldflat+flat+tuple(before[0]+before[1])))
        assert set(counts.values())=={math.factorial(n-1)}
        result.append(dict(degree=n,physical_keys=cases,normalized_keys=len(counts),orbit_size=math.factorial(n-1),digest=digest.hexdigest()))
    assert sum(c['physical_keys'] for c in result)==249704
    return result

def reference(raw,names):return max(names,key=lambda name:(len(set(raw[name])),-names.index(name)))

def plant(shapes,seed):
    rng=random.Random(seed);alphabet='abcdefghi';heads=rng.sample(range(1,83),9);perms={}
    for c,head in zip(alphabet,heads):
        rest=[p for p in range(83) if p!=head];rng.shuffle(rest);perms[c]=[head]+rest
    plain={};initials={};full={}
    for name,length in shapes.items():
        text=''.join(rng.choice(alphabet) for _ in range(length-1));deck=rng.sample(range(83),83);plain[name]=text;initials[name]=deck;full[name]=[rng.randrange(83)]+encode(text,deck,perms)
    ref=reference({name:r[1:] for name,r in full.items()},list(shapes));np,nd,h=normalize(plain,perms,initials,ref)
    assert all(encode(plain[n],nd[n],np)==full[n][1:] for n in plain)
    key=dict(permutations=perms,initials=initials);normalized=dict(permutations=np,initials=nd)
    return dict(seed=seed,key=key,key_sha256=sha(canonical(key)),normalized=normalized,normalized_key_sha256=sha(canonical(normalized)),gauge=h,reference_panel=ref,plain=plain,full=full)

def main():
    assert not (P/'inputs.json').exists();gauge=gauge_preflight();print('Gauge exhaustive PASS',gauge,flush=True)
    spec=importlib.util.spec_from_file_location('independent_finite_audit',R/'experiments/finite_action_functions/check.py');checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    oldpre=json.loads((R/'experiments/finite_action_functions/preflight.json').read_bytes());tiny=[]
    for item in oldpre['cases']:
        job=dict(item['job']);job['reference_panel']=next(iter(job['plain']));answer=solve(job)
        assert answer['status']!='UNKNOWN' and (answer['status']=='SAT')==item['expected']
        if answer['status']=='SAT':checker.sat(job,answer)
        tiny.append(dict(job=job,expected=item['expected'],result=answer))
    (P/'preflight.json').write_bytes(canonical(dict(gauge=gauge,tiny=tiny))+b'\n')
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());full=corpus['full'];assert sum(map(len,full.values()))==1036;shapes={n:len(full[n]) for n in corpus['names']}
    sources=[plant(shapes,362001+i) for i in range(2)];jobs=[]
    for i,source in enumerate(sources):jobs.append(dict(name=f'source{i}',kind='fresh_known_answer',payload=dict(degree=83,plain=source['plain'],raw={n:r[1:] for n,r in source['full'].items()},timeout_ms=30000,reference_panel=source['reference_panel'])))
    oldinputs=json.loads((R/'experiments/finite_action_functions/inputs.json').read_bytes())
    for oldjob in oldinputs['jobs'][2:]:
        job=json.loads(json.dumps(oldjob));job['payload']['reference_panel']=reference(job['payload']['raw'],corpus['names']);jobs.append(job)
    paths=[corpuspath,R/'experiments/finite_action_functions/encoding.py',R/'experiments/finite_action_functions/check.py',R/'experiments/finite_action_functions/inputs.json',R/'experiments/finite_action_functions/preflight.json',R/'experiments/word_feedback/runtime.py',P/'PLAN.md',P/'encoding.py',P/'prepare.py',P/'worker.py',P/'driver.py']
    inputs=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p.read_bytes()) for p in paths},sources=sources,jobs=jobs,preflight_sha256=sha((P/'preflight.json').read_bytes()))
    (P/'inputs.json').write_bytes(canonical(inputs)+b'\n')
    for job in jobs:(P/(job['name']+'.job.json')).write_bytes(canonical(job['payload'])+b'\n')
    print(json.dumps(dict(tiny_cases=len(tiny),jobs=[dict(name=j['name'],reference=j['payload']['reference_panel']) for j in jobs])),flush=True)

if __name__=='__main__':main()
