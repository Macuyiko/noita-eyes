"""Independent replay of https://github.com/Amon0x/noita-eyes on the local corpus."""
import hashlib,json,string
from pathlib import Path
from branch_phase import weak,windows
src=Path(__file__)
corpus=src.parents[1]/'data/corpus.json'
data=json.loads(corpus.read_bytes())
D=data['full']
alphabet=dict(enumerate(string.ascii_lowercase[::-1]))
alphabet.update({26:'.',27:',',28:' ',33:'?'})
alphabet.update(enumerate(string.ascii_uppercase+string.digits,47))
def initial():
    a=list(range(83));m=2147483647;s=234899046
    for i in range(82,0,-1):
        s=s*16807%m
        j=(i*s+m//2)//m
        a[i],a[j]=a[j],a[i]
    return a
def read(row):
    d=initial();out=[]
    for c in row:
        p=d.index(c);out.append(alphabet[p])
        d.insert(p,d.pop())
        d[::2],d[1::2]=d[41:],d[:41]
    return ''.join(out)
def write(text):
    # Independent old-position to new-position formula, zero-based.
    d=initial();out=[]
    inverse={v:k for k,v in alphabet.items()}
    for ch in text:
        p=inverse[ch];out.append(d[p])
        old=d[:]
        for x,c in enumerate(old):
            y=p if x==82 else x+(x>=p)
            d[(2*y+1)%83]=c
    return out
assert initial()[-9:]==[D[k][0]for k in data['names']]
P={k:read(D[k]) for k in data['names']}
assert all(write(P[k])==D[k] for k in P)
assert sum(map(len,P.values()))==1036
bad=[(a,b)for a,b in weak(D) if P[a[0]][a[1]]!=P[b[0]][b[1]]]
mismatch={k:[t for t in range(n)if P[a][i+t]!=P[b][j+t]]for k,(a,i,b,j,n)in windows.items()}
out=dict(source='https://github.com/Amon0x/noita-eyes',seed=234899046,coordinates='raw zero-based header-inclusive [0,end), window mismatches relative',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in [src,corpus,src.with_name('branch_phase.py'),src.with_name('branch_min.py')]},deck_sha256=hashlib.sha256(bytes(initial())).hexdigest(),distinct=len(set(''.join(P.values()))),weak=len(weak(D)),bad=bad,mismatch=mismatch,text=P)
src.with_suffix('.json').write_text(json.dumps(out,indent=2))
print(out['distinct'],out['weak'],bad,mismatch)
for a,b,l,r in [('E1','W1',25,50),('E4','E5',21,43)]:
    print(a,b,repr(P[a][l:r]),repr(P[b][l:r]),[i for i in range(l,r)if P[a][i]!=P[b][i]])
print('Exact replay',sum(map(len,P.values())))
