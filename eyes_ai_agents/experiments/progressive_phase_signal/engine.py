import hashlib,itertools,random,time
import numpy as np

def profiles(rows,n):
    H=np.zeros((len(rows),len(rows),n),dtype=np.int64);N=np.zeros_like(H)
    for m in range(len(rows)):
        for k in range(m+1,len(rows)):
            for t,c in enumerate(rows[m]):
                for u,d in enumerate(rows[k]):v=(u-t)%n;N[m,k,v]+=1;H[m,k,v]+=c==d
            for v in range(n):N[k,m,(-v)%n]=N[m,k,v];H[k,m,(-v)%n]=H[m,k,v]
    return H,N,n*H-N

def score(W,B):return sum(int(W[m,k,(B[m]-B[k])%W.shape[2]]) for m in range(len(B)) for k in range(m+1,len(B)))

def grid(W,B,i,j):
    n=W.shape[2];v=np.arange(n);U=np.zeros(n,dtype=np.int64);V=U.copy();constant=0
    for k in range(len(B)):
        if k not in (i,j):U+=W[i,k,(v-B[k])%n];V+=W[j,k,(v-B[k])%n]
    for k in range(len(B)):
        if k in (i,j):continue
        for l in range(k+1,len(B)):
            if l not in (i,j):constant+=int(W[k,l,(B[k]-B[l])%n])
    return constant+U[:,None]+V[None,:]+W[i,j,(v[:,None]-v[None,:])%n]

def fit(inp,progress=None):
    n=inp['n'];rows=inp['prefixes'];H,N,W=profiles(rows,n);rng=random.Random(inp['fit_seed']);started=time.perf_counter();out=[];blocks=0
    for restart in range(inp['restarts']):
        B=[0]+([0]*(len(rows)-1) if restart==0 else [rng.randrange(n) for _ in rows[1:]]);initial=B[:];trace=[]
        for sweep in range(inp['sweeps']):
            for i,j in itertools.combinations(range(1,len(B)),2):
                G=grid(W,B,i,j);before=[B[i],B[j]];best=int(G.max())
                if int(G[B[i],B[j]])<best:a,b=divmod(int(G.argmax()),n);B[i]=a;B[j]=b
                trace.append({'pair':[i,j],'before_pair':before,'after_pair':[B[i],B[j]],'score':best,'grid_sha256':hashlib.sha256(G.astype('<i8').tobytes()).hexdigest()});blocks+=1
                if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','restarts':out,'blocks':blocks,'seconds':time.perf_counter()-started}
        out.append({'restart':restart,'initial':initial,'beta':B[:],'score':score(W,B),'trace':trace})
        if progress and restart%8==0:progress({'restart_complete':restart,'seconds':time.perf_counter()-started,'best_score':max(x['score'] for x in out)})
    selected=min(out,key=lambda x:(-x['score'],x['beta']));return {'status':'COMPLETE_PHASE_BUDGET','restarts':out,'selected':{'beta':selected['beta'],'score':selected['score']},'H':H.tolist(),'N':N.tolist(),'weights':W.tolist(),'blocks':blocks,'grid_cells':blocks*n*n,'seconds':time.perf_counter()-started}

def preflight():
    rng=random.Random(161900);out=[]
    for j in range(16):
        n=5;rows=[[rng.randrange(n) for _ in range(9)] for _ in range(3)];B=[0]+[rng.randrange(n) for _ in range(2)];_,_,W=profiles(rows,n);G=grid(W,B,1,2)
        for a,b in itertools.product(range(n),repeat=2):assert G[a,b]==score(W,[0,a,b])
        C=rng.sample(list(range(n)),n);truth=[0]+[rng.randrange(n) for _ in range(2)];plant=[[C[(t+truth[m])%n] for t in range(2*n)] for m in range(3)];_,_,V=profiles(plant,n);best=max(score(V,[0,a,b]) for a,b in itertools.product(range(n),repeat=2));keys=[[0,a,b] for a,b in itertools.product(range(n),repeat=2) if score(V,[0,a,b])==best];assert keys==[truth]
        out.append({'rows':rows,'beta':B,'grid':G.tolist(),'plant':plant,'plant_C':C,'plant_beta':truth,'plant_max_score':best})
    return out
