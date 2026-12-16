import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def prepare(rows,start,aux,g,a):
    result={}
    for name,row in rows.items():
        clock=0;previous=None;local={x:[] for x in range(83)}
        for t in range(start,len(row)):
            eye=row[t];local[eye].append((t,clock,previous))
            if eye==aux:
                clock+=a
            else:
                clock+=g;previous=eye
        result[name]=local
    return result

def failure(events,x,y,f0,f1):
    for name,local in events.items():
        projected=sorted([(t,c,p,0) for t,c,p in local[x]]+[(t,c,p,1) for t,c,p in local[y]])
        for (i,ci,prior,fi),(j,cj,_,fj) in zip(projected,projected[1:]):
            if prior is None:
                continue
            extra=f0 if prior in (x,y) else f1
            if (fi^fj)!=((cj-ci+extra)&1):
                return [name,i,j,cj-ci,fi^fj,prior,extra]
    return None

def certificate(rows,start,aux,g,a,f0,f1):
    events=prepare(rows,start,aux,g,a)
    for x in range(83):
        if x==aux:
            continue
        witnesses=[]
        for y in range(83):
            if y in (x,aux):
                continue
            w=failure(events,x,y,f0,f1)
            if w is None:
                break
            witnesses.append([y,*w])
        else:
            assert len(witnesses)==81
            return dict(auxiliary=aux,status='EXCLUDED',eye=x,witnesses=witnesses)
    return dict(auxiliary=aux,status='UNRESOLVED')

def plant(seed,shape,g,a,f0,f1):
    rng=random.Random(seed);labels=list(range(83));rng.shuffle(labels)
    faces=[labels[i:i+2] for i in range(0,82,2)];aux=labels[82]
    initial=list(range(41));rng.shuffle(initial)
    orientation=[rng.randrange(2) for _ in range(41)]
    rows={};inputs={}
    for name,model in shape.items():
        deck=initial[:];front=orientation[:];marker=rng.randrange(len(model));row=[];plain=[]
        for t in range(len(model)):
            if t==marker:
                row.append(aux);plain.append(41);front=[v^a for v in front]
            else:
                rank=rng.randrange(41);card=deck[rank]
                row.append(faces[card][front[card]]);plain.append(rank)
                front=[v^g for v in front];front[card]^=f0 if rank==0 else f1
                deck.pop(rank);deck.insert(0,card)
        rows[name]=row;inputs[name]=plain
    for start in (0,1,2):
        events=prepare(rows,start,aux,g,a)
        assert all(failure(events,*pair,f0,f1) is None for pair in faces)
    return dict(seed=seed,g=g,a=a,f0=f0,f1=f1,faces=faces,auxiliary=aux,initial=initial,
                orientation=orientation,rows=rows,inputs=inputs)

def main():
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rules=list(itertools.product((0,1),(0,1),((0,1),(1,0))))
    plants=[plant(621000+10*j+i,rows,g,a,*flip) for j,(g,a,flip) in enumerate(rules) for i in (0,1)]
    permutation=list(range(83));random.Random(621999).shuffle(permutation)
    renamed={p:[permutation[x] for x in row] for p,row in rows.items()}
    results=[]
    for start,(g,a,(f0,f1)) in itertools.product((0,1,2),rules):
        actual=[certificate(rows,start,j,g,a,f0,f1) for j in range(83)]
        control=[certificate(renamed,start,j,g,a,f0,f1) for j in range(83)]
        results.append(dict(start=start,g=g,a=a,f0=f0,f1=f1,actual=actual,control=control))
        print(start,g,a,f0,f1,'excluded',sum(r['status']=='EXCLUDED' for r in actual),
              'control',sum(r['status']=='EXCLUDED' for r in control),flush=True)
    old=ROOT/'experiments/global_face_flip/audit.json'
    paths=[source,old,HERE/'PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},plants=plants,
                control_permutation=permutation,results=results)
    (HERE/'result.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
