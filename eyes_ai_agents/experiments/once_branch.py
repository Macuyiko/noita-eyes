import once_rank as o
from once_rank import *
Z=Path(__file__)
grp=['E3','E4','W4','E5']
assert len({D[k][0] for k in grp})==4
assert len({tuple(D[k][1:9]) for k in grp})==1
def check(k,upper,lower,back1,back2):
    # upper and lower read same label one ordinary tick apart.
    # back1 re-reads the upper label; back2 re-reads label 64 or 48.
    card=lambda u:D[u[0]][u[1]]
    assert card(upper)==card(lower)==card(back1)
    assert lower[1]==upper[1]+1
    assert card(back2) in (48,64)
    a=upper[1]-back1[1]
    b=(33 if card(back2)==64 else 28)-back2[1]
    assert abs(a-b)==1 and max(a,b)!=0
    return k,a,b
assert D['E2'][33]==D['E2'][47]==64 and D['E2'][29]==D['W1'][42]==48
assert (('W1',42),('E2',47)) in eq
early=[check(k,('W1',7),(k,8),('W1',25),('E2',50)) for k in grp]
early+=[check('W2',('E2',23),('W2',24),('E2',36),('W1',42)),check('W3',('W3',35),('E2',36),('E2',53),('E2',50))]
def proofs(ks):
    by=defaultdict(list)
    for k in ks:
        for i,c in enumerate(D[k]):
            if i>=8:by[c].append((k,i))
    reads=[]
    for c,us in by.items():
        for u,v in itertools.permutations(us,2):
            if (v[1]-u[1])%83!=1:continue
            for w in us:reads.append(((u[1]-w[1])%83,c,u,v,w))
    return min((max(pos[1] for r in (x,y) for pos in r[2:]),x,y)
        for x,y in itertools.permutations(reads,2) if x[0] and (x[0]-y[0])%83==1)
late={','.join(ks):proofs(ks) for ks in itertools.combinations(grp,3)}
print(early,late)
assert max(v[0] for v in late.values())==102
# Independent difference graph uses no late alignment links.
old=o.eq
o.eq=[]
for group,(end,x,y) in late.items():
    ks=group.split(',')
    for t in range(1,8):
        o.D={k:D[k][:end+1]for k in ks}
        assert screen({k:t for k in ks})!='ok'
o.D=D;o.eq=old
f=Z.with_name('weak_gap.json')
for j in json.loads(f.read_bytes())['results']:
    if 'key' in j:assert screen(dict(zip(['W1','E2'],j['ab'])))=='ok'
# Synthetic valid shared trajectories, varying header trigger and ordinary bad pair.
rng=random.Random(2198)
for trial in range(200):
    root=rng.sample(range(83),83)
    p=rng.sample(range(83),83);j=p.index(1);p[0],p[j]=1,p[0]
    H=[0,5,6]+list(range(8,83,2))
    assert sum((h-1 if h else p[0]) in H for h in H)==1
    o.eq=[];o.D={};ev={}
    for k in grp:
        deck=root.copy();row=o.D[k]=[];t=ev[k]=rng.randrange(len(D[k])+1)
        for i in range(len(D[k])):
            h=0 if i==t else rng.choice(H[1:])
            row.append(deck[h])
            deck=deck[1:]+deck[:1] if h else [deck[p.index(z)] for z in range(83)]
    assert screen(ev)=='ok'
o.D=D;o.eq=old
src=Z.with_name('once_rank.json')
surv=json.loads(src.read_bytes())['results']
files=[Z,C,f,src,Z.with_name('once_rank.py'),Z.with_name('fresh_clock.py')]
Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='raw0 header-inclusive; early W1 through 42 E2 through 53. Late triples from 8 through end inclusive',early=early,late=late,seed=2198,controls=200,screen=len(surv),affected=sum(a>42 and b>50 for a,b in surv)))+'\n')

