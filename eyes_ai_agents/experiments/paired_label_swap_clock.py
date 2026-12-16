"""Output-label swaps plus any fixed position permutation, paired one-step calls."""
from pathlib import Path
import hashlib,json,random
N=83
HERE=Path(__file__).parent
CORPUS=HERE.parent/'data/corpus.json'

def normalized(body,previous):
    # chart carries entry labels to the current visible labels.
    chart=list(range(N))
    out=[]
    for c in body:
        out.append((chart.index(c),chart.copy()))
        i,j=chart.index(previous),chart.index(c)
        chart[i],chart[j]=chart[j],chart[i]
        previous=c
    return out

def assess(a,b,pa,pb):
    left=normalized(a,pa)
    right=normalized(b,pb)
    mapping={}
    seen={}
    reverse={}
    conflicts=[]
    calls=[]
    for t,((x,_),(y,chart)) in enumerate(zip(left,right)):
        if t<12:
            if x in mapping and mapping[x]!=y or y in reverse and reverse[y]!=x:
                conflicts.append(t)
            else:
                mapping[x]=y
                reverse[y]=x
                seen.setdefault(x,t)
        elif not conflicts and x in mapping:
            calls.append(dict(offset=t,calibration_offset=seen[x],donor=a[t],predicted=chart[mapping[x]],actual=b[t]))
    return dict(training_conflicts=conflicts,known_pairs=len(mapping),calls=calls)

def encrypt(inputs,deck,clock,previous):
    out=[]
    for p in inputs:
        c=deck[p]
        out.append(c)
        deck=[deck[i] for i in clock]
        i,j=deck.index(previous),deck.index(c)
        deck[i],deck[j]=deck[j],deck[i]
        previous=c
    return out

def power_transfer(w,e,wp,ep):
    # Body indices are raw-1. Known history is supplied up to the predicted cell.
    a,b=normalized(w,wp),normalized(e,ep)
    five={}
    for i in range(25):
        x,y=a[31+i][0],b[36+i][0]
        assert x not in five or five[x]==y
        five[x]=y
    assert len(set(five.values()))==len(five)
    calls=[]
    for i in range(25):
        x=a[61+i][0]
        if x in five and five[x] in five:
            z=five[five[x]]
            calls.append(dict(raw_w=62+i,raw_e=72+i,donor=w[61+i],chain=[x,five[x],z],predicted=b[71+i][1][z],actual=e[71+i]))
    return calls

def main():
    d=json.loads(CORPUS.read_bytes())['full']
    a,b=d['W1'][32:57],d['E2'][37:62]
    pa,pb=d['W1'][31],d['E2'][36]
    actual=assess(a,b,pa,pb)
    pr=random.Random(2061)
    control_calls=0
    for _ in range(64):
        clock=pr.sample(range(N),N)
        da,db=[pr.sample(range(N),N) for _ in range(2)]
        prev_a,prev_b=pr.choices(range(N),k=2)
        # Repeated entry coordinates ensure repeats in normalized output even
        # while an independently sampled clock moves the read positions.
        canonical=pr.choices(range(8),k=25)
        state=list(range(N))
        inputs=[]
        for x in canonical:
            inputs.append(state.index(x))
            state=[state[i] for i in clock]
        sa=encrypt(inputs,da,clock,prev_a)
        sb=encrypt(inputs,db,clock,prev_b)
        chk=assess(sa,sb,prev_a,prev_b)
        assert not chk['training_conflicts'] and chk['calls'] and all(v['predicted']==v['actual'] for v in chk['calls'])
        control_calls+=len(chk['calls'])
        perm=pr.sample(range(N),N)
        renamed=assess([perm[x] for x in a],[perm[x] for x in b],perm[pa],perm[pb])
        assert renamed['training_conflicts']==actual['training_conflicts']
        assert [(v['offset'],v['predicted']) for v in renamed['calls']]==[(v['offset'],perm[v['predicted']]) for v in actual['calls']]
    common=power_transfer(d['W1'][1:],d['E2'][1:],d['W1'][1],d['E2'][1])
    headers=power_transfer(d['W1'][1:],d['E2'][1:],d['W1'][0],d['E2'][0])
    plant_calls=0
    for _ in range(64):
        clock=pr.sample(range(N),N)
        start=pr.sample(range(N),N)
        wi,ei=[pr.choices(range(N),k=100) for _ in range(2)]
        ei[36:61]=wi[31:56]
        ei[71:96]=wi[61:86]
        wp,ep=pr.choices(range(N),k=2)
        sw,se=encrypt(wi,start,clock,wp),encrypt(ei,start,clock,ep)
        for v in power_transfer(sw,se,wp,ep):
            assert v['predicted']==v['actual']
            plant_calls+=1
        rename=pr.sample(range(N),N)
        rw,re=[[rename[v] for v in d[k][1:]] for k in ('W1','E2')]
        changed=power_transfer(rw,re,rw[0],re[0])
        assert [(v['raw_e'],v['predicted']) for v in changed]==[(v['raw_e'],rename[v['predicted']]) for v in common]
    assert plant_calls
    print(common,headers,plant_calls)
    files=[Path(__file__),CORPUS]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=actual,common_start=common,header_as_previous=headers,power_plant_calls=plant_calls,planted_cases=64,planted_calls=control_calls,
        scope='W1[32:57) and E2[37:62), raw header-inclusive, first 12 calibrate, next 13 tested, teacher-forced target history, current W1 donor and hypothesized identical inputs. All exposed.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

