from hold2_surv_masks import *
src=Path(__file__)
names=['E2','W1','E4','W4']
masks=json.loads(src.with_name('hold2_surv_masks.json').read_text())['masks']
def encode(opts):
    row=[0]*sum(map(len,cc))
    pos=0
    for c,L in zip(cc,opts):
        seq=sorted(set(L),key=lambda j:-L.count(j))
        for d in L:
            row[pos]=seq.index(d);pos+=1
    return bytes(row)
def generate():
    dp=[[1]+[0]*20]
    for e,o in O[::-1]:
        dp.append([sum(dp[-1][j-sum(p)]for p in o if sum(p)<=j) for j in range(21)])
    rng=random.Random(225901)
    for m in masks:
        yield encode([o[tuple(int(t in m[k]) for k,t in e)]for e,o in O])
    for n in (11,15,20,12):
        for _ in range(4096):
            w=n;opts=[]
            for i,(edges,out) in enumerate(O):
                coin=rng.randrange(dp[-1-i][w])
                for B,L in out.items():
                    if sum(B)>w:continue
                    coin-=dp[-2-i][w-sum(B)]
                    if coin<0:
                        opts.append(L);w-=sum(B);break
            assert not w
            yield encode(opts)
if __name__=='__main__':
    with src.with_suffix('.txt').open('w')as f:
        for a,i,b,j,n in windows.values():print(names.index(a),i,names.index(b),j,n,file=f)
        for c in cc:
            print(len(c),*(names.index(k)*128+t for k,t in c),file=f)
        for k,t,a,b in E:print(int(t in W[k]),file=f)
    src.with_suffix('.bin').write_bytes(b''.join(generate()))
