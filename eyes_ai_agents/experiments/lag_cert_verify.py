from lag_native import *
f=Path(__file__)
def path(name,ext='.json'):return f.with_name('lag_'+name+ext)
def data(name):return json.loads(path(name).read_bytes())
a=data('native')
assert [r[0]for r in a]==json.loads(json.dumps(list(pins())))
assert [i for i,r in enumerate(a)if r[1]=='False']==[1,4,5]
assert [i for i,old,r,_ in data('native_run')if r=='False']==list(range(1,8))
assert data('forward')[0]=='False'
assert [(i,q) for i,q,_ in data('partition')]==[(i,'False')for i in range(3)]
assert [i for i,q,_ in data('last') if q=='False']==[4]
assert [i for i,q,_ in data('chain') if q=='False']==[2,3]
assert [p for p,q,_ in data('second') if q=='False']==[[k,t,h]for k,t in [('W3',11),('W2',12)]for h in (2,4,5)if (k,h)!=('W3',4)]
assert [p for p,q,_ in data('third')if q=='False']==[[x,k,t,2]for x in (2,4)for k,t in [('E3',12),('W2',11)]]
assert len(data('cert'))==12 and sum(q[2]for q in data('cert'))>0
files=[C,f,Path('experiments/branch_min.py'),Path('experiments/branch_phase.py'),path('dense','.py'),path('dense_verify','.py')]
for name in 'native native_run last chain second third forward partition check_routes unified cert'.split():
    files.extend([path(name),path(name,'.py')])
result=dict(scope='all nine raw zero-based header-inclusive [1,40), common reset at 1',leaves=19,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})
f.with_suffix('.json').write_text(json.dumps(result,indent=2))
print(result['leaves'],result['hashes']['corpus.json'])
