"""Polynomial-basis fields with X a generator of the multiplicative group."""
from prepare import HERE,getmaps,graph,make,random,json
from itertools import product
def field(p,m):
    q=p**m
    digits=[tuple(x//p**i%p for i in range(m)) for x in range(q)]
    def pack(v):return sum(c*p**i for i,c in enumerate(v))
    for co in product(range(p),repeat=m):
        if not co[0]:continue
        powers=[];seen=set();x=1
        while x not in seen and x:
            seen.add(x);powers.append(x)
            z=digits[x]
            x=pack(((v-co[i]*z[-1])%p for i,v in enumerate((0,*z[:-1]))))
        if len(seen)==q-1 and x==1:break
    else:raise AssertionError('no primitive polynomial')
    log={x:i for i,x in enumerate(powers)}
    add=[bytes(pack((a+b)%p for a,b in zip(digits[x],v)) for v in digits) for x in range(q)]
    sub=[bytes(pack((a-b)%p for a,b in zip(digits[x],v)) for v in digits) for x in range(q)]
    mul=[bytes(0 if not x or not y else powers[(log[x]+log[y])%(q-1)] for y in range(q)) for x in range(q)]
    frob=[bytes(0 if not x else powers[(log[x]*p**e)%(q-1)] for x in range(q)) for e in range(m)]
    return co,add,sub,mul,frob
def main():
    base=getmaps()
    make('reversed',[sorted((b,a) for a,b in base[k]) for k in [1,0,2]])
    from prepare import ROOT
    row=json.loads((ROOT/'data/corpus.json').read_text())['full']['E2']
    make('seven',base[:2]+[list(zip(row[54:61],row[89:96]))])
    _,aa,ss,mm,ff=field(83,1)
    (HERE/'field83.bin').write_bytes(b''.join(aa+ss+mm+ff))
    for p,m in [(2,7),(2,8),(3,5),(5,3),(11,2),(13,2)]:
        q=p**m;co,add,sub,mul,frob=field(p,m)
        (HERE/f'field{q}.bin').write_bytes(b''.join(add+sub+mul+frob))
        rng=random.Random(102900+q)
        while True:
            chart=rng.sample(range(q),83);rev={v:i for i,v in enumerate(chart)}
            keys=[(rng.randrange(1,q),rng.randrange(m),rng.randrange(q)) for _ in range(3)]
            ms=[]
            for a,e,b in keys:
                edges=[(i,rev[y]) for i,x in enumerate(chart) if (y:=add[mul[a][frob[e][x]]][b]) in rev]
                rng.shuffle(edges);ms.append(edges[:32])
            main=set(graph(ms[:2])[0][0])
            if len(main)>=18 and any(a in main and a!=b for a,b in ms[0]) and sum(a in main and b in main for a,b in ms[2])>=3:break
        make('plant'+str(q),ms)
        (HERE/f'plant{q}.json').write_text(json.dumps(dict(p=p,m=m,polynomial=co,chart=chart,keys=keys)))
if __name__=='__main__':main()

