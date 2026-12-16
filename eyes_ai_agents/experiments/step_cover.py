from step_three import *
import step_cube,step_loop,step_audit,step_fast,step_focus
Q=Path(__file__)
files=[Q,source,Z,B,B.with_name('fresh_clock.py'),step_cube.B,step_loop.Q,step_audit.Q,step_fast.B,step_focus.B]
cases={};controls=0;unknown=[]
targets=[Q.with_name(n+'.json')for n in ['step_three','step_fast_check','step_fast_sweep','step_audit_ctrl','step_loop']]+sorted(Q.parent.glob('step_focus_*.json'))+sorted(Q.parent.glob('step_cube_*.json'))
for p in targets:
    data=json.loads(p.read_bytes())
    for name,digest in data['hashes'].items():
        assert any(f.name==name and sha(f.read_bytes())==digest for f in files),name
    if p.stem=='step_loop':
        assert len(data['results'])==164 and sum(x[3]==0 for x in data['results'])==64
        continue
    for r in data['results']:
        d,sign,start,ctrl,cap,*extra=r['job']
        if ctrl:
            assert r['status']=='True';controls+=1
        elif r['status']=='False':
            branch=extra[0] if extra else ''
            cases.setdefault((d,sign,start),{})[branch]=p.name
        else:
            assert r['status']=='None'
            unknown.append(r['job'])
def covered(branches):
    depth=max(map(len,branches),default=0)
    return all(any(''.join(bits).startswith(b)for b in branches)for bits in product('01',repeat=depth))
gaps=[k for k in product(range(1,42),[-1,1],[0,1])if not covered(cases.get(k,{}))]
print('controls',controls,'caps',len(unknown),'gaps',gaps)
for k in gaps:print(k,cases.get(k))
print('capped branches',[x for x in unknown if len(x)>5])
if not gaps:
    assert len(cases)==164
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes())for x in files+targets},coordinates='all nine raw0/1 full to end, 60 weak ties, guard, E1 E4 header split',controls=controls,caps=unknown,cases=sorted([*k,v]for k,v in cases.items())))+'\n')
