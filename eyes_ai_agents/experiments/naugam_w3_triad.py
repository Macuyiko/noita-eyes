"""Independent physical validation of a joint three-card obstruction."""
import hashlib
import itertools
import json
from pathlib import Path
from ortools.sat.python import cp_model
from naugam_e3_offsets import trace
import naugam_private_returns as engine

HERE=Path(__file__).resolve().parent
D,S,K=8,31,37
CARDS=(5,37,40)


def physical(text,cards,extra=None):
    model=cp_model.CpModel()
    h=[model.new_int_var(0,K-1,'head') for _ in text]
    origin={c:model.new_int_var(0,82,'origin') for c in cards}
    model.add_all_different(list(origin.values()))
    for c in cards:
        pos=origin[c]
        for j,out in enumerate(text):
            nxt=model.new_int_var(0,82,'position')
            wrap=model.new_bool_var('wrap')
            if c==40 and extra is not None:
                active=model.new_bool_var('active')
                passive=model.new_bool_var('passive')
                for flag,pick in [(active,h[j]),(passive,h[j]+D)]:
                    model.add(pos==pick).only_enforce_if(flag)
                    model.add(pos!=pick).only_enforce_if(~flag)
                if out==40 or j==extra:model.add(active==1)
                model.add(nxt==pos+S+D*(active-passive)-83*wrap)
            elif c==out:
                model.add(pos==h[j])
                model.add(nxt==pos+D+S-83*wrap)
            else:
                model.add(pos!=h[j])
                passive=model.new_bool_var('passive')
                model.add(pos==h[j]+D).only_enforce_if(passive)
                model.add(pos!=h[j]+D).only_enforce_if(~passive)
                model.add(nxt==pos+S-D*passive-83*wrap)
            pos=nxt
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=45
    logs=[]
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    solver.log_callback=logs.append
    status=solver.solve(model)
    r=dict(cards=cards,status=solver.status_name(status),branches=solver.num_branches,
           search=any('Starting search at' in s for s in logs))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        word=[solver.value(x) for x in h]
        starts={c:solver.value(x) for c,x in origin.items()}
        emitted,_=trace(word,D,S)
        for t,slot in enumerate(emitted):
            for c,o in starts.items():
                if c==40 and extra is not None:
                    if text[t]==40 or t==extra:assert slot==o
                else:assert (slot==o)==(text[t]==c)
        r.update(word=word,starts=starts)
    return r


def main():
    source=HERE.parent/'data/corpus.json'
    panel=json.loads(source.read_bytes())['full']['W3']
    engine.D,engine.S=D,S
    left,right=70,115
    def fails(a,b):
        return engine.encode(panel[a:b],3000,tracked=set(CARDS))['status']=='excluded'
    while fails(left+1,right):left+=1
    while fails(left,right-1):right-=1
    cases=[]
    for a,b,cs in [(left,right,CARDS),(left+1,right,CARDS),(left,right-1,CARDS)]+[(left,right,p) for p in itertools.combinations(CARDS,2)]:
        cases.append(dict(start=a,end=b,**physical(panel[a:b],cs)))
    print([(r['start'],r['end'],r['cards'],r['status'],r['branches']) for r in cases])
    for p in itertools.combinations(CARDS,2):
        cases.append(dict(start=70,end=115,**physical(panel[70:115],p)))
    repeats={}
    for j in range(left,right):
        if panel[j] in CARDS:continue
        repeats[j]=physical(panel[left:right],CARDS,extra=j-left)
    print('possible partners',[(j,panel[j]) for j,v in repeats.items() if v['status']=='OPTIMAL'])
    files=(source,Path(__file__),HERE/'naugam_joined_w3.json')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cases=cases,possibleRepeatProbes=repeats,d=D,s=S,k=K,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
