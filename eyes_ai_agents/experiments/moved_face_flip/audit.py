import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def check_certificate(rows,item,r):
    start=item['start'];g=item['g'];a=item['a'];f0=item['f0'];f1=item['f1']
    assert r['status']=='EXCLUDED'
    aux=r['auxiliary'];eye=r['eye'];partners=set(range(83))-{aux,eye}
    assert {w[0] for w in r['witnesses']}==partners and len(r['witnesses'])==81
    for partner,name,i,j,clock_gap,cross,prior,extra in r['witnesses']:
        row=rows[name]
        assert start<=i<j<len(row) and row[i] in (eye,partner) and row[j] in (eye,partner)
        assert not any(x in (eye,partner) for x in row[i+1:j])
        previous=next((x for x in reversed(row[start:i]) if x!=aux),None)
        assert previous is not None and previous==prior
        e=f0 if previous in (eye,partner) else f1
        auxiliary=row[i:j].count(aux)
        pulse=g*(j-i-auxiliary)+a*auxiliary
        assert clock_gap==pulse and extra==e and cross==int(row[i]!=row[j])
        assert cross!=((pulse+e)&1)

def physical(p,shape):
    rng=random.Random(p['seed']);labels=list(range(83));rng.shuffle(labels)
    assert p['faces']==[labels[i:i+2] for i in range(0,82,2)] and p['auxiliary']==labels[82]
    initial=list(range(41));rng.shuffle(initial)
    front=[rng.randrange(2) for _ in range(41)]
    assert initial==p['initial'] and front==p['orientation']
    face_of={v:i for i,pair in enumerate(p['faces']) for v in pair}
    g,a,f0,f1=(p[k] for k in ('g','a','f0','f1'));aux=p['auxiliary']
    for name,model in shape.items():
        marker=rng.randrange(len(model));deck=initial[:];state=front[:];previous_card=None
        for t,eye in enumerate(p['rows'][name]):
            code=41 if t==marker else rng.randrange(41)
            assert code==p['inputs'][name][t]
            if code==41:
                assert eye==aux
                state=[v^a for v in state]
            else:
                card=face_of[eye]
                assert deck.index(card)==code and p['faces'][card][state[card]]==eye
                if previous_card is not None:
                    assert (card==previous_card)==(code==0)
                state=[v^g for v in state];state[card]^=f0 if code==0 else f1
                deck.remove(card);deck=[card]+deck;previous_card=card
        for code in reversed(p['inputs'][name]):
            if code==41:
                state=[v^a for v in state]
            else:
                card=deck.pop(0);deck.insert(code,card)
                state[card]^=f0 if code==0 else f1;state=[v^g for v in state]
        assert deck==initial and state==front
        row=p['rows'][name]
        for start in (0,1,2):
            for x,y in p['faces']:
                where=[i for i in range(start,len(row)) if row[i] in (x,y)]
                for i,j in zip(where,where[1:]):
                    previous=next((z for z in reversed(row[start:i]) if z!=aux),None)
                    if previous is None:
                        continue
                    extra=f0 if previous in (x,y) else f1
                    auxiliary=row[i:j].count(aux)
                    pulse=g*(j-i-auxiliary)+a*auxiliary
                    assert int(row[i]!=row[j])==((pulse+extra)&1)

def main():
    source=ROOT/'data/corpus.json';record=HERE/'result.json'
    result=json.loads(record.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in result['hashes'].items())
    rows=json.loads(source.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    for p in result['plants']:
        physical(p,rows)
    assert len(result['plants'])==16
    permutation=list(range(83));random.Random(621999).shuffle(permutation)
    assert permutation==result['control_permutation']
    renamed={p:[permutation[x] for x in row] for p,row in rows.items()}
    actual=0;control=0;rules=set()
    for item in result['results']:
        rules.add(tuple(item[k] for k in ('start','g','a','f0','f1')))
        for field,data in [('actual',rows),('control',renamed)]:
            assert [r['auxiliary'] for r in item[field]]==list(range(83))
            for r in item[field]:
                check_certificate(data,item,r)
                if field=='actual':
                    actual+=1
                else:
                    control+=1
    expected={(start,g,a,f0,f1) for start,g,a,(f0,f1) in
              itertools.product((0,1,2),(0,1),(0,1),((0,1),(1,0)))}
    assert rules==expected and actual==control==1992
    oldpath=ROOT/'experiments/global_face_flip/audit.json'
    old=json.loads(oldpath.read_bytes())
    assert old['all_eight_schedules'] and old['actual_configurations']==1992
    assert all(digest(ROOT/p)==h for p,h in old['hashes'].items())
    # Direct top-card identity calibration across all tiny ordered states.
    tiny=0
    for order in itertools.permutations(range(3)):
        for first,second in itertools.product(range(3),repeat=2):
            deck=list(order);emitted=deck.pop(first);deck.insert(0,emitted)
            assert (deck[second]==emitted)==(second==0)
            tiny+=1
    paths=[source,record,HERE/'run.py',HERE/'PLAN.md',oldpath,Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
             physical_plants=16,new_actual_configurations=actual,new_control_configurations=control,
             new_raw_partner_witnesses=81*(actual+control),top_identity_cases=tiny,
             combined_constant_and_top_exception_schedules=16,unknown_initial_top_preserved=True)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='hashes'}))

if __name__=='__main__':
    main()
