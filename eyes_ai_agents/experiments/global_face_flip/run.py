import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def prepare(rows,start,aux,aux_advances):
    events={}
    for p,row in rows.items():
        clock=0;local={x:[] for x in range(83)}
        for t in range(start,len(row)):
            x=row[t]
            local[x].append((t,clock))
            if x!=aux or aux_advances:
                clock+=1
        events[p]=local
    return events

def failure(events,a,b,selected):
    for p,local in events.items():
        merged=sorted([(t,c,0) for t,c in local[a]]+[(t,c,1) for t,c in local[b]])
        for (i,ci,fi),(j,cj,fj) in zip(merged,merged[1:]):
            if (fi^fj)!=((cj-ci+selected)&1):
                return [p,i,j,cj-ci,fi^fj]
    return None

def certificate(rows,start,aux,advances,selected):
    events=prepare(rows,start,aux,advances)
    for a in range(83):
        if a==aux:
            continue
        witnesses=[]
        for b in range(83):
            if b in (a,aux):
                continue
            witness=failure(events,a,b,selected)
            if witness is None:
                break
            witnesses.append([b,*witness])
        else:
            assert len(witnesses)==81
            return dict(auxiliary=aux,status='EXCLUDED',eye=a,witnesses=witnesses)
    return dict(auxiliary=aux,status='UNRESOLVED')

def plant(seed,shape,selected,aux_advances):
    rng=random.Random(seed)
    labels=list(range(83));rng.shuffle(labels)
    faces=[labels[i:i+2] for i in range(0,82,2)];aux=labels[82]
    initial=list(range(41));rng.shuffle(initial)
    orientation=[rng.randrange(2) for _ in range(41)]
    rows={};inputs={}
    for p,model in shape.items():
        deck=initial[:];front=orientation[:]
        marker=rng.randrange(len(model));row=[];plain=[]
        for t in range(len(model)):
            if t==marker:
                row.append(aux);plain.append(41)
                if aux_advances:
                    front=[f^1 for f in front]
            else:
                rank=rng.randrange(41);card=deck[rank]
                row.append(faces[card][front[card]]);plain.append(rank)
                front=[f^1 for f in front];front[card]^=selected
                deck.pop(rank);deck.insert(0,card)
        rows[p]=row;inputs[p]=plain
    for start in (0,1,2):
        events=prepare(rows,start,aux,aux_advances)
        assert all(failure(events,*pair,selected) is None for pair in faces)
    return dict(seed=seed,selected=selected,aux_advances=aux_advances,faces=faces,auxiliary=aux,
                initial=initial,orientation=orientation,rows=rows,inputs=inputs)

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    # Single-card orientation law, literal time stepping versus parity.
    tiny=0
    for selected in (0,1):
        for length in range(1,9):
            for pulses in itertools.product((0,1),repeat=length):
                face=0
                face^=selected
                for pulse in pulses:
                    face^=pulse
                assert face==((sum(pulses)+selected)&1)
                tiny+=1
    plants=[plant(619000+10*s+2*advance+i,rows,s,advance)
            for s,advance,i in itertools.product((0,1),(0,1),(0,1))]
    permutation=list(range(83));random.Random(619999).shuffle(permutation)
    renamed={p:[permutation[x] for x in row] for p,row in rows.items()}
    results=[]
    for start,selected,advance in itertools.product((0,1,2),(0,1),(0,1)):
        actual=[certificate(rows,start,aux,advance,selected) for aux in range(83)]
        # Same search budget on a relabeled copy; results may choose another
        # first impossible eye, but all certificates are independently replayable.
        controls=[certificate(renamed,start,aux,advance,selected) for aux in range(83)]
        results.append(dict(start=start,selected=selected,aux_advances=advance,
                            actual=actual,control=controls))
        print(start,selected,advance,'excluded',sum(r['status']=='EXCLUDED' for r in actual),
              'control',sum(r['status']=='EXCLUDED' for r in controls),flush=True)
    paths=[source,HERE/'PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                tiny_cases=tiny,plants=plants,control_permutation=permutation,results=results)
    (HERE/'result.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
