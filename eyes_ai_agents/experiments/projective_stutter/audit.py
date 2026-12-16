from check import HERE,ROOT,load_corpus
import json,math,itertools,hashlib,random
def field(p,n):
    q=p**n
    def digits(x):
        return [(x//p**i)%p for i in range(n)]
    def pack(v):
        return sum(k*p**i for i,k in enumerate(v))
    table=[digits(x) for x in range(q)]
    for const in itertools.product(range(p),repeat=n):
        if const[0]==0:continue
        powers=[];seen=set();v=1
        while v and v not in seen:
            seen.add(v);powers.append(v);a=table[v]
            v=pack([((a[j-1] if j else 0)-a[-1]*const[j])%p for j in range(n)])
        if len(powers)==q-1 and v==1:break
    else:raise ValueError('no generator')
    def mul(x,y):
        a=table[x];b=table[y];z=[0]*(2*n-1)
        for i,c in enumerate(a):
            for j,d in enumerate(b):z[i+j]+=c*d
        for i in range(len(z)-1,n-1,-1):
            for j,c in enumerate(const):z[i-n+j]-=c*z[i]
        return pack([i%p for i in z[:n]])
    def power(x,k):
        result=1
        while k:
            if k&1:result=mul(result,x)
            x=mul(x,x);k//=2
        return result
    def add(x,y):return pack([(a+b)%p for a,b in zip(table[x],table[y])])
    return q,const,powers,mul,power,add
def main():
    corpus=load_corpus();r=json.loads((HERE/'result.json').read_text())
    pairs=list(zip(corpus['E1'][33:50],corpus['W1'][33:50]))
    fields={}
    for name,w in r['witnesses'].items():
        q=w['q'];p,n={81:(3,4),729:(3,6),1331:(11,3)}[q]
        if q not in fields:fields[q]=field(p,n)
        _,coef,powers,mul,powr,add=fields[q]
        chart=[(powers+[0,q,q+1])[i] for i in w['chart']]
        def image(x):return x if x>=q else powr(x,w['power'])
        assert [i for i,(a,b) in enumerate(pairs,33) if image(chart[a])!=chart[b]]==w['errors']
        assert not w['closed'] or set(map(image,chart))==set(chart)
    # Construct positive instances over F9: conjugated Frobenius and an F3
    # rational projectivity, which commutes with it and permutes its fixed set.
    q,_,_,mul,powr,add=field(3,2)
    def project(a,b,c,d,x):
        num,den=(a,c) if x==q else (add(mul(a,x),b),add(mul(c,x),d))
        return q if den==0 else mul(num,powr(den,q-2))
    S=[i if i==q else powr(i,3) for i in range(q+1)]
    fixed={i for i,y in enumerate(S) if i==y}
    alltested=successful=0
    for a,b,c,d in itertools.product(range(q),repeat=4):
        if mul(a,d)==mul(b,c):continue
        for e in (1,3):
            G=[project(a,b,c,d,i if i==q else powr(i,e)) for i in range(q+1)]
            shared=sum(G[i] in fixed for i in fixed)
            alltested+=1
            if shared>=3:
                successful+=1
                assert all(S[G[i]]==G[S[i]] for i in range(q+1))
    # Certify only the comparison cells needed for the contradiction.
    maps=[(t,corpus['W1'][t],corpus['E2'][t+5]) for t in [31,37,41,36]]
    assert [v[1:] for v in maps]==[(19,49),(14,47),(44,13),(20,19)]
    Sfix=[(t,corpus['E1'][t],corpus['W1'][t]) for t in [44,49,37,40,41,46]]
    assert {a for _,a,b in Sfix if a==b}=={19,49,14,47,44,13}
    assert (corpus['E1'][36],corpus['W1'][36])==(26,20)
    out=dict(stutter_fixed=Sfix,stutter_moving=[36,26,20],H5=maps,controls=[alltested,successful],primitive_polynomials={q:f[1] for q,f in fields.items()},sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'result.json',HERE/'check.py',ROOT/'data/corpus.json',HERE/'audit.py']})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2))
    print('matrix controls',alltested,successful,'field witnesses',len(r['witnesses']))
if __name__=='__main__':main()

