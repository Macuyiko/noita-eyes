"""Join source placements through shared letter heads, then replay a frozen chart."""
import csv
import hashlib
import json
import random
import re
from pathlib import Path

from hermetic_naugam_returns import ALL, screen, values
from naugam_game_fields import build_table, corpus, here, placements, source


def forecast(entries, heads, rate):
    correct = known = 0
    for word, row in entries:
        deck = list(range(83))
        origins, labels = {}, {}
        for t, (ch,c) in enumerate(zip(word,row)):
            if ch not in heads:
                return None
            i = heads[ch]
            origin = deck[i]
            if origins.get(origin,c)!=c or labels.get(c,origin)!=origin:
                return None
            if t >= len(row)-16:
                correct += 1
                known += origin in origins
            origins[origin],labels[c] = c,origin
            j = (i+1)%83
            deck[i],deck[j] = deck[j],deck[i]
            deck = deck[-rate:]+deck[:-rate]
    return dict(cells=correct,previously_seen=known)


def chart(word, cipher, rate, domains):
    ref = word[0]
    budget = 300
    def visit(dom):
        nonlocal budget
        if budget == 0:
            return 'capped',None
        budget -= 1
        dom = screen(word,cipher,rate,dom)
        if not dom:
            return 'excluded',None
        choices = [(dom[ref,c].bit_count(),c) for c in set(word) if dom[ref,c].bit_count()>1]
        if not choices:
            return 'candidate',{c:next(values(dom[ref,c])) for c in set(word)}
        _,c = min(choices)
        for h in values(dom[ref,c]):
            trial = dom.copy()
            trial[ref,c],trial[c,ref] = 1<<h,1<<((-h)%83)
            status, result = visit(trial)
            if status != 'excluded':
                return status,result
        return 'excluded',None
    return visit(domains)


def joint(fields, panels, table):
    # Eliminate a rate as soon as any panel has no source placement.
    fits = {}
    rates = set(range(1,83))
    for n in sorted(panels,key=lambda name:-len(panels[name])):
        fits[n] = placements(fields,panels[n],table)
        rates &= {r for _,_,r in fits[n]}
        if not rates:
            break
    report = dict(panels_screened=list(fits),individual_rates=sorted(rates),by_rate={})
    for rate in sorted(rates):
        options = {n:[(f,i) for f,i,r in hits if r==rate] for n,hits in fits.items()}
        order = sorted(options,key=lambda n:len(options[n]))
        nodes = 0
        accepted = []
        capped = False
        def branch(depth, word, cipher, dom, chosen):
            nonlocal nodes,capped
            if depth==len(order):
                status,heads = chart(word,cipher,rate,dom)
                if status=='capped':
                    capped = True
                if heads is not None:
                    entries = [(fields[f][i:i+len(panels[n])],panels[n]) for n,(f,i) in chosen.items()]
                    # Check training with a complete physical replay (every origin and eye bijective).
                    if forecast([(w[:-16],r[:-16]) for w,r in entries],heads,rate) is None:
                        capped = True  # further charts under this placement not enumerated
                        return
                    accepted.append(dict(chosen=chosen,heads=heads,extension=forecast(entries,heads,rate)))
                return
            n = order[depth]
            row = panels[n][:-16]
            for f,i in options[n]:
                if nodes>=2000:
                    capped = True
                    return
                nodes += 1
                extra = fields[f][i:i+len(row)]
                inputs = word+extra
                outputs = cipher+[depth*83+c for c in row]
                trial = dict(dom)
                for a in set(inputs):
                    for b in set(inputs):
                        trial.setdefault((a,b),1 if a==b else ALL-1)
                narrowed = screen(inputs,outputs,rate,trial)
                if narrowed:
                    branch(depth+1,inputs,outputs,narrowed,{**chosen,n:(f,i)})
        branch(0,b'',[],{}, {})
        report['by_rate'][rate]=dict(nodes=nodes,cap=capped,accepted=accepted)
    return report


def plant(fields,rows,seed,d,s):
    rng = random.Random(seed)
    heads = rng.sample(range(37),26)
    panels,truth,decks = {},{},{}
    for n,r in rows.items():
        length = len(r)-1
        f = rng.choice([f for f,v in fields.items() if len(v)>=length])
        i = rng.randrange(len(fields[f])-length+1)
        truth[n] = (f,i)
        deck = rng.sample(range(83),83)
        decks[n] = deck.copy()
        out = []
        for ch in fields[f][i:i+length]:
            a = heads[ch-97]
            out.append(deck[a])
            b = (a+d)%83
            deck[a],deck[b] = deck[b],deck[a]
            deck = deck[-s:]+deck[:-s]
        panels[n] = out
    return panels,truth,hashlib.sha256(json.dumps([heads,decks,d,s]).encode()).hexdigest()


if __name__ == '__main__':
    rows = json.loads(corpus.read_bytes())['full']
    with source.open(encoding='utf-8-sig',newline='') as fh:
        fields = {k:re.sub('[^a-z]','',r[1].lower().replace(r'\n',' ')).encode()
                  for k,r in enumerate(csv.reader(fh)) if k and len(r)>1}
    reverse = {k:v[::-1] for k,v in fields.items()}
    table = build_table()
    plants = []
    for seed,d,s in [(1954001,33,8),(1957001,30,11)]:
        data,truth,key_hash = plant(fields,rows,seed,d,s)
        result = joint(fields,data,table)
        control = joint(reverse,data,table)
        rate = s*pow(d,-1,83)%83
        recovered = [(r,a) for r,v in result['by_rate'].items() for a in v['accepted']]
        gate = (len(recovered)==1 and recovered[0][0]==rate and recovered[0][1]['chosen']==truth
                and recovered[0][1]['extension'] is not None
                and not any(v['cap'] for v in result['by_rate'].values())
                and not any(v['accepted'] or v['cap'] for v in control['by_rate'].values()))
        plants.append(dict(seed=seed,key_hash=key_hash,gate=gate,result=result,control=control))
        print(seed,gate,[(r,v['nodes'],v['cap'],len(v['accepted'])) for r,v in result['by_rate'].items()],flush=True)
    target = {}
    if all(p['gate'] for p in plants):
        for h in (0,1):
            for label,bank in [('forward',fields),('reverse',reverse)]:
                target[f'{h}/{label}']=joint(bank,{n:r[h:] for n,r in rows.items()},table)
    files = (Path(__file__),source,corpus,here/'hermetic_naugam_returns.py',here/'naugam_game_fields.py',here/'naugam_source_loops.py',here/'naugam_source_propagation.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(plants=plants,target=target,
        coordinates='All raw[h,end-16) training; raw[end-16,end) forecast. Target previously seen. Private decks, shared normalized heads.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
