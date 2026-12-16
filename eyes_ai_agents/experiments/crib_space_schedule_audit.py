"""Check actual incoming-label schedules against fixed-position equality and bank identities."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from crib_fixed_space_partner import QUOTE,position_ids

HERE=Path(__file__).resolve().parent


def audit(txt,ct,partner_char,schedule):
    abc=[' ']+sorted(set(txt)-{' '});pt=np.array([abc.index(a) for a in txt])
    q=len(abc) if partner_char is None else abc.index(partner_char)
    incoming=np.full(len(txt),-1)
    times=[i for i,a in enumerate(txt) if a==' ']
    incoming[times]=schedule['incoming']
    ids=position_ids(pt,np.array(ct),83,q,incoming)
    phys=ids[:83*(len(txt)+1)].reshape(-1,83)
    heads=ids[phys.size:][:len(abc)+int(partner_char is None)]
    if len(set(heads))!=len(heads):return 'head collision'
    if any(len(set(row))!=83 for row in phys):return 'card collision'
    bank=set(schedule['initial'])
    color={}
    for t,state in enumerate(phys):
        for c,h in enumerate(state):
            b=c in bank
            if color.setdefault(int(h),b)!=b:return 'bank collision'
        if t<len(ct) and incoming[t]>=0:
            bank.remove(ct[t]);bank.add(incoming[t])
    return 'passes'


def main():
    source=HERE.parent/'data/corpus.json';search=HERE/'crib_fixed_space_partner.json'
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];base=QUOTE.replace('\n',' ').replace('us the reveal','us to reveal')
    out=[]
    for r in json.loads(search.read_bytes())['records']:
        if r['kind']!='target' or r['profile']!='to_reveal':continue
        txt=base[r['start']:r['start']+len(row)]
        for q,status,s in r['results']:
            if status=='fit':out.append((r['start'],q,audit(txt,row,q,s)))
    rng=random.Random(1626);plants=[]
    for mode in ('reserve','letter'):
        txt=base[6:6+len(row)];abc=[' ']+sorted(set(txt)-{' '})
        heads=dict(zip(abc,rng.sample(range(83),len(abc))))
        h=heads[' '];upper=h<41;q=next(c for c in range(83) if (c<41)!=upper and c not in heads.values())
        if mode=='letter':heads['t']=q
        moves={a:rng.sample(range(41),41)+rng.sample(range(41,83),42) for a in abc}
        p=list(range(83));p[h],p[q]=q,h;moves[' ']=p
        root=rng.sample(range(83),83);deck=root.copy();ct=[];entry=[]
        for a in txt:
            ct.append(deck[heads[a]])
            if a==' ':entry.append(deck[q])
            deck=[deck[x] for x in moves[a]]
        initial=root[:41] if upper else root[41:]
        assert audit(txt,ct,None if mode=='reserve' else 't',dict(initial=initial,incoming=entry))=='passes'
        plants.append(hashlib.sha256(json.dumps([root,heads,moves]).encode()).hexdigest())
    print(out)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(receipts=out,plants=plants,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,search,Path(__file__),HERE/'crib_fixed_space_partner.py')})))

if __name__=='__main__':main()
