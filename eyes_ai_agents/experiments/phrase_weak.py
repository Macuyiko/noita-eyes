from phrase_wheel import *
import phrase_offset as mod
H=Z.with_suffix('.json')
J=Path(__file__)
mod.W=w
ms=[sum(1<<(h-24)for h in m)for m,x in zip(M,json.loads(H.read_text())['result'])if x=='open']
def batch(cases):
    out=subprocess.check_output([J.parents[1]/'tmp/phrase_offset.exe'],input=(str(len(cases))+'\n'+'\n'.join(cases)+'\n').encode()).decode().splitlines()
    assert len(out)==len(cases)
    return [x.split()for x in out]
rng=random.Random(2221)
cases=[];pairs=[]
for m in rng.sample(ms,64):
    a,b=sorted(rng.sample(range(1,83),2))
    state0=rng.sample(range(83),83);heads=[rng.randrange(83)for _ in range(171)]
    rows={}
    for k,line in w.items():
        state=state0[:];rows[k]=[]
        for h in line:
            rows[k].append(state[heads[h]])
            if mod.act(m,h):state=state[83-b:83-b+a]+state[:83-b]+state[83-b+a:]
            state=state[-1:]+state[:-1]
    cases.append(mod.dump(m,rows,(0,a,b)));pairs.append([f'0,{a},{b}'])
assert batch(cases)==pairs
out=[]
for j in range(0,len(ms),256):
    out.extend(batch([mod.dump(m,mod.R)for m in ms[j:j+256]]))
print(len(ms),sum(map(len,out)),sum(bool(x)for x in out))
J.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,Q,P,S,Z,H,J,mod.P,mod.P.with_suffix('.cpp'))},raw='zero based [1,end) W1 E2 E1',survive=out)))
