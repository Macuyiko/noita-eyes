import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def advances(row,i,j,aux,g,a):
    auxiliary=row[i:j].count(aux)
    return g*(j-i-auxiliary)+a*auxiliary

def certificate(rows,start,r,g,s,a):
    assert r['status']=='EXCLUDED'
    aux=r['auxiliary'];eye=r['eye']
    assert eye!=aux
    expected=set(range(83))-{eye,aux}
    assert {w[0] for w in r['witnesses']}==expected and len(r['witnesses'])==81
    for partner,p,i,j,stored,cross in r['witnesses']:
        row=rows[p]
        assert start<=i<j<len(row)
        assert row[i] in (eye,partner) and row[j] in (eye,partner)
        assert not any(x in (eye,partner) for x in row[i+1:j])
        count=advances(row,i,j,aux,g,a)
        assert stored==count and cross==int(row[i]!=row[j])
        assert cross!=((count+s)&1)

def plant(p,shape,g,a):
    s=p['selected'];rng=random.Random(p['seed'])
    labels=list(range(83));rng.shuffle(labels)
    assert p['faces']==[labels[i:i+2] for i in range(0,82,2)] and p['auxiliary']==labels[82]
    initial=list(range(41));rng.shuffle(initial)
    front=[rng.randrange(2) for _ in range(41)]
    assert initial==p['initial'] and front==p['orientation']
    pair_of={v:i for i,pair in enumerate(p['faces']) for v in pair}
    for panel,model in shape.items():
        marker=rng.randrange(len(model));deck=initial[:];face=front[:]
        for t,eye in enumerate(p['rows'][panel]):
            code=41 if t==marker else rng.randrange(41)
            assert code==p['inputs'][panel][t]
            if code==41:
                assert eye==p['auxiliary']
                face=[v^a for v in face]
            else:
                card=pair_of[eye]
                assert deck.index(card)==code and p['faces'][card][face[card]]==eye
                face=[v^g for v in face];face[card]^=s
                deck.remove(card);deck=[card]+deck
        for code in reversed(p['inputs'][panel]):
            if code==41:
                face=[v^a for v in face]
            else:
                card=deck.pop(0);deck.insert(code,card)
                face[card]^=s;face=[v^g for v in face]
        assert deck==initial and face==front
        for start in (0,1,2):
            for x,y in p['faces']:
                where=[i for i in range(start,len(model)) if p['rows'][panel][i] in (x,y)]
                for i,j in zip(where,where[1:]):
                    row=p['rows'][panel]
                    assert int(row[i]!=row[j])==((advances(row,i,j,p['auxiliary'],g,a)+s)&1)

def old_selected_certificates(rows,old):
    checked=0
    for fit in old['results']:
        rejected={tuple(r['pair']):r['witness'] for r in fit['rejected']}
        for aux in range(83):
            eye=next(x for x in fit['isolated'] if x!=aux)
            for partner in set(range(83))-{eye,aux}:
                w=rejected[tuple(sorted((eye,partner)))];row=rows[w['panel']]
                i,j=w['start'],w['end']-1
                assert fit['start']<=i<j<len(row)
                assert row[i]==row[j] and row[i] in (eye,partner)
                assert not any(x in (eye,partner) for x in row[i+1:j])
                # Here g0s1A0: zero clock changes, but faces must differ.
                assert int(row[i]!=row[j])!=1
            checked+=1
    return checked

def main():
    source=ROOT/'data/corpus.json'
    files=[HERE/'result.json',HERE/'schedules.json']
    original,extra=[json.loads(p.read_bytes()) for p in files]
    for r in (original,extra):
        assert all(digest(ROOT/path)==h for path,h in r['hashes'].items())
    rows=json.loads(source.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    permutation=list(range(83));random.Random(619999).shuffle(permutation)
    assert permutation==original['control_permutation']==extra['control_permutation']
    renamed={p:[permutation[x] for x in row] for p,row in rows.items()}
    configs=set();actual=0;controls=0
    for item in original['results']+extra['results']:
        g=item.get('global_flip',1);s=item['selected']
        a=item.get('aux_flip',item.get('aux_advances'))
        start=item['start'];configs.add((g,s,a,start))
        for field,data in [('actual',rows),('control',renamed)]:
            assert [r['auxiliary'] for r in item[field]]==list(range(83))
            for r in item[field]:
                certificate(data,start,r,g,s,a)
                if field=='actual':
                    actual+=1
                else:
                    controls+=1
    for p in original['plants']:
        plant(p,rows,1,p['aux_advances'])
    for p in extra['plants']:
        plant(p,rows,0,p['aux_flip'])
    oldpath=ROOT/'experiments/selected_face_flip/result.json'
    old=json.loads(oldpath.read_bytes())
    actual+=old_selected_certificates(rows,old)
    oldrenamed={p:[old['control_permutation'][x] for x in row] for p,row in rows.items()}
    controls+=old_selected_certificates(oldrenamed,dict(results=old['controls']))
    configs.update((0,1,0,start) for start in (0,1,2))
    assert configs==set(itertools.product((0,1),(0,1),(0,1),(0,1,2)))
    assert actual==controls==1992
    tiny=0
    for g,s,a in itertools.product((0,1),repeat=3):
        for gap in range(1,9):
            for tail in itertools.product((0,1),repeat=gap-1):
                kinds=(0,)+tail # first emitted card is ordinary, then auxiliaries/others
                face=s
                for kind in kinds:
                    face^=a if kind else g
                assert face==((g*kinds.count(0)+a*kinds.count(1)+s)&1)
                tiny+=1
    paths=[source,*files,oldpath,HERE/'run.py',HERE/'schedules.py',HERE/'PLAN.md',HERE/'SCHEDULE_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                actual_configurations=actual,control_configurations=controls,
                exact_pair_witnesses=81*(actual+controls),new_physical_plants=14,
                literal_clock_cases=tiny,all_eight_schedules=True)
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
