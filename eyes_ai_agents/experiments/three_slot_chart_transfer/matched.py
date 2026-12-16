from ties import HERE,CORPUS,CHART,batch,base,assemble,json
import random,collections

def shuf(x,rng):
    x=x[:]
    for _ in range(20*len(x)):
        i,j=rng.sample(range(len(x)),2)
        if x[i]==x[j]:continue
        pairs={(a,a+k) for k in range(1,5) for p in [i,j] for a in [p,p-k] if a>=0 and a+k<len(x)}
        old=collections.Counter(b-a for a,b in pairs if x[a]==x[b])
        x[i],x[j]=x[j],x[i]
        if old!=collections.Counter(b-a for a,b in pairs if x[a]==x[b]):x[i],x[j]=x[j],x[i]
    return x
def main():
    rows=json.loads(CORPUS.read_bytes())['full'];z=json.loads(CHART.read_bytes())['recipe']
    pool={};tasks=[];info=[];rng=random.Random(1002004)
    for j in range(5):
        for name,row in rows.items():
            if name=='E2':continue
            x=row if j==0 else shuf(row,rng)
            assert sorted(x)==sorted(row)
            for lag in range(1,5):assert sum(a==b for a,b in zip(x,x[lag:]))==sum(a==b for a,b in zip(row,row[lag:]))
            key='%d_%s'%(j,name);pool[key]=x
            for k in [4,5]:
                for rep in range(4):
                    idx=len(info);gs,fields,chart=base(k,idx,z,x,20000)
                    # Use identical proposal streams for actual and matched control by panel/attempt.
                    trial_seed=100200+list(rows).index(name)*8+(k-4)*4+rep
                    fields[2]=trial_seed
                    tasks.append(' '.join(map(str,fields+x+chart)))
                    info.append((key,gs))
    # Run each panel ensemble separately to keep paired native seed IDs unique per batch.
    scores={};examples={}
    for j in range(5):
        start=j*64
        keys=info[start:start+64];req=tasks[start:start+64]
        lookup={int(line.split()[2]):case for line,case in zip(req,keys)}
        for seed,e,*p in batch('partition',req,'matched%d'%j):
            key,gs=lookup[seed];scores[key]=min(scores.get(key,99999),e)
            if not e and key not in examples:examples[key]=assemble(z,pool[key],gs,dict(zip(p[::2],p[1::2])),{})
    out=dict(scores=scores,examples=examples,texts=pool)
    (HERE/'matched.json').write_text(json.dumps(out,indent=2))
    print([sum(e==0 for key,e in scores.items() if key.startswith(str(j)+'_')) for j in range(5)])
if __name__=='__main__':main()
