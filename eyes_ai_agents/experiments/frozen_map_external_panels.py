"""Search independent panel pairs for literal applications of a frozen passage map."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
from paperclip_three_distances import CORPUS,WINDOWS

def prepare(data,win):
    a,s,b,t,n=win
    chart=dict(zip(data[a][s:s+n],data[b][t:t+n]))
    assert len(set(chart.values()))==len(chart)
    copied={tuple(data[k][i:i+4]) for k in (a,b) for i in range(len(data[k])-3)}
    eligible={}
    for k,row in data.items():
        if k in (a,b):continue
        ok=[True]*len(row)
        for i in range(len(row)-3):
            if tuple(row[i:i+4]) in copied:
                ok[i:i+4]=[False]*4
        eligible[k]=[x if keep else -1 for x,keep in zip(row,ok)]
    index=defaultdict(list)
    for k,row in eligible.items():
        for i,(x,y) in enumerate(zip(row,row[1:])):
            if min(x,y)>=0:index[x,y].append((k,i))
    return chart,eligible,index

def scan(chart,data,index,details=False):
    best=0;matches=[]
    for (x,y),left in index.items():
        if x not in chart or y not in chart:continue
        for a,s in left:
            for b,t in index.get((chart[x],chart[y]),()):
                if a==b:continue
                l=2
                while s+l<len(data[a]) and t+l<len(data[b]) and data[b][t+l]>=0 and chart.get(data[a][s+l])==data[b][t+l]:l+=1
                if l>best:best=l;matches=[]
                if details and l==best:matches.append((a,s,b,t))
    return best,matches

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    cases={k:prepare(data,v) for k,v in WINDOWS.items()}
    f=Counter(x for row in data.values() for x in row)
    order=sorted(f,key=lambda x:(f[x],x))
    bins=[order[i:i+8] for i in range(0,len(order),8)]
    def score(p,details):
        return {k:scan({p[x]:p[y] for x,y in chart.items()},rows,index,details) for k,(chart,rows,index) in cases.items()}
    obs=score(list(range(83)),True)
    # Blind positive location: place a nonidentity seven-symbol transport far
    # from both training panels; copied-training-quad mask still applies.
    sim={'A':list(range(10)), 'B':list(range(10,20)),
         'C':[42,2,7,3,8,1,6,0,45], 'D':[32,37,12,17,13,18,11,16,10,57]}
    m,r,idx=prepare(sim,('A',0,'B',0,10))
    length,found=scan(m,r,idx,True)
    assert length==7 and ('C',1,'D',2) in found
    # Direct brute force over all start coordinates cross-checks the real scan.
    for k,(m,rows,idx) in cases.items():
        best=0
        for a,left in rows.items():
            for b,right in rows.items():
                if a==b:continue
                for i,x in enumerate(left):
                    if x not in m:continue
                    for j,y in enumerate(right):
                        if y!=m[x]:continue
                        n=1
                        while i+n<len(left) and j+n<len(right) and left[i+n] in m and m[left[i+n]]==right[j+n]:n+=1
                        best=max(best,n)
        assert best==obs[k][0]
    rng=random.Random(2073)
    null=[]
    for _ in range(999):
        p=list(range(83))
        for group in bins:
            for x,y in zip(group,rng.sample(group,len(group))):p[x]=y
        null.append([v[0] for v in score(p,False).values()])
    mx=Counter(max(v) for v in null)
    file=Path(__file__)
    out=dict(observed=obs,order=list(cases),null_max=mx,null_by_map=[dict(Counter(v[i] for v in null)) for i in range(len(cases))],bins=bins,eligible={k:{p:sum(x>=0 for x in seq) for p,seq in rows.items()} for k,(m,rows,idx) in cases.items()},seed=2073,coordinates='raw zero-based header-inclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (file,CORPUS,file.with_name('paperclip_three_distances.py'))})
    file.with_suffix('.json').write_text(json.dumps(out,indent=1))
    print({k:v[0] for k,v in obs.items()},mx)

if __name__=='__main__':main()
