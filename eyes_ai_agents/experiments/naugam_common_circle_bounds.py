"""Lower bounds from necessary independent rooted swaps on the two stutters."""
import itertools,json
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from naugam_stutter_edits import fit,rows,src

def plausible(a,b,mask):
    e=0;forward={};back={}
    seen=set();partners=set()
    for i,(x,y) in enumerate(zip(a,b)):
        if i in mask:
            if forward.get(x)==y:return False
            e+=1;partners.update((x,y));forward={};back={}
        else:
            if (not e and x!=y) or forward.get(x,y)!=y or back.get(y,x)!=x:return False
            forward[x]=y;back[y]=x
        if x!=y:
            seen.update((x,y))
            if len(seen-partners)>2*e:return False
    return True

def task(z):
    a,b,mask=z
    return mask,fit(a,b,mask,1500)[0]

if __name__=="__main__":
    reports={}
    with ProcessPoolExecutor(max_workers=12) as pool:
        for n,m,start,end in [("E1","W1",25,50),("E4","E5",21,43)]:
            wa=rows[n][start:end];wb=rows[m][start:end]
            last=0;bound=1;trace=[]
            for length in sorted(set([5,8,12,16,len(wa)])):
                a=wa[:length];b=wb[:length]
                oldbound=bound
                while bound<=8:
                    options=[]
                    for extra in itertools.combinations(range(1,length),bound-1):
                        mask=(0,)+extra
                        if last and sum(i<last for i in mask)<oldbound:continue
                        if plausible(a,b,mask):options.append((a,b,mask))
                    if len(options)>1200:
                        trace.append([length,bound,"budget",len(options)]);break
                    remaining=[]
                    for mask,status in pool.map(task,options,chunksize=8):
                        if status!="unsat":remaining.append([mask,status])
                    trace.append([length,bound,len(options),remaining[:2]])
                    if remaining:break
                    bound+=1
                last=length
            reports[n+"/"+m]=dict(lower=bound,trace=trace)
            print(n,m,bound,[(x[0],x[1],x[2]) for x in trace],flush=True)
    paths=(src,Path(__file__),Path(__file__).with_name("naugam_stutter_edits.py"))
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=reports,coordinates="Raw body reset, stutter intervals [25,50) and [21,43). Prior common prefix. Independent partner relaxation only; UNKNOWN preserved. Prefix pruning uses proven bounds only.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))

