from hold2_sched import *
src=Path(__file__)
def f(n):return src.with_name('hold2_'+n)
def load(n):return json.loads(f(n+'.json').read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
grid=load('pack')
v=load('verify')
assert len(grid['pairs'])==len(v['counts'])==84
assert sum(v['all'])==329632 and min(v['all'])==75 and max(v['all'])==84
assert v['counts'][4]['pair']==[1,42] and sum(v['counts'][4]['bins'].values())==4096
for k,h in v['hashes'].items():assert sha(f('grid')/(k+'.bin'))==h
m={(k,t):i for i,g in enumerate(grid['groups'])for a,t,x in g for k in [['W1','E2','E4','W4'][a]]}
assert len(m)==92 and all(m[x]==m[y]for x,y in ties)
assert set(m)==set(sum(ties,()))|{x for i in range(40,52) for x in col(i)}
assert len(set(sum(ties,())))==80
assert len(set(T[u]for u in m))==49
for i in range(40,52):
 for k,t in col(i):
    assert grid['clocks'][['W1','E2','E4','W4'].index(k)][t]==i-40
assert sum(load('bridge3')['stats'].values())==329632 and not load('bridge3')['winners']
assert set(load('bridge3')['stats'])=={'impossible','above41','rejected'}
for n,b in load('bridge_control'):assert b<=int(n)
for k in range(41,47):
 r=load('half')[6+k-41][2]if k<43 else load(('range_'if k<46 else 'more_')+str(k))[1]
 assert r=='False'
for k,item in load('full').items():
 assert int(k)==item['used']
 for name,(tp,bs)in item['tapes'].items():
    deck=item['deck'][:];rot=0;ct=[]
    for h,c in zip(tp,bs):
        assert item['classes'][str(h)]==int(c)
        pos=(rot+h)%82;ct.append(deck[pos])
        deck[pos],deck[82]=deck[82],deck[pos]
        rot=(rot+1+41*int(c))%82
    assert ct==D[name][1:]
 for (k1,t),(k2,u) in ties:assert item['tapes'][k1][0][t-1]==item['tapes'][k2][0][u-1]
print('Checks passed')
paths=[src,C,file,file.with_suffix('.json'),f('grid.log'),f('grid')/'66.bin']
for prefix in ['pack','verify','bridge','more','range','full','half']:
 paths.extend(q for q in src.parent.glob('hold2_'+prefix+'*') if q.is_file())
out=dict(scope='raw zero-based header-inclusive [1,end), common reset',caps={h:sum(c for k,c in v['hist'].items()if int(k)<=h)for h in (20,22,24,26,30,37,41)},hashes={v.name:sha(v) for v in paths})
src.with_suffix('.json').write_text(json.dumps(out,indent=2))

