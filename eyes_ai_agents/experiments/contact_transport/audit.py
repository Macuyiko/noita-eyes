import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def mates(word,aux):
    result={aux:83,83:aux}
    for a,b in zip(word[::2],word[1::2]):
        result[a]=b;result[b]=a
    return result

def contacts(word,aux):
    walk=[aux]+[v for f,b in zip(word[::2],word[1::2]) for v in (b,f)]+[83]
    result={}
    for a,b in zip(walk[::2],walk[1::2]):
        result[a]=b;result[b]=a
    return result

def main():
    record=HERE/'result.json';r=json.loads(record.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in r['hashes'].items())
    windows=r['windows'];physical_checks=0;redundant=0
    source=ROOT/'data/corpus.json';shape=json.loads(source.read_bytes())['full']
    assert sum(map(len,shape.values()))==1036 and not r['recovery_gate'] and r['actual_fits']==0
    for p in r['plants']:
        rng=random.Random(p['seed']);aux=rng.randrange(83)
        word=[i for i in range(83) if i!=aux];rng.shuffle(word)
        assert aux==p['auxiliary'] and word==p['word']
        # Rebuild input classes with explicit set merges, not parent pointers.
        groups=[]
        for a,s,b,t,n in windows:
            for k in range(1,n):
                group={(a,s+k),(b,t+k)}
                touched=[g for g in groups if g&group]
                groups=[g for g in groups if not g&group]
                groups.append(group.union(*touched))
        owner={point:i for i,g in enumerate(groups) for point in g}
        group_codes={};plain={}
        for name,row in shape.items():
            codes=[]
            for t in range(2,len(row)):
                key=owner.get((name,t),('single',name,t))
                if key not in group_codes:
                    group_codes[key]=rng.randrange(42)
                codes.append(group_codes[key])
            plain[name]=codes
        assert plain==p['plain']
        state={};inverse={}
        for name,model in shape.items():
            deck=word[:];row=[rng.randrange(83),word[1]]
            forward=list(range(84));previous=word[1]
            state[name,1]=deck[:];inverse[name,1]=list(range(84))
            for t,code in enumerate(plain[name],2):
                if code==41:
                    row.append(aux)
                else:
                    c=deck[2*code];row.append(c)
                    deck=deck[:2*code+2][::-1]+deck[2*code+2:]
                    forward=[c if v==previous else previous if v==c else v for v in forward]
                    previous=c
                inv=[0]*84
                for a,b in enumerate(forward):
                    inv[b]=a
                inverse[name,t]=inv;state[name,t]=deck[:]
            assert row==p['rows'][name]
        l=mates(word,aux);k0=contacts(word,aux)
        assert [l[i] for i in range(84)]==p['truth'][0]
        assert [k0[i] for i in range(84)]==p['truth'][1]
        stored={item['window']:dict(item['map']) for item in p['true_case']['maps']}
        for wid,(a,s,b,t,n) in enumerate(windows):
            assert plain[a][s-1:s+n-2]==plain[b][t-1:t+n-2]
            first_lambda=None;first_gamma=None
            partial=stored[wid]
            for offset in range(n):
                left=state[a,s+offset];right=state[b,t+offset]
                lam=dict(zip(left,right));lam[aux]=aux;lam[83]=83
                if first_lambda is None:
                    first_lambda=lam
                assert lam==first_lambda
                assert all(lam[x]==y for x,y in partial.items())
                assert all(lam[l[x]]==l[lam[x]] for x in range(84))
                kl=contacts(left,aux);kr=contacts(right,aux)
                assert all(lam[kl[x]]==kr[lam[x]] for x in range(84))
                il=inverse[a,s+offset];ir=inverse[b,t+offset]
                gamma={il[x]:ir[y] for x,y in partial.items()}
                if first_gamma is None:
                    first_gamma=gamma
                assert gamma==first_gamma
                for x,z in itertools.combinations(gamma,2):
                    assert (k0[x]==z)==(k0[gamma[x]]==gamma[z])
                physical_checks+=1
            redundant+=n-1
        found=next(o for o in p['outcomes'] if o['auxiliary']==aux)
        assert found['status']==p['true_case']['status']=='UNKNOWN'
        assert found['covered']==[2,2] and found['closure_sha256']==p['true_case']['closure_sha256']
        assert all(o['status']=='EXCLUDED' for o in p['outcomes'] if o['auxiliary']!=aux)
    assert set(r['fit_panels']).isdisjoint(r['evaluation_panels'])
    heldout=sum(len(shape[name])-2 for name in r['evaluation_panels'])
    assert heldout==357
    paths=[source,record,HERE/'run.py',HERE/'PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                plants=3,physical_state_transport_checks=physical_checks,
                redundant_state_equation_sets=redundant,heldout_rank_cells=heldout,
                true_keys_retained=True,keys_recovered=0,actual_fits=0)
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
