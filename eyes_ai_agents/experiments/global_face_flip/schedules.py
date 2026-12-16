import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('flip_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def prepare(rows,start,aux,aux_flip):
    events={}
    for p,row in rows.items():
        phase=0;local={x:[] for x in range(83)}
        for t in range(start,len(row)):
            x=row[t];local[x].append((t,phase))
            if x==aux:
                phase+=aux_flip
        events[p]=local
    return events

def certificate(rows,start,aux,aux_flip,selected):
    events=prepare(rows,start,aux,aux_flip)
    for a in range(83):
        if a==aux:
            continue
        failures=[]
        for b in range(83):
            if b in (a,aux):
                continue
            witness=core.failure(events,a,b,selected)
            if witness is None:
                break
            failures.append([b,*witness])
        else:
            assert len(failures)==81
            return dict(auxiliary=aux,status='EXCLUDED',eye=a,witnesses=failures)
    return dict(auxiliary=aux,status='UNRESOLVED')

def plant(seed,shape,selected,aux_flip):
    rng=random.Random(seed)
    labels=list(range(83));rng.shuffle(labels)
    faces=[labels[i:i+2] for i in range(0,82,2)];aux=labels[82]
    initial=list(range(41));rng.shuffle(initial)
    orientation=[rng.randrange(2) for _ in range(41)]
    rows={};inputs={}
    for p,model in shape.items():
        deck=initial[:];front=orientation[:];marker=rng.randrange(len(model))
        row=[];plain=[]
        for t in range(len(model)):
            if t==marker:
                row.append(aux);plain.append(41)
                front=[f^aux_flip for f in front]
            else:
                rank=rng.randrange(41);card=deck[rank]
                row.append(faces[card][front[card]]);plain.append(rank)
                front[card]^=selected;deck.pop(rank);deck.insert(0,card)
        rows[p]=row;inputs[p]=plain
    for start in (0,1,2):
        events=prepare(rows,start,aux,aux_flip)
        assert all(core.failure(events,*pair,selected) is None for pair in faces)
    return dict(seed=seed,global_flip=0,selected=selected,aux_flip=aux_flip,faces=faces,
                auxiliary=aux,initial=initial,orientation=orientation,rows=rows,inputs=inputs)

def main():
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    rules=((0,0),(0,1),(1,1))
    plants=[plant(619100+10*s+2*a+i,rows,s,a) for s,a in rules for i in (0,1)]
    permutation=list(range(83));random.Random(619999).shuffle(permutation)
    renamed={p:[permutation[x] for x in row] for p,row in rows.items()}
    results=[]
    for start,(s,a) in itertools.product((0,1,2),rules):
        actual=[certificate(rows,start,j,a,s) for j in range(83)]
        control=[certificate(renamed,start,j,a,s) for j in range(83)]
        results.append(dict(start=start,global_flip=0,selected=s,aux_flip=a,actual=actual,control=control))
        print(start,s,a,'excluded',sum(r['status']=='EXCLUDED' for r in actual),
              'control',sum(r['status']=='EXCLUDED' for r in control),flush=True)
    old=core.ROOT/'experiments/selected_face_flip/result.json'
    paths=[source,HERE/'run.py',HERE/'result.json',old,HERE/'SCHEDULE_PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
             plants=plants,control_permutation=permutation,results=results)
    (HERE/'schedules.json').write_text(json.dumps(out,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
