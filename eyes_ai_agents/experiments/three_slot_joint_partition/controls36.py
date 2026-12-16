from experiment import *
def shuffled(row,protected,rng):
    x=row[:];free=[i for i in range(len(x)) if not protected[0]<=i<protected[1]]
    for _ in range(25*len(x)):
        i,j=rng.sample(free,2)
        if x[i]==x[j]:continue
        pairs={(v,v+k) for k in range(1,5) for c in [i,j] for v in (c,c-k) if 0<=v<len(x)-k}
        old=sorted(b-a for a,b in pairs if x[a]==x[b])
        x[i],x[j]=x[j],x[i]
        if old!=sorted(b-a for a,b in pairs if x[a]==x[b]):x[i],x[j]=x[j],x[i]
    assert sorted(row)==sorted(x) and x[protected[0]:protected[1]]==row[protected[0]:protected[1]]
    return x
def main():
    rng=random.Random(1003004)
    names=['E4','E5','W4'];allrows={};lines=[];info={}
    for dataset in range(5):
        rows={p:(ROWS[p] if dataset==0 else shuffled(ROWS[p],q,rng))
              for p,q in zip(names,[(59,102),(60,91),(73,105)])}
        allrows[dataset]=rows;bounds={p:(0,len(rows[p])) for p in names}
        for j in range(12,36):
            # Same search seed and group topology for all five versions.
            seed=100536+j;gs=json.loads((SOURCE/('packing%d.json'%[4,5,6][j%3])).read_bytes())
            arr=list(map(int,make(rows,bounds,REL,gs,seed,800000).split()));i=5
            for p in names:
                wins=[(s,s+r[4]) for r in REL for n,s in [(r[0],r[1]),(r[2],r[3])] if n==p]
                n=arr[i];i+=2;arr[i:i]=[min(a for a,b in wins),max(b for a,b in wins)];i+=2+2*n
            lines.append(' '.join(map(str,arr)));info[dataset,j]=(rows,bounds,gs)
    # One output file per paired input, so identical seeds remain distinguishable.
    (HERE/'controls.in').write_text('\n'.join(lines)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -l1 -d -a3 /case/controls.in job && ls job* | xargs -P12 -I@ sh -c "/case/grow < @ > out@" && cat outjob*']
    res=subprocess.run(cmd,text=True,capture_output=True,check=True)
    scores={};fits={}
    for idx,line in enumerate(res.stdout.splitlines()):
        ds,j=divmod(idx,24);j+=12;s,m,e,*pairs=map(int,line.split());assert s==100536+j
        scores.setdefault(ds,[]).append([m,e])
        if m>=128 and e==0:
            rows,bounds,gs=info[ds,j];fits[str(ds)+'_'+str(j)]=witness(rows,bounds,REL,gs,pairs)
    assert sum(map(len,scores.values()))==len(lines)
    first=json.loads((HERE/'controls.json').read_bytes());assert {str(k):v for k,v in allrows.items()}==first['rows']
    fits=first['fits']|fits
    for ds in scores:scores[ds]=first['scores'][str(ds)]+scores[ds]
    (HERE/'controls36.json').write_text(json.dumps(dict(rows=allrows,scores=scores,fits=fits),indent=2))
    print({k:sum(m>=128 and e==0 for m,e in v) for k,v in scores.items()})
if __name__=='__main__':main()

