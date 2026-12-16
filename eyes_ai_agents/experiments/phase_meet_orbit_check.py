import hashlib
import json
from pathlib import Path
import random
from phase_meet_schedule import beam,HERE
from phase_meet_cost import replay


def orbit(rows,marks):
    # All starts share phase zero. A marker fixes its label at this phase on
    # one cycle; a normal read can never emit that marker label at this phase.
    pos,neg=[],[]
    for row,seq in zip(rows,marks):
        phase=0
        for i,c in enumerate(row):
            rare=i in seq
            (pos if rare else neg).append((phase,c))
            phase+=1+rare
    out=[]
    for length in range(1,84):
        pairs={(t%length,c) for t,c in pos}
        if len(pairs)!=len({a for a,b in pairs}) or len(pairs)!=len({b for a,b in pairs}):continue
        if any((t%length,c) in pairs for t,c in neg):continue
        out.append(length)
    return out


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'phase_meet_schedule.json'
    rows=[p[1:] for p in json.loads(source.read_bytes())['full'].values()]
    rng=random.Random(1857)
    deck=rng.sample(range(83),83)
    plant=[];truth=[]
    for row in rows:
        t=rng.randrange(1,11)
        marks=[]
        while t<len(row):
            marks.append(t);t+=rng.randint(2,12)
        phase=0;ct=[]
        for i in range(len(row)):
            rare=i in marks
            h=0 if rare else rng.choice([82,*range(3,80,3)])
            ct.append(deck[(h+phase)%83]);phase+=1+rare
        plant.append(ct);truth.append(marks)
    assert 83 in orbit(plant,truth) and replay(plant,truth)
    true_set={(p,i) for p,line in enumerate(truth) for i in line}
    found=beam(plant,256,12)
    hit=None
    if found:
        pred={(p,i) for p,line in enumerate(found['marks']) for i in line}
        hit=dict(pred=len(pred),correct=len(true_set&pred),cycles=orbit(plant,found['marks']))
    controls=[]
    for idx in range(20):
        data=[]
        for row in rows:
            order=rng.sample(range(83),83)
            data.append([order[c] for c in row])
        fit=beam(data,256,12)
        controls.append(None if fit is None else dict(cost=fit['cost'],cycles=orbit(data,fit['marks'])))
    actual=json.loads(prev.read_bytes())['results'][0]
    return dict(target={k:orbit(rows,actual[k]['marks']) for k in ('free','bounded')},
                planted_reads=len(true_set),plant_fit=hit,plant_lengths=orbit(plant,truth),
                plant_key_sha256=hashlib.sha256(bytes(deck)).hexdigest(),control=controls,seed=1857,
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [source,prev,Path(__file__),HERE/'phase_meet_schedule.py']})


if __name__=='__main__':print(json.dumps(main(),separators=(',',':')))
