import hashlib,json,string,operator,random
from pathlib import Path
from branch_phase import D,C,weak,windows
src=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
M=2147483647
def init(mode):
    s=234899046
    d=list(range(83))
    for i in range(82,0,-1):
        s=s*16807%M
        j={'nearest':(i*s+M//2)//M,'floor':(i+1)*s//M,'old':int(s*4.656612875e-10*i+0.5)}[mode]
        d[i],d[j]=d[j],d[i]
    return d
def move(d,p,k):
    if k==1:d.insert(p,d.pop())
    if k==2:d.insert(p+1,d.pop())
    if k==3:d.append(d.pop(p))
    if k==4:d.insert(0,d.pop(p))
    if k==5:d[p],d[-1]=d[-1],d[p]
    if k==6:d[p],d[0]=d[0],d[p]
    if k==7:d.insert(p,d.pop(0))
    if k==8:d.insert(p+1,d.pop(0))
def read(row,deck,deal,k):
    d=deck[:];out=[]
    for c in row:
        p=d.index(c);out.append(p)
        if k:move(d,p,k)
        d=list(deal(d))
    return out
def perm(a,b):
    return operator.itemgetter(*[(pow(a,-1,83)*(i-b)%83)for i in range(83)])
def test():
    # Physical forward controls for all nine local moves.
    rng=random.Random(2317);hashes=[]
    for k in range(9):
        d=rng.sample(range(83),83);deck=d[:];a=rng.randrange(1,83);b=rng.randrange(83)
        inp=rng.choices(range(83),k=200);row=[]
        for p in inp:
            row.append(d[p]);move(d,p,k);old=d[:]
            for i,v in enumerate(old):d[(a*i+b)%83]=v
        assert read(row,deck,perm(a,b),k)==inp
        hashes.append(sha(bytes(deck+[a,b,k])))
    return hashes
if __name__=='__main__':
    tests=test()
    deck=init('nearest');assert deck==init('old')
    key=sha(bytes(deck))
    known=json.loads(src.with_name('amon_replay.json').read_bytes())
    assert key==known['deck_sha256']
    eq=weak(D);assert len(eq)==60
    hits=[];prefix=[0]*4
    for a in range(1,83):
        for b in range(83):
            deal=perm(a,b)
            for k in range(9):
                w=read(D['W1'][:72],deck,deal,k)
                prefix[0]+=1
                if w[34]!=w[64]:continue
                prefix[1]+=1
                if w[40]!=w[70]:continue
                prefix[2]+=1
                if w[41]!=w[71]:continue
                prefix[3]+=1
                P={name:read(row,deck,deal,k)for name,row in D.items()}
                if all(P[x][i]==P[y][j]for (x,i),(y,j)in eq):hits.append((k,a,b))
    assert all((('W1',i),('W1',j)) in eq for i,j in [(34,64),(40,70),(41,71)])
    P={name:read(row,deck,perm(2,1),1)for name,row in D.items()}
    text=known['text'];letters={i:c for name in P for i,c in zip(P[name],text[name])}
    assert all(''.join(letters[i]for i in P[name])==text[name] for name in P)
    double=[(x,(2*x+3)%83)for x in letters if x!=82 and (2*x+3)%83 in letters]
    double.append((82,82))
    body=set(x for row in P.values()for x in row[1:])
    alts={}
    for k in range(9):
        Q={name:read(row,deck,perm(2,1),k)for name,row in D.items()}
        alts[k]=[sum(Q[x][i]==Q[y][j]for (x,i),(y,j)in eq),len(set(sum(Q.values(),[])))]
    out=dict(scope='raw 0, exposed retrospective replay. 9 local operations then affine deal',controls=tests,deck_sha256=key,counts=prefix,hits=hits,alts=alts,body=sorted(body),open=[deck.index(c)for c in D['E1'][:3]],double=[letters[x]+letters[y]for x,y in double],raw=P['E1'][:10])
    print({k:v for k,v in out.items()if k!='controls'})
    out['hashes']={v.name:sha(v.read_bytes()) for v in [src,C,src.with_name('branch_phase.py'),src.with_name('branch_min.py'),src.with_name('amon_replay.json')]}
    src.with_suffix('.json').write_text(json.dumps(out,indent=2))
