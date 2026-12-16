from phrase_letter import *
triples=sorted(set((a,b,c)for w in W.values()for a,b,c in zip(w[23:],w[24:],w[25:])))
def singles(m):
    return tuple(sorted({b for a,b,c in triples if m[a]=='1' and m[c]=='1' and m[b]=='0'}))
def one(m):
    r=['-']*87
    for i in singles(m):r[i]='a'
    return m+''.join(r)
if __name__=='__main__':
    a=data()
    print(collections.Counter(map(lambda m:len(singles(m)),a)),flush=True)
    b=[m for m,x in zip(a,labels([one(m) for m in a],D))if x]
    print(len(b),collections.Counter((s[24:28],s[80:84])for s in b))
    print(collections.Counter(singles(m)for m in b).most_common(10))
    Path('tmp/phrase_solo.txt').write_text('\n'.join(b))
