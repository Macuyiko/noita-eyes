from phrase_edit import *
Q=Path(__file__)
def test(w,e,z):
    a=len(w)
    p=merges(a,len(e),links(a,34,57,[(25,4),(57,4),(87,4)],True))
    assert len(set(p[1:25]))==24
    old=len(p);r=w+e+z
    out=[]
    for x in range(9):
        for y in range(9-x):
            q=p+[old]+p[1:25]+[501+i for i in range(x)]+p[29:57]+[601+i for i in range(y)]+p[61:87]+[701+i for i in range(8-x-y)]+p[91:103]
            assert len(q)==len(r)
            bad=set()
            for i in range(old+1,len(r)):
                for j in range(1,i):
                    if j==a or q[i]!=q[j]:continue
                    for t in range(1,min(len(r)-i,(a if j<a else old if j<old else len(r))-j)):
                        if q[i+t]!=q[j+t]:break
                        if (r[i]==r[i+t])!=(r[j]==r[j+t]):
                            bad.add(frozenset(v-old for k in (i,j)for v in range(k,k+t+1) if v>=old+25))
                            break
            assert frozenset() not in bad
            bad=[b for b in bad if not any(c<b for c in bad)]
            def search(rem,acc):
                if not rem:
                    if len(acc)<len(best[0]):best[:]=[]
                    if not best or len(acc)==len(best[0]):best.append(acc)
                    return
                if len(acc)>=len(best[0]):return
                for pos in sorted(min(rem,key=lambda z:(len(z),sorted(z)))):
                    search([b for b in rem if pos not in b],acc+[pos])
            best=[list(range(100))];search(bad,[])
            out.append(dict(lengths=[x,y,8-x-y],minimum=len(best[0]),examples=sorted(set(tuple(sorted(b)) for b in best))[:50],constraints=[sorted(b) for b in bad]))
    return out
if __name__=='__main__':
    out=test(D['W1'],D['E2'],D['E1'])
    print(collections.Counter(x['minimum'] for x in out))
    print([(x['lengths'],x['minimum'],x['examples'][:3])for x in out if x['minimum']==min(t['minimum']for t in out) or x['lengths']==[4,2,2]])
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [C,P,Q]},coordinates='raw zero-based body E1 extra edits after shared prefix',results=out))+'\n')
