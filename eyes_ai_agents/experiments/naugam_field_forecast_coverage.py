"""Blind transfer with prospective abstention at an untrained plaintext head."""
import csv
import hashlib
import json
import re
from pathlib import Path

from naugam_eight_panel_transfer import build_table, corpus, here, plant, source, transfer


def audit(fields,panels,chart,rate):
    heads = {int(c):v for c,v in chart['heads'].items()}
    records = {}
    for n,(f,i) in chart['chosen'].items():
        row = panels[n]
        word = fields[f][i:i+len(row)]
        deck = list(range(83))
        origins,labels = {},{}
        log = []
        stop = None
        for t,(letter,c) in enumerate(zip(word,row)):
            if letter not in heads:
                stop = dict(t=t,letter=chr(letter))
                break
            a = heads[letter]
            origin = deck[a]
            prediction = origins.get(origin)
            correct = (prediction==c if prediction is not None else c not in labels)
            if t>=len(row)-16:
                log.append(dict(t=t,prediction=prediction,observed=c,correct=correct))
            else:
                assert correct
            if not correct:
                break
            labels[c],origins[origin] = origin,c
            b = (a+1)%83
            deck[a],deck[b] = deck[b],deck[a]
            deck = deck[-rate:]+deck[:-rate]
        records[n]=dict(stop=stop,log=log)
    return records


def measure(fields,panels,result):
    audits = []
    for r,v in result['training']['by_rate'].items():
        for a in v['accepted']:
            records = audit(fields,panels,a,int(r))
            log = [cell for rec in records.values() for cell in rec['log']]
            audits.append(dict(rate=int(r),literals=sum(c['prediction'] is not None for c in log),
                               covered=len(log),correct=all(c['correct'] for c in log),records=records))
    return audits


if __name__ == '__main__':
    rows = json.loads(corpus.read_bytes())['full']
    with source.open(encoding='utf-8-sig',newline='') as fh:
        fields = {k:re.sub('[^a-z]','',r[1].lower().replace(r'\n',' ')).encode()
                  for k,r in enumerate(csv.reader(fh)) if k and len(r)>1}
    reverse = {k:v[::-1] for k,v in fields.items()}
    oldfile = here/'naugam_eight_panel_transfer.json'
    old = json.loads(oldfile.read_bytes())['plants'][0]
    panels,_,key = plant(fields,rows,old['seed'],19,21)
    assert key==old['key_hash']
    diagnosis = measure(fields,panels,old['result'])
    table = build_table()
    plants = []
    for seed,d,s in [(1961001,33,8),(1961002,30,11)]:
        panels,truth,key = plant(fields,rows,seed,d,s)
        actual = transfer(fields,panels,table)
        control = transfer(reverse,panels,table)
        audits = measure(fields,panels,actual)
        def words(choices):
            return tuple(fields[k][i:i+len(panels[n])] for n,(k,i) in sorted(choices.items()))
        found = actual['recovered']
        gate = (bool(found) and all(words(h['chosen'])==words(truth) and h['rate']==s*pow(d,-1,83)%83
                                    and h['extension'] for h in found)
                and all(a['correct'] and a['literals']>=60 for a in audits)
                and not actual['cap'] and not control['cap'] and not control['recovered'])
        print(seed,gate,[(a['covered'],a['literals'],a['correct']) for a in audits],len(found),flush=True)
        plants.append(dict(seed=seed,key_hash=key,gate=gate,result=actual,control=control,audits=audits))
    target = {}
    if all(p['gate'] for p in plants):
        for h in (0,1):
            for label,bank in [('forward',fields),('reverse',reverse)]:
                panels = {n:r[h:] for n,r in rows.items()}
                result = transfer(bank,panels,table)
                target[f'{h}/{label}']=dict(result=result,audits=measure(bank,panels,result))
                print(h,label,result['training']['panels_screened'],result['training']['individual_rates'],flush=True)
    paths = [source,corpus,oldfile,Path(__file__)]+[here/(s+'.py') for s in (
        'naugam_eight_panel_transfer','naugam_joint_field_chart','hermetic_naugam_returns','naugam_game_fields','naugam_source_loops','naugam_source_propagation')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(diagnosis=diagnosis,plants=plants,target=target,
        coordinates='All eight raw[h,end-16) training; E1 held apart, last16 reserved. Stop each training-panel forecast at first unseen letter. Target historically exposed.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
