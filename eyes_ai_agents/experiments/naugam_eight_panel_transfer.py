"""Learn normalized heads on eight panels; search the ninth with the frozen chart."""
import csv
import hashlib
import json
import re
from pathlib import Path

from naugam_joint_field_chart import build_table, corpus, forecast, here, joint, placements, plant, source


def charts(word, row, frozen, rate, cap=15000):
    nodes = 0
    capped = False
    solutions = []
    def run(t, deck, heads, origins, labels):
        nonlocal nodes,capped
        while t<len(row):
            ch,c = word[t],row[t]
            if ch not in heads:
                for i in sorted(set(range(83))-set(heads.values())):
                    if nodes>=cap:
                        capped = True
                        return
                    nodes += 1
                    run(t,deck.copy(),{**heads,ch:i},origins.copy(),labels.copy())
                return
            i = heads[ch]
            origin = deck[i]
            if origins.get(origin,c)!=c or labels.get(c,origin)!=origin:
                return
            origins[origin],labels[c] = c,origin
            j = (i+1)%83
            deck[i],deck[j] = deck[j],deck[i]
            deck[:] = deck[-rate:]+deck[:-rate]
            t += 1
        solutions.append(heads)
    run(0,list(range(83)),frozen,{}, {})
    return solutions,capped


def transfer(fields, panels, table):
    training = {n:r for n,r in panels.items() if n!='E1'}
    result = joint(fields,training,table)
    row = panels['E1']
    hits = None
    recovered = []
    capped = any(v['cap'] for v in result['by_rate'].values())
    for r,v in result['by_rate'].items():
        for a in v['accepted']:
            if hits is None:
                hits = placements(fields,row,table)
            for f,i,rate in hits:
                if r!=rate:
                    continue
                word = fields[f][i:i+len(row)]
                solutions,cap = charts(word[:-16],row[:-16],a['heads'],r)
                capped |= cap
                for heads in solutions:
                    check = forecast([(word,row)],heads,r)
                    recovered.append(dict(chosen={**a['chosen'],'E1':(f,i)},rate=r,
                                          new_heads=len(heads)-len(a['heads']),
                                          extension=check,train_extension=a['extension']))
    return dict(training=result,recovered=recovered,cap=capped)


if __name__ == '__main__':
    rows = json.loads(corpus.read_bytes())['full']
    with source.open(encoding='utf-8-sig',newline='') as fh:
        fields = {k:re.sub('[^a-z]','',r[1].lower().replace(r'\n',' ')).encode()
                  for k,r in enumerate(csv.reader(fh)) if k and len(r)>1}
    reverse = {k:v[::-1] for k,v in fields.items()}
    table = build_table()
    plants = []
    for seed,d,s in [(1958001,19,21),(1958002,13,31)]:
        panels,truth,key_hash = plant(fields,rows,seed,d,s)
        actual = transfer(fields,panels,table)
        control = transfer(reverse,panels,table)
        def words(choices):
            return tuple(fields[f][i:i+len(panels[n])] for n,(f,i) in sorted(choices.items()))
        hits = actual['recovered']
        gate = (bool(hits) and all(words(h['chosen'])==words(truth) and h['rate']==s*pow(d,-1,83)%83
                and h['extension'] and h['train_extension'] for h in hits)
                and not actual['cap'] and not control['cap'] and not control['recovered'])
        plants.append(dict(seed=seed,key_hash=key_hash,gate=gate,result=actual,control=control))
        print(seed,gate,len(hits),actual['cap'],flush=True)
    target = {}
    if all(p['gate'] for p in plants):
        for h in (0,1):
            for label,bank in [('forward',fields),('reverse',reverse)]:
                target[f'{h}/{label}']=transfer(bank,{n:r[h:] for n,r in rows.items()},table)
    sources = (source,corpus,Path(__file__),*[here/(s+'.py') for s in (
        'naugam_joint_field_chart','hermetic_naugam_returns','naugam_game_fields','naugam_source_loops','naugam_source_propagation')])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(plants=plants,target=target,
        coordinates='Eight raw[h,end-16) training; E1 held apart, its last16 withheld from source selection. Source aliases scored by normalized text. Previously exposed target.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}),indent=1))
