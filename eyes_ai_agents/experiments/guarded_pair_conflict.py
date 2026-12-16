"""Smallest label sets that contradict a jointly pair-compatible fitted root."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from crib_seed_unknown_classes import rows_for


def viable(state,segment,tracked,tags,moves):
    if not segment:return True
    c=segment[0];h=state.index(c)
    if c in tracked:
        choices=[tags[h]-1] if tags[h] else []
    else:
        choices={k-1 for i,k in enumerate(tags) if k and state[i] not in tracked}
    return any(viable([state[i] for i in moves[k]],segment[1:],tracked,tags,moves) for k in choices)


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    layout=here/'guarded_card_hall.json';pairs=here/'guarded_pair_paths.json'
    heads=json.loads(layout.read_bytes())['results'];results={}
    for seed,rec in json.loads(pairs.read_bytes())['results'].items():
        if rec['full']['status']!='compatible':continue
        base=rows_for(int(seed))[0];moves=[base,[(x+1)%16 if x<16 else x for x in base]]
        tags=heads[seed]['fit']['tags'];root=np.argsort(rec['full']['slots']).tolist()
        states={};stops={}
        for name,row in rows.items():
            state=root.copy()
            for t,c in enumerate(row):
                if t==12:states[name]=state.copy()
                h=state.index(c);k=tags[h]
                if not k:break
                state=[state[i] for i in moves[k-1]]
            else:t=len(row)
            assert t>=12
            stops[name]=t
        name=min(stops,key=stops.get);end=stops[name];segment=rows[name][12:end+1]
        conflicts=[]
        if segment:
            for n in range(1,len(set(segment))+1):
                conflicts=[g for g in itertools.combinations(sorted(set(segment)),n)
                           if not viable(states[name],segment,set(g),tags,moves)]
                if conflicts:break
            assert conflicts and len(conflicts[0])>=3 and len(conflicts[0])<min(tags.count(1),tags.count(2))
        print(seed,name,end,segment,conflicts,flush=True)
        results[seed]=dict(stops=stops,first_panel=name,segment=segment,minimal=conflicts)
    files=[Path(__file__),layout,pairs,corpus,here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_pair_conflict.json').write_text(json.dumps(dict(results=results,coordinates='common root from joint pair fit; raw12:first unreadable inclusive on earliest failing panel',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()
