from concurrent.futures import ProcessPoolExecutor
import hashlib,itertools,json
from stutter_one_fork_physical import ROOT,solve,physical

def job(args):
    a,b,w,west,late,reverse,flip=args
    z=solve(a,w,west,2,(b,late,reverse,flip))
    return {'west':west,'late':late,'reverse':reverse,'flip':flip,'result':z}
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rows={n:r[1:] for n,r in json.loads(raw)['full'].items()}
    a=[rows[n][:49] for n in ('E1','W1')];b=[rows[n][:42] for n in ('E4','E5')]
    prior=json.loads((ROOT/'experiments/stutter_one_fork_physical.json').read_bytes())['runs'][-1]
    w=prior['abstract'];lates=[]
    for f,(x,y) in enumerate(zip(*b)):
        if x==y:continue
        for u,v in set(tuple(sorted((i,j))) for i,j in zip(b[0][f+1:],b[1][f+1:]) if i!=j):
            n=sum(left!=(v if right==u else u if right==v else right) for left,right in zip(b[0][f+1:],b[1][f+1:]))
            if n+sum(i!=j for i,j in zip(b[0][:f+1],b[1][:f+1]))==10:lates.append({'fork':f,'swap':[u,v]})
    tasks=((a,b,w,west,l,r,flip) for l in lates for west,r,flip in itertools.product([False,True],repeat=3))
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(open(__file__,'rb').read()).hexdigest(),'physicalSolverSHA256':hashlib.sha256((ROOT/'experiments/stutter_one_fork_physical.py').read_bytes()).hexdigest(),'fixedEarly':w,'lateCount':len(lates),'counts':{}}
    # Avoid oversubscribing the 16-worker CP solver: most cases are eliminated in domain construction.
    for task in tasks:
        v=job(task);z=v['result']
        out['counts'][z['status']]=1+out['counts'].get(z['status'],0)
        if 'key' in z:
            k=z['key'];inputs,valid=physical(rows,k)
            for names,n,edits,fo in [(('E1','W1'),49,2,w['fork']),(('E4','E5'),42,10,v['late']['fork'])]:
                x,y=names
                assert all(valid[x][:n]+valid[y][:n])
                assert sum(i!=j for i,j in zip(inputs[x][:n],inputs[y][:n]))==edits
                assert [t for t in range(n) if (inputs[x][t]==0)!=(inputs[y][t]==0)]==[fo]
            out['joint']=v;out['firstInvalidRaw']={n:next((i+1 for i,ok in enumerate(flags) if not ok),None) for n,flags in valid.items()}
            break
    print(out['counts'],out.get('firstInvalidRaw'),flush=True)
    (ROOT/'experiments/stutter_one_fork_joint.json').write_text(json.dumps(out))
