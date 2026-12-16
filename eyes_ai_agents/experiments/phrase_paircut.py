import phrase_offset as mod
from phrase_fold import *
import subprocess,collections
P=Path(__file__)
W=mod.W={k:w[24:]for k,w in words(None).items()}
R={k:D[k][25:] for k in W}
def batch(cases):
    out=subprocess.check_output([P.parents[1]/'tmp/phrase_offset.exe'],input=(str(len(cases))+'\n'+'\n'.join(cases)+'\n').encode()).decode().splitlines()
    assert len(out)==len(cases)
    return [x.split()for x in out]
masks=[sum(1<<j for j in g)for i in range(4)for g in itertools.combinations(range(56),i)]
rng=random.Random(2219)
cases=[];pairs=[]
for m in rng.sample(masks,64):
    a,b=sorted(rng.sample(range(1,83),2))
    state0=rng.sample(range(83),83);heads=[rng.randrange(83)for _ in range(87)]
    rows={}
    for k,w in W.items():
        state=state0[:];rows[k]=[]
        for h in w:
            rows[k].append(state[heads[h]])
            if mod.act(m,h):state=state[83-b:83-b+a]+state[:83-b]+state[83-b+a:]
            state=state[-1:]+state[:-1]
    cases.append(mod.dump(m,rows,(0,a,b)));pairs.append([f'0,{a},{b}'])
assert batch(cases)==pairs
survive={};bad=0
for start in range(0,len(masks),512):
    ms=masks[start:start+512];cases=[mod.dump(m,R)for m in ms]
    bad+=sum(x.startswith('-')for x in cases)
    sol=batch(cases)
    survive.update({m:r for m,r in zip(ms,sol)if r})
    if start%4096==0:print(start,bad,len(survive),flush=True)
print(len(masks),bad,len(survive),sum(map(len,survive.values())))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:digest(p)for p in (C,P,mod.P,mod.P.with_suffix('.cpp'),P.with_name('phrase_fold.py'))},raw='zero based [25,end) W1 E2',planted=pairs,total=len(masks),inconsistent=bad,survive=survive)))
