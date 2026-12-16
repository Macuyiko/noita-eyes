from rotation_lower import *
p=Path(__file__)
data=json.loads(CORPUS.read_bytes())['full']
w,o=setup(data)
target=('H3',28)
assert o[target]==(('E4',96),('W4',99))
assert all(x not in o[target] for pair in w.values() for x in pair)
eq=system(data,w|o)
single=[k for k in o if collision(eq,[*w,k])]
assert single==[target]
# Independent derivation via consecutive paired offsets and rectangle composition.
def delta(k,t):
    (a,i),(b,j)=w[k,t]
    return (data[a][i],data[b][j])
chains=[('H5',[1,2,15,16,13,12,21,22]),('H3',[26,27]),('H6',[12,11,20,21])]
for k,ts in chains:
    for t,u in zip(ts,ts[1:]):
        assert abs(t-u)==1 or delta(k,t)==delta(k,u)
assert [(delta(k,ts[0]),delta(k,ts[-1])) for k,ts in chains]==[((21,40),(26,16)),((26,21),(57,5)),((17,57),(67,42))]
assert [delta(k,t) for k,t in [('H1',18),('W1S',18),('H3',29)]]==[(10,5),(26,67),(40,67)]
# At W1[51], W1[81], E2[56], E2[91], three edges imply the fourth
# also at E2[57], E2[92] since the three equal advances preserve phases.
assert (w['H5',22],w['W1S',18],w['H6',21])==((('W1',51),('E2',56)),(('W1',51),('W1',81)),(('W1',81),('E2',91)))
def vec(*terms):
    v=[0]*83
    for a,b in terms:v[a]+=1;v[b]-=1
    return v
# 40 + 57 = 16 + 5 ; 17 - 57 = 67 - 42 ; 16 - 42 = 10 - 5
assert vec((40,21),(26,16),(21,26),(57,5),(17,57),(42,67),(16,42),(5,10))==vec((40,67),(17,10))
survive=[]
for x in range(83):
    masked=data|{'E4':data['E4'][:96]+[x]+data['E4'][97:]}
    trial=system(masked,w|{target:o[target]})
    if not collision(trial,trial):survive.append(x)
assert survive==[10]
eq['same_rate']=[{57:1,5:82,40:82,67:1}]
assert not collision(eq,[*w,'same_rate'])
out=dict(single=single,chains=chains,coordinates='raw zero-based header-inclusive, chain offsets relative to named windows',windows=WINDOWS,possible_linear=survive,observed=data['E4'][96],same_rate_collision=False,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('paperclip_three_distances.py'),p.with_name('rotation_lower.py'))})
p.with_suffix('.json').write_text(json.dumps(out,indent=1))
print(out)
