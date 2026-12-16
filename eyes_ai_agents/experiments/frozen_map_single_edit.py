"""Single-edit alignment under a fixed training map, with free injective completion."""
import hashlib,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent

def run(a,b,m,kind,index,stop):
    f=dict(m);rev={v:k for k,v in m.items()};p=0;hits=[]
    for q in range(stop):
        if q==index:
            if kind=='recipient':continue
            if kind=='donor':p+=1
            if kind=='mismatch':
                p+=1
                continue
        if p>=len(a):return q,hits
        x,y=a[p],b[q];p+=1
        if x in f:
            if f[x]!=y:return q,hits
            hits.append(q)
        elif y in rev:return q,hits
        f[x]=y;rev[y]=x
    return stop,hits

def scan(a,b,m):
    options=[('none',-1)]+[(k,i) for i in range(16) for k in ('recipient','donor','mismatch')]
    entries=[(k,i,*run(a,b,m,k,i,16)) for k,i in options]
    # Commit to a repair already made in training, or commit to no edit.
    committed=[(k,i,n,h) for k,i,n,h in entries if i<8 and n>=8]
    votes=[]
    for q in range(8,16):
        predictions=set()
        for k,i,_,_ in committed:
            f=dict(m);p=0
            for t in range(q+1):
                if t==i:
                    if k=='recipient':continue
                    if k=='donor':p+=1
                    if k=='mismatch':p+=1;continue
                if t==q:predictions.add(f.get(a[p]))
                elif t<8:f[a[p]]=b[t]
                p+=1
        if len(predictions)==1 and None not in predictions:
            y=predictions.pop()
            votes.append((q,y,y==b[q]))
    longest=max(v[2] for v in entries)
    return dict(no_edit=entries[0][2],best=longest,
                best_repairs=[[k,i] for k,i,n,_ in entries if n==longest and i<n],
                committed=len(committed),heldout_valid=sum(n==16 for _,_,n,_ in committed),votes=votes)

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'forward_eye_prediction.json'
    o=json.loads(source.read_bytes());rows=[o['full'][s] for s in o['names']]
    pr=json.loads(prior.read_bytes())
    gate=[]
    rng=random.Random(1872);key=rng.sample(range(83),83)
    a=list(range(18));m=dict(enumerate(key))
    for k in ('donor','recipient','mismatch'):
        b=[key[x] for x in a]
        if k=='donor':del b[4]
        elif k=='recipient':b.insert(4,key[82])
        else:b[4]=key[82]
        fit=scan(a,b,m)
        assert fit['best_repairs']==[[k,4]] and fit['heldout_valid']==1 and sum(v[2] for v in fit['votes'])==8
        gate.append(k)
    cases=[]
    for e in pr['frozen']:
        j,i,t,p=e['j'],e['i'],e['start'],e['source']
        n=next(v['length'] for v in pr['target'] if (v['j'],v['t'])==(j,t))
        m=dict(zip(rows[i][p-n:p],rows[j][t-n:t]))
        a,b=rows[i][p:p+17],rows[j][t:t+16]
        assert len(a)==17 and len(b)==16
        actual=scan(a,b,m)
        controls=[scan(a[:1]+a[1+d:]+a[1:1+d],b,m) for d in range(1,16)]
        cases.append(dict(i=i,j=j,source=p,start=t,actual=actual,
            controls=[{k:v for k,v in c.items() if k!='best_repairs'} for c in controls]))
    return dict(results=cases,gate=gate,seed=1872,key=hashlib.sha256(bytes(key)).hexdigest(),
                frame='body raw header-inclusive; edit indices zero-based from forecast start; first eight train, second eight frozen votes',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
