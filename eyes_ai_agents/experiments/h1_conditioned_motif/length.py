"""Replay the same draws and ask about the registered H1 length as well as repeats."""
import run as experiment
from run import HERE,json,hashlib


def score_length(row,a,b):
    best=0
    for left in range(a,-1,-1):
        f={};inv={}
        for i in range(left,len(row)-(b-a)):
            x,y=row[i],row[i+b-a]
            if f.get(x,y)!=y or inv.get(y,x)!=x:break
            f[x]=y;inv[y]=x
            length=i-left+1
            if i>=a+8 and length-len(f)>=6:
                best=max(best,length)
        else:continue
        if i<a+8:break
    return best
if __name__=='__main__':
    result={f'{k}-{s}':experiment.run(k,s,score_length) for s in [0,10] for k in [1,4]}
    for k,r in result.items(): print(k,r['observations'],{n:sum(c for v,c in h.items() if v>=32) for n,h in r['hist'].items()})
    (HERE/'length.json').write_text(json.dumps(result,indent=2))

