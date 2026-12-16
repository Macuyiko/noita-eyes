from phrase_ablate import *
Z=Path(__file__);A=Q.with_suffix('.json')
w=make('core');c=collections.Counter(itertools.chain(*w.values()))
single=[h for h in c if c[h]==1];rows={k:D[k][1:]for k in w}
assert w['W1'][32]==w['E1'][32] and D['W1'][33]!=D['E1'][33]
fork=set(single)&{h for k in ('W1','E1') for h in w[k][:32]}
print(len(single),fork,flush=True)
cases=itertools.chain.from_iterable((a+b for a in itertools.combinations(sorted(fork),i)for b in itertools.combinations(sorted(set(single)-fork),4-i))for i in range(1,5))
n=0;ok=[]
while True:
    batch=list(itertools.islice(cases,100000))
    if not batch:break
    size,x=run(w,rows,-1,batch);n+=size;ok.extend(x)
    if n%500000==0:print(n,len(ok),flush=True)
assert n==math.comb(len(single),4)-math.comb(len(single)-len(fork),4)
for m in random.Random(2219).sample(ok,min(16,len(ok))):assert ref(w,rows,m)
print(n,len(ok),ok[:2],flush=True)
Z.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,Q,P,A,Z,Q.with_suffix('.cpp'))},raw='zero based [1,end) W1 E2 E1',fork=sorted(fork),tested=n,all=math.comb(len(single),4),survive=ok)))
