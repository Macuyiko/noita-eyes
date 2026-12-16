import hashlib,json
from stutter_one_fork import fit,ROOT
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();r=json.loads(raw)['full']
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'solverSHA256':hashlib.sha256((ROOT/'experiments/stutter_one_fork.py').read_bytes()).hexdigest()}
    for panel,other,end,k,minimum in [('E1','W1',50,41,2),('E4','E5',43,0,10)]:
        a=r[panel][1:end];b=r[other][1:end]
        allowed=list(range(len(a)+1));forks=[];patterns=[]
        while allowed:
            z=fit(a,b,83,k,allowed,10,minimum)
            if 'errors' not in z:break
            allowed.remove(z['fork']);forks.append(z['fork'])
        out[panel]={'forks':sorted(t+1 for t in forks),'forkEnd':z['status']}
        if panel=='E1':
            for _ in range(100):
                z=fit(a,b,83,k,list(range(len(a)+1)),10,minimum,patterns)
                if 'errors' not in z:break
                patterns.append(z['errors'])
            out[panel].update(patterns=sorted([t+1 for t in es] for es in patterns),patternEnd=z['status'])
            out['minSwaps']=[]
            for budget in [5,6,7]:
                z=fit(a,b,83,budget,list(range(len(a)+1)),15,minimum)
                out['minSwaps'].append([budget,z['status']])
                if 'errors' in z:break
            assert r['E4'][1:21]==r['W4'][1:21]
            out['reserve']=[]
            for minimize in [True,False]:
                z=fit(a,b,83,k,list(range(len(a)+1)),15,minimum,probe=r['E4'][1:21],minimize_probe=minimize)
                if 'errors' in z:
                    moving={x for pair in z['setup'] for x in pair}
                    z['differingRawCells']=[t for t in range(1,21) if r['E4'][t] in moving]
                out['reserve'].append(z)
    print(out['E1'],out['E4'],out['minSwaps'],[(z['status'],z.get('differingRawCells')) for z in out['reserve']])
    (ROOT/'experiments/stutter_one_fork_audit.json').write_text(json.dumps(out))
