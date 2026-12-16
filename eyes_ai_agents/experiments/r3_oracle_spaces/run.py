from pathlib import Path
import sys,random,json,hashlib,math
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
from experiments.right_update_trigger_screen.run import gen_prose
N=83
# Fixed rough letter frequency ordering, shared across every calibration.
ENGLISH=[8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,.15,.77,4.0,2.4,6.7,7.5,1.9,.095,6.0,6.3,9.1,2.8,.98,2.4,.15,2.0,.074]
COST=[0]+[-math.log(f) for f in ENGLISH]+[-math.log(.12)]*56
BAD=1e8

def assignment(cost):
    n=len(cost)
    u=[0.]*(n+1);v=[0.]*(n+1);p=[0]*(n+1);way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i
        end=0;seen=[False]*(n+1);slack=[math.inf]*(n+1)
        while True:
            seen[end]=True;start=p[end];delta=math.inf;dest=0
            for j in range(1,n+1):
                if seen[j]:continue
                c=cost[start-1][j-1]-u[start]-v[j]
                if c<slack[j]:slack[j]=c;way[j]=end
                if slack[j]<delta:delta=slack[j];dest=j
            for j in range(n+1):
                if seen[j]:u[p[j]]+=delta;v[j]-=delta
                else:slack[j]-=delta
            end=dest
            if p[end]==0:break
        while end:
            prev=way[end];p[end]=p[prev];end=prev
    deck=[i-1 for i in p[1:]]
    if any(cost[c][i]>=BAD for i,c in enumerate(deck)):return None
    assert sorted(deck)==list(range(n))
    return deck

def chart_domains(ct,masks,R,G,width):
    poss=[set(range(N)) for _ in range(N)]
    cost=[[0.]*N for _ in range(N)];tested=[0]*N
    for row,flags in zip(ct,masks,strict=True):
        origins=list(range(N))
        for c,b in zip(row,flags,strict=True):
            allowed=origins[:1] if b else origins[1:width]
            poss[c].intersection_update(allowed)
            for h in range(width):cost[c][origins[h]]+=COST[h]
            tested[c]+=1
            origins=[origins[x] for x in (G if b else R)]
    return poss,cost,tested

def encode(key,word,R,G):
    deck=key[:];out=[]
    for h in word:
        out.append(deck[h]);deck=[deck[i] for i in (G if h==0 else R)]
    return out

def decode(key,row,R,G,width):
    deck=key[:];out=[]
    for c in row:
        h=deck.index(c)
        if h>=width:break
        out.append(h)
        deck=[deck[i] for i in (G if h==0 else R)]
    assert encode(key,out,R,G)==row[:len(out)]
    return out

def support(allowed,key):
    reach=[sum(1<<i for i in allowed[c]) for c in key]
    inverse={c:i for i,c in enumerate(key)}
    for x in range(N):
        for i in range(N):
            if reach[i]>>x&1:reach[i]|=reach[x]
    return [{j for j in slots if reach[j]>>inverse[c]&1} for c,slots in enumerate(allowed)]

def main():
    # Four frozen surviving maximum-window configurations with widths clipped to 37.
    previous=ROOT/'experiments/r3_prefix_tree/eyes.jobs'
    dead={(1,55,28),(1,61,22),(3,11,11)}
    configs={}
    for l in previous.read_text().splitlines():
        i,s,k,*G=map(int,l.split())
        if (i,s,k) not in dead and k>=37 and i not in configs:configs[i]=(s,k,G)
    out=[]
    for i,(s,k,G) in sorted(configs.items()):
        k=37
        R=[(a+s)%N for a in range(N)]
        for trial in range(8):
            rng=random.Random(1062+i*100+trial)
            key=rng.sample(range(N),N)
            words=[gen_prose(rng,len(row)-1) for row in load_corpus().values()]
            ct=[encode(key,w,R,G) for w in words]
            mask=[[h==0 for h in w] for w in words[:7]]
            allowed,cost,counts=chart_domains(ct[:7],mask,R,G,k)
            for slot,c in enumerate(key):assert slot in allowed[c]
            possible=support(allowed,key)
            keys=[assignment([[x if j in allowed[c] else BAD for j,x in enumerate(r)] for c,r in enumerate(C)]) for C in ([[0]*N for _ in range(N)],cost)]
            recovered=[]
            for found in keys:
                assert found is not None
                echoes=[decode(found,row,R,G,k) for row in ct]
                assert all(len(got)==len(w) and [h==0 for h in got]==[h==0 for h in w] for got,w in zip(echoes[:7],words[:7]))
                recovered.append(dict(key_matches=sum(x==y for x,y in zip(found,key)),
                    held_size=sum(map(len,echoes[7:])),
                    held_right=sum(x==y for a,b in zip(echoes[7:],words[7:]) for x,y in zip(a,b)),
                    held_full=echoes[7:]==words[7:],
                    key=found))
            # Toggle a single supplied training boundary at fixed random positions.
            admitted=[]
            for j in range(12):
                where=rng.randrange(7);tick=rng.randrange(len(mask[where]))
                changed=[row[:] for row in mask];changed[where][tick]=not changed[where][tick]
                d,*_=chart_domains(ct[:7],changed,R,G,k)
                alternate=assignment([[0 if z in X else BAD for z in range(N)] for X in d])
                if alternate is not None:
                    assert all([h==0 for h in decode(alternate,row,R,G,k)]==m for row,m in zip(ct[:7],changed))
                admitted.append([where,tick,alternate is not None])
            out.append(dict(family=i,stride=s,width=k,trial=trial,
                ambiguous=sum(len(x)>1 for x in possible),
                training_ambiguous=sum(n for n,x in zip(counts,possible) if len(x)>1),
                admission=admitted,guesses=recovered,source_key=key,words=words,cipher=ct))
    (HERE/'result.json').write_text(json.dumps(dict(cases=out,coordinates='zero-based header-inclusive half-open',
        hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),ROOT/'data/corpus.json',previous,ROOT/'experiments/right_update_trigger_screen/run.py']}),indent=2))

if __name__=='__main__':main()

