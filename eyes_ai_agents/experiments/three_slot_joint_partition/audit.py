from pathlib import Path
import json,hashlib,math,collections,itertools
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_bytes())
def inspect(chart,row,ct):
    state=list(row['deck']);word=row['word']
    assert sorted(state)==list(range(83)) and len(word)==len(ct)
    bound=set()
    origin=list(range(83))
    for c,u in zip(ct,word):
        slot=state.index(c);assert slot==2*u+1
        tail=slot+1;z=chart[u];bound.add(origin[slot])
        for deck in (state,origin):
            old=deck.copy()
            deck[slot],deck[tail],deck[z]=old[z],old[slot],old[tail]
    assert len(bound)==len(set(ct))
    for c,u in zip(reversed(ct),reversed(word)):
        tail=state.index(c);assert tail==2*u+2
        head=tail-1;z=chart[u];old=state.copy()
        state[head],state[tail],state[z]=old[tail],old[z],old[head]
    assert state==row['deck']
    return math.factorial(83-len(bound))
def matches(panels):
    ranges=[('E2',41,'E2',76,30),('E4',59,'E5',60,31),('E4',70,'W4',73,32)]
    return [sum(panels[a]['word'][i+t]==panels[b]['word'][j+t] for t in range(n)) for a,i,b,j,n in ranges]
def main():
    source=HERE.parent/'three_slot_chart_transfer/all_panels.json';corpus=ROOT/'data/corpus.json'
    original=load(source);chart=original['recipe'];rows=load(corpus)['full']
    assert len(chart)==41 and sum(map(len,rows.values()))==1036
    for u in range(41):
        seen=set()
        while chart[u]:
            assert u not in seen and 0<=chart[u]<83
            seen.add(u);u=(chart[u]-1)//2
    g=load(HERE/'growth.json');fits=g['fits']['both']
    solution=dict(recipe=chart,panels=original['panels'].copy())
    for p,r in fits.items():
        assert r['raw']==[0,len(rows[p])]
        solution['panels'][p]=dict(deck=r['deck'],word=r['word'])
    panels=solution['panels']
    completions=math.prod(inspect(chart,panels[p],ct) for p,ct in rows.items())
    assert matches(panels)==[30,31,32]
    assert panels['E2']==original['panels']['E2']
    (HERE/'all_93.json').write_text(json.dumps(solution,indent=2))
    checks={}
    for chk in ['initial','extended','growth']:
        data=load(HERE/(chk+'.json'));n=0
        for tag,pair in data['fits'].items():
            for p,r in pair.items():
                a,b=r['raw'];ct=(data['plant'] if tag.endswith('plant') else rows)[p][a:b]
                inspect(chart,r,ct);n+=1
            for p,src,q,dst,length in [('E4',59,'E5',60,31),('E4',70,'W4',73,32)]:
                if q not in pair:continue
                a=src-pair[p]['raw'][0];b=dst-pair[q]['raw'][0]
                assert pair[p]['word'][a:a+length]==pair[q]['word'][b:b+length]
        checks[chk]=n
    control=load(HERE/'controls36.json')
    assert sorted(control['scores']['0'])==sorted(g['scores']['both'])
    assert next(v for k,v in control['fits'].items() if k.startswith('0_'))==fits
    for ds,panels_ct in control['rows'].items():
        for p,ct in panels_ct.items():
            a,b={'E4':(59,102),'E5':(60,91),'W4':(73,105)}[p]
            assert ct[a:b]==rows[p][a:b] and sorted(ct)==sorted(rows[p])
            for lag in range(1,5):
                assert sum(x==y for x,y in zip(ct,ct[lag:]))==sum(x==y for x,y in zip(rows[p],rows[p][lag:]))
    for name,fit in control['fits'].items():
        ds=name.split('_')[0]
        for p,r in fit.items():inspect(chart,r,control['rows'][ds][p])
        assert matches(panels|fit)==[30,31,32]
    paths=[source,corpus]+[HERE/f for f in ['all_93.json','search.cpp','grow.cpp','experiment.py','extended.py','grow.py','controls.py','audit.py','initial.json','extended.json','growth.json','controls.json','controls36.json','controls36.py','ambiguity.py','ambiguity.json']]
    counts={ds:sum(m>=128 and e==0 for m,e in rs) for ds,rs in control['scores'].items()}
    out=dict(cells=1036,ties=matches(panels),codes_used=len(set().union(*(set(r['word']) for r in panels.values()))),fixed_word_deck_completions=str(completions),other_verified_cases=checks,matched_successes=counts,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2))
    print({k:v for k,v in out.items() if k!='hashes'})
if __name__=='__main__':main()


