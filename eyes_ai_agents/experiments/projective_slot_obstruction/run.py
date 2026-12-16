import hashlib,json,random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];P=83;INF=83
WINDOWS=[('full',68,102,71),('trimmed',69,102,72)]
CERT=[(35,44),(44,35),(57,58),(58,37)]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apply(g,x):
    a,b,c,d=g;n,z=(a,c) if x==INF else ((a*x+b)%P,(c*x+d)%P)
    return INF if z==0 else n*pow(z,-1,P)%P
def inv(g):a,b,c,d=g;return d,-b,-c,a
def mul(g,h):
    a,b,c,d=g;u,v,w,z=h
    return tuple(x%P for x in (a*u+b*w,a*v+b*z,c*u+d*w,c*v+d*z))
def traces(rows):
    out={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;trace=[]
        for c in row:
            target=loc[c];trace.append([blank,target]);loc[c],blank=blank,target
        out[n]=trace
    return out
def window(trace,start,end,target):
    m={};occ={}
    for k in range(end-start):
        for slot,(x,y) in enumerate(zip(trace['E4'][start+k],trace['W4'][target+k])):
            assert x not in m or m[x]==y;m[x]=y
            occ.setdefault((x,y),[]).append([start+k,target+k,slot])
    assert len(m)==len(set(m.values()))
    return dict(mapping=m,certificate=[dict(edge=[x,y],occurrences=occ[(x,y)]) for x,y in CERT])

def source(shape,seed):
    rng=random.Random(seed);chart=[INF]+rng.sample(range(P),P)
    alphabet=sorted(rng.sample(range(1,P),37))
    words={n:[rng.choice(alphabet) for _ in row] for n,row in shape.items()}
    words['W4'][71:105]=words['E4'][68:102]
    reset={n:[rng.randrange(1,P),rng.randrange(P),0,1] for n in shape}
    rows={};frames={}
    for n,word in words.items():
        board=[None]*84
        for token,position in enumerate(chart):board[position]=token-1
        g=tuple(reset[n]);out=[];history=[]
        for p in word:
            history.append(g);old=apply(g,INF);new=apply(g,p)
            assert board[old]==-1 and board[new]>=0
            out.append(board[new]);board[old],board[new]=board[new],board[old]
            g=mul(g,(p,-1,1,0))
        rows[n]=out;frames[n]=history
    trace=traces(rows);records={}
    for name,s,e,t in WINDOWS:
        m={}
        for k in range(e-s):
            for x,y in zip(trace['E4'][s+k],trace['W4'][t+k]):
                assert m.get(x,y)==y;m[x]=y
        motion=mul(frames['W4'][t],inv(frames['E4'][s]))
        assert all(apply(motion,chart[x])==chart[y] for x,y in m.items())
        records[name]=dict(mapping=m,motion=motion)
    return dict(seed=seed,chart=chart,reset=reset,alphabet=alphabet,commands=words,full=rows,records=records)

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    trace=traces(rows)
    actual={n:window(trace,s,e,t) for n,s,e,t in WINDOWS}
    sources=[source(rows,795000+i) for i in range(2)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json']
    result=dict(coordinates='zero-based, header-inclusive, half-open',token_convention='0=initial blank; c+1=initial tile c position identifier',actual=actual,
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Four-edge obstruction retained in full and trimmed H3; two planted sources checked.')

if __name__=='__main__':main()
