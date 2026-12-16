"""Integer certificate limiting separator density when reset code depends only on preceding length."""
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
from numba import njit

@njit
def certify(prices,groups,prior,lengths,last,scale):
    # For each length and marker choose a maximum-weight disjoint set of its word+separator intervals.
    ps=np.empty(len(prices)+1,np.int64);ps[0]=0
    for i,p in enumerate(prices):ps[i+1]=ps[i]+p
    usage=np.zeros(len(prices)+1,np.int64);total=ps[-1]
    for j in range(len(groups)):
        length=j+2;starts=groups[j];back=prior[j];stops=last[j]
        dp=np.zeros(len(starts)+1,np.int64);take=np.zeros(len(starts),np.uint8)
        best=0;chosen=-1
        for c in range(83):
            off=stops[c];end=stops[c+1]
            for i in range(off,end):
                t=starts[i]
                incl=scale-(ps[t+length]-ps[t])+dp[back[i]]
                if incl>dp[i]:
                    dp[i+1]=incl;take[i]=1
                else:dp[i+1]=dp[i]
            value=dp[end]-dp[off]
            if value>best:best=value;chosen=c
        total+=best
        if chosen>=0:
            i=stops[chosen+1]-1
            while i>=stops[chosen]:
                if take[i]:
                    t=starts[i];usage[t]+=1;usage[t+length]-=1;i=back[i]-1
                else:i-=1
    return total,np.cumsum(usage)[:-1]

def prepare(rows,J):
    groups=[];back=[];stops=[]
    for j in range(1,J+1):
        bins=[[] for _ in range(83)];off=0
        for row in rows:
            for t in range(j,len(row)):bins[row[t]].append(off+t-j)
            off+=len(row)
        gs=[];pr=[];ends=[0]
        for b in bins:
            off=len(gs)
            gs.extend(b);pr.extend(off+np.searchsorted(b,np.array(b)-j-1,side='right'))
            ends.append(len(gs))
        groups.append(np.array(gs));back.append(np.array(pr,np.int64));stops.append(np.array(ends))
    return tuple(groups),tuple(back),tuple(stops)

def independent(rows,prices,scale):
    # Separate per-panel/per-symbol weighted interval scheduling without concatenation.
    off=0;pay={}
    for row in rows:
        sums=[0]
        for p in prices[off:off+len(row)]:sums.append(sums[-1]+p)
        off+=len(row)
        for j in range(1,len(row)):
            by={}
            for t in range(j,len(row)):
                w=scale-sums[t+1]+sums[t-j]
                if w>0:by.setdefault(row[t],[]).append((t,w))
            for c,items in by.items():
                from bisect import bisect_left
                ends=[];dp=[0]
                for t,w in items:
                    dp.append(max(dp[-1],w+dp[bisect_left(ends,t-j)]));ends.append(t)
                pay[j,c]=pay.get((j,c),0)+dp[-1]
    return sum(prices)+sum(max([0]+[v for (k,_),v in pay.items() if k==j]) for j in range(1,max(map(len,rows))))

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder.parent/'data/corpus.json',Path(__file__)]
    rows=[r[1:] for r in json.loads(files[0].read_bytes())['full'].values()]
    J=29;scale=31000;floor=(scale+J+1)//(J+2);n=sum(map(len,rows))
    gs,bk,st=prepare(rows,J)
    x=np.full(n,scale/9);best=n*scale
    for step in range(2400):
        price=np.maximum(floor,np.rint(x)).astype(np.int64)
        cost,usage=certify(price,gs,bk,J,st,scale)
        if cost<best:best=cost;saved=price.tolist()
        x=np.maximum(floor,x+scale*(0.035/(1+step/120)**.85)*(usage-1))
    assert independent(rows,saved,scale)==best
    print(best,scale,best//scale,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(maximum_separators_upper_bound=int(best//scale),numerator=int(best),scale=scale,cell_prices=saved,coordinates="Raw1 common word-position clocks on all nine bodies. Each counted explicit separator is preceded by its entire nonempty word. Unmarked panel starts at word boundaries, optional incomplete last word. No cap on word length, letter alphabet, or language. Retrospective exact integer upper certificate.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
