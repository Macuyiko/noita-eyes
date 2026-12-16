import hashlib
import json
import random
from collections import Counter
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MOD=83
CUBE=[pow(x,3,MOD) for x in range(MOD)]
ROOTS=[pow(x,55,MOD) for x in range(MOD)]
SAFE=sorted(set(range(MOD))-{(x-CUBE[x])%MOD for x in range(MOD)})

def transitions(c,reserve=False):
    return [(name,i,c[name][i-1],c[name][i]) for name in c
            for i in range((2*len(c[name]))//3 if reserve else 2,
                           len(c[name]) if reserve else (2*len(c[name]))//3)]

def decode(mode,a,b,x,y):
    zx,zy=(a*x+b)%MOD,(a*y+b)%MOD
    return (zy-CUBE[zx])%MOD if mode=='POST' else (ROOTS[zy]-zx)%MOD

def search(c):
    train=transitions(c);reserve=transitions(c,True)
    out={}
    for mode in ('POST','PRE'):
        witnesses=[];frozen=[];hist=Counter();minimum=MOD+1;minimum_key=None
        for a in range(1,MOD):
            for b in range(MOD):
                used=set();first=None
                for name,i,x,y in train:
                    k=decode(mode,a,b,x,y);used.add(k)
                    if first is None and k not in SAFE:first=[name,i,k]
                size=len(used);hist[size]+=1
                if size<minimum:minimum=size;minimum_key=[a,b]
                if first is None:
                    frozen.append(dict(key=[a,b],training_support=sorted(used),
                                       reserve=[[n,i,decode(mode,a,b,x,y)] for n,i,x,y in reserve]))
                else:witnesses.append([a,b,*first])
        out[mode]=dict(rejections=witnesses,frozen=frozen,distinct_histogram=dict(sorted(hist.items())),
                       minimum_distinct=minimum,minimum_key=minimum_key)
    return out

def plant(shape,mode,seed):
    rng=random.Random(seed);a,b=29,11;inverse=pow(a,-1,MOD);c={};truth=[]
    for name,seq in shape.items():
        states=[rng.randrange(MOD),rng.randrange(MOD)]
        for i in range(2,len(seq)):
            k=rng.choice(SAFE);z=states[-1]
            states.append((CUBE[z]+k)%MOD if mode=='POST' else CUBE[(z+k)%MOD])
            truth.append([name,i,k])
        c[name]=[((z-b)*inverse)%MOD for z in states]
    return dict(mode=mode,seed=seed,key=[a,b],full=c,selectors=truth)

def main():
    cp=ROOT/'data/corpus.json';c=json.loads(cp.read_text())['full']
    assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,c.values()))==1036 and len(SAFE)==28 and len(set(CUBE))==83
    assert all(ROOTS[CUBE[x]]==x for x in range(MOD))
    for mode in ('POST','PRE'):
        for k in SAFE:
            for x in range(MOD):
                y=(CUBE[x]+k)%MOD if mode=='POST' else CUBE[(x+k)%MOD]
                assert y!=x and decode(mode,1,0,x,y)==k
    plants=[plant(c,'POST',231001),plant(c,'PRE',231002)]
    (P/'plants.json').write_text(json.dumps(plants,indent=2)+'\n')
    calibrations=[]
    for data in plants:
        fit=search(data['full']);mode=data['mode'];keys=[x['key'] for x in fit[mode]['frozen']]
        assert [29,11] in keys
        selected=next(x for x in fit[mode]['frozen'] if x['key']==[29,11])
        expected=[x for x in data['selectors'] if x[1]>=2*len(c[x[0]])//3]
        assert selected['reserve']==expected
        # Damage a transition to a shift forbidden in the supplied model.
        name,i,x,y=transitions(data['full'])[0]
        forbidden=next(k for k in range(MOD) if k not in SAFE)
        zx=(29*x+11)%MOD
        zy=(CUBE[zx]+forbidden)%MOD if mode=='POST' else CUBE[(zx+forbidden)%MOD]
        altered=(zy-11)*pow(29,-1,MOD)%MOD
        assert decode(mode,29,11,x,altered)==forbidden
        calibrations.append(dict(mode=mode,fit=fit,true_key_reserved_correct=len(expected),
                                 sign_only=sorted(keys)==sorted([[29,11],[54,72]]),damage=[name,i,x,altered,forbidden]))
        print('calibration',mode,'survivors',keys,flush=True)
    # Strict gate: supplied true-key recovery/prediction, not assumed uniqueness.
    actual=search(c)
    renamed={name:[(17*x+9)%MOD for x in a] for name,a in c.items()}
    control=search(renamed)
    for mode in ('POST','PRE'):
        assert actual[mode]['distinct_histogram']==control[mode]['distinct_histogram']
        af={(a,b):(n,i,k) for a,b,n,i,k in actual[mode]['rejections']}
        cf={(a,b):(n,i,k) for a,b,n,i,k in control[mode]['rejections']}
        for (a,b),w in af.items():
            aa=a*pow(17,-1,MOD)%MOD;bb=(b-aa*9)%MOD
            assert cf[(aa,bb)]==w
    result=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
                plants_sha256=sha(P/'plants.json'),safe=SAFE,training_transitions=len(transitions(c)),
                reserved_transitions=len(transitions(c,True)),calibrations=calibrations,
                actual=actual,affine_control=control,control_invariance='PASS')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({m:dict(frozen=len(actual[m]['frozen']),minimum_support=actual[m]['minimum_distinct']) for m in actual}))

if __name__=='__main__':main()
