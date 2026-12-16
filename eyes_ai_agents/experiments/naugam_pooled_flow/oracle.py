"""Independent grouped-flow interpretation from explicit future suffixes."""
import numpy as np

def indices(rows,param):
    p,d,s,k=param; index={():0}; edges=[]
    for row in rows:
        prefix=()
        for c in row:
            new=prefix+(c,)
            if new not in index: index[new]=len(index); edges.append((index[prefix],c,index[new]))
            prefix=new
    future=[set() for _ in index]
    for row in rows:
        for t in range(len(row)+1): future[index[tuple(row[:t])]].update(row[t:])
    future[0]=set(range(p)); state=[]; flow=[]; nextvar=0
    for f in future:
        row={}
        for a in sorted(f)+[p]: row[a]=slice(nextvar,nextvar+p); nextvar+=p
        state.append(row)
    for v,c,w in edges:
        groups={}
        for a in sorted(future[w]-{c})+[p]: groups[a]=slice(nextvar,nextvar+k); nextvar+=k
        flow.append(groups)
    return index,edges,future,state,flow,nextvar

def check_values(rows,param,value):
    p,d,s,k=param; index,edges,future,state,flow,n=indices(rows,param); assert n==len(value)
    error=max(0,float(-value.min()),float(value.max()-1))
    for node in range(len(index)):
        columns=np.zeros(p)
        for a,sl in state[node].items():
            mass=p-len(future[node]) if a==p else 1
            error=max(error,float(abs(value[sl].sum()-mass))); columns+=value[sl]
        error=max(error,float(abs(columns-1).max()))
    for e,(v,c,w) in enumerate(edges):
        head=value[state[v][c]]
        error=max(error,float(abs(head[k:]).max()) if k<p else 0)
        total=np.zeros(k)
        for a,sl in flow[e].items():
            total+=value[sl]
            labels=({p}|(future[v]-future[w]-{c})) if a==p else {a}
            for h in range(k):
                capacity=sum(value[state[v][q]][(h+d)%p] for q in labels)
                error=max(error,float(value[sl][h]-capacity))
        error=max(error,float(abs(total-head[:k]).max()))
        for a in future[w]:
            before=value[state[v][a]]
            if a==c: expected=np.roll(before,d+s)
            else:
                expected=np.roll(before,s).copy()
                for h,z in enumerate(value[flow[e][a]]):
                    expected[(h+d+s)%p]-=z; expected[(h+s)%p]+=z
            error=max(error,float(abs(expected-value[state[w][a]]).max()))
    assert error<1e-6,error
    return error

def physical(rows,key,param):
    p,d,s,k=param; decoded=[]
    for row in rows:
        board=list(key); positions=[board.index(a) for a in range(p)]; clock=0; heads=[]
        for c in row:
            x=positions[c]; h=(x+clock)%p
            if h>=k: return None
            heads.append(h); y=(x+d)%p; a=board[y]
            board[x],board[y]=board[y],board[x]; positions[c],positions[a]=y,x; clock=(clock+s)%p
        decoded.append(heads)
    return decoded

def encrypt(words,key,param):
    p,d,s,k=param; output=[]
    for word in words:
        board=list(key); clock=0; row=[]
        for h in word:
            x=(h-clock)%p; row.append(board[x]); y=(x+d)%p
            board[x],board[y]=board[y],board[x]; clock=(clock+s)%p
        output.append(row)
    return output
