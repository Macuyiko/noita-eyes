from hold2_half import *
src=Path(__file__)
def read(name):return json.loads(src.with_name('hold2_'+name+'.json').read_bytes())
def verify(rows,key,limit):
    d,b=key
    assert sorted(d)==list(range(83))
    heads=set();tab={};tapes={}
    for k,r in rows.items():
        a=d[:];ph=0;ys=[];cs=[];ct=[]
        for t,c in enumerate(r[1:],1):
            h=(a.index(c)-ph)%82
            u=b[str(h)];heads.add(h)
            i=(h+ph)%82
            tab[k,t]=h;ys.append(h);cs.append(str(u));ct.append(a[i])
            a[82],a[i]=a[i],a[82]
            ph=(ph+[1,42][u])%82
        tapes[k]=[ys,''.join(cs)]
        assert ct==r[1:]
    assert len(heads)<=limit and all(tab[x]==tab[y]for x,y in ties)
    return dict(deck=d,classes=b,used=len(heads),tapes=tapes)
out={}
for k,seed,status,st,key in read('half'):
    if seed is not None:
        rows,raw=plant(seed)
        verify(rows,key,k)
    elif key:out[k]=verify(D,key,k)
for k in (74,80):out[k]=verify(D,read('range_'+str(k))[-1],k)
for k,data in out.items():
    words={data['tapes'][l][1][i-1:i+11]for l,i in col(40)}
    assert len(words)==1
    print(k,data['used'],words)
src.with_suffix('.json').write_text(json.dumps(out))
