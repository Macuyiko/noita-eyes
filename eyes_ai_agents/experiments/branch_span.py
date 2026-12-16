import branch_extend as ex
from branch_pin import *
f=Path(__file__)
ties=trim()
assert len(ties)==123 and set(old)<=set(ties)
ss=set(schedules())
flags=[e for e in ss if all((a in e)==(b in e)for a,b in ties)]
kept=probe(ss,ties)
counts=[len(ss),len(flags),len(kept)]
print(counts,flush=True)
gap={('W1',i)for i in range(60,64)}
assert all(len(e&gap)==1 and not any(('W1',i)in e for i in range(90,94))for e in kept)
freq=Counter(next(iter(e&gap))[1]for e in kept)
print(freq)
controls={}
for run in ('branch_pin','branch_triple'):
    buf=json.loads(f.with_name(run+'.json').read_bytes())
    for i in range(60,64):
        v=buf[str(i)];o=v['key'];extra=audit(o,i)
        assert json.loads(json.dumps(extra))==v['extra'] and sha(o['key'])==o['digest']
        e=frozenset((k,j)for k,vv in events_of(o).items()if k in ('W1','E1','E2')for j in vv if j>=25)
        assert e in kept and probe([e],ties+extra)
        w=o['inputs']['W1']
        miss=[j for j in range(60,64)if w[j-1]!=w[j+29]]
        if run=='branch_triple':assert miss==[i]
        controls[run+str(i)]=dict(key_sha256=o['digest'],miss=miss)
rng=random.Random(2224)
perm=rng.sample(range(83),83)
ex.D={k:[perm[c]for c in row]for k,row in D.items()}
assert probe(ss,ties)==kept
ex.D=D
edges={}
for name,(k,i,l,j,n)in windows.items():
    if name=='H3':continue
    edges[name]=[(z,len(probe(kept,ties+[p])))for z in range(n)if (p:=((k,i+z),(l,j+z)))not in ties]
print(edges)
files=[C]+[f.with_name(s)for s in ('branch_span.py branch_extend.py branch_pin.py branch_pin.json branch_triple.py branch_triple.json branch_joint.cpp branch_eleven.py branch_verify.py branch_proof.py branch_check.py branch_phase.py branch_min.py phrase_gap.cpp phrase_gap.py').split()]
f.with_suffix('.json').write_text(json.dumps(dict(coordinates='zero-based raw, header included, bodies [1,end), edge offsets relative to original windows',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in files},counts=counts,dates=freq,keys=controls,edges=edges,ties=ties),indent=2))
