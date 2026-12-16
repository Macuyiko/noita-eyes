from run import *
from eyes import load_corpus
def concrete(ms,n,moves,attempts,rng):
    comps=graph(ms)
    inverse=[[p.index(j) for j in range(n)] for p in moves]
    def step(v,k):
        i,back=divmod(k,2)
        p=range(n) if back else inverse[i]
        return [v[moves[i][j] if back else j]^(1<<(i*n+j)) for j in p]
    labels={}
    for h,(nodes,tree,_) in enumerate(comps):
        labels[nodes[0]]=[0]*n if h==0 else [1<<((2+h)*n+j) for j in range(n)]
        for a,k,b in tree:labels[b]=step(labels[a],k)
    basis={}
    for k,m in enumerate(ms):
        for a,b in m:
            for x,y in zip(step(labels[a],2*k),labels[b]):
                e=x^y
                while e:
                    i=e.bit_length()-1
                    if i not in basis:
                        basis[i]=e;break
                    e^=basis[i]
    expressions={a:tuple(reduce_row(e,basis) for e in v) for a,v in labels.items()}
    if len(set(expressions.values()))!=len(labels):return
    masks=[[reduce_row(1<<(i*n+j),basis) for j in range(n)] for i in range(3)]
    def evaluate(v,s):
        return sum(((x&s).bit_count()&1)<<j for j,x in enumerate(v))
    for copies in [1,2]:
        for _ in range(attempts):
            s=[rng.getrandbits((len(comps)+2)*n) for i in range(copies)]
            def value(v):return sum(evaluate(v,z)<<(n*i) for i,z in enumerate(s))
            chart={a:value(v) for a,v in expressions.items()}
            if len(set(chart.values()))!=len(chart):continue
            used=set(chart.values())
            spare=(x for x in range(1<<(copies*n)) if x not in used)
            for a in range(83):
                if a not in chart:chart[a]=next(spare)
            return dict(chart=[chart[a] for a in range(83)],masks=[value(v) for v in masks],
                        moves=[[i*n+j for i in range(copies) for j in p] for p in moves],width=copies*n)
def main():
    ms=getmaps()
    r=load_corpus()['E2']
    ms[2]=list(zip(r[54:61],r[89:96]))
    rng=random.Random(102800)
    best=None
    for n in [7,8,9]:
        for params,moves in blocks(n):
            w=concrete(ms,n,moves,96,rng)
            if w and (not best or w['width']<best['width']):
                best=dict(w,params=params)
            if best and best['width']<=n:break
        if best and best['width']<=n:break
    if best:
        print(best['width'],best['params'])
        (HERE/'seven_witness.json').write_text(json.dumps(best))
    else:print('no witness')
if __name__=='__main__':main()
