"""Read-head domains learned on E3, queried at shared states of other panels."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from crib_exchange_residence import propagate
from crib_fixed_space_partner import position_ids, QUOTE


def domains(txt, row, queries, partners):
    alphabet = [' '] + sorted(set(txt) - {' '})
    pt = np.array([alphabet.index(a) for a in txt])
    states, roles, seg, _ = propagate(txt,row,42,83)
    table = {t:[set() for _ in range(83)] for t in queries}
    for q in partners:
        partner = len(alphabet) if q is None else alphabet.index(q)
        ids = position_ids(pt,np.array(row),83,partner,np.full(len(pt),-1))
        phys = ids[:(len(row)+1)*83].reshape(-1,83)
        heads = ids[phys.size:phys.size+len(alphabet)]
        if len(set(heads)) != len(heads) or any(len(set(r))<83 for r in phys):
            continue
        times = {}
        for t,r in enumerate(phys):
            for x in r: times[x] = times.get(x,0) | (1<<t)
        for t,entries in table.items():
            for c,x in enumerate(phys[t]):
                bank=states[seg[t]][c]
                for a,h in zip(alphabet,heads):
                    if bank>=0 and roles[a]>=0 and bank!=roles[a]: continue
                    if x==h or (x not in heads and not times.get(x,0)&times.get(h,0)):
                        entries[c].add(a)
                if x not in heads: entries[c].add('<unseen>')
    return table


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    row=rows['E3']
    txt=QUOTE.replace('\n',' ').replace('us the reveal','us to reveal')[6:6+len(row)]
    queries={}
    for name,r in rows.items():
        if name=='E3':continue
        t=next(i for i in range(1,min(len(r),len(row))) if r[i]!=row[i])
        for pos in (0,t):
            queries.setdefault((pos,r[pos]),[]).append(name)
    partners=[None,*sorted(set(txt)-{' '})]
    positions=sorted({t for t,c in queries})
    result=domains(txt,row,positions,partners)
    report=[]
    for (t,c),names in queries.items():
        possible=result[t][c]
        alternatives=[len(x) for k,x in enumerate(result[t]) if k!=row[t]]
        report.append(dict(t=t,card=c,panels=names,allowed=sorted(possible),
            count=len(possible),alternatives_at_least_as_narrow=sum(x<=len(possible) for x in alternatives)))
    rng=random.Random(1630)
    controls=[]
    for j in range(8):
        heads={' ':rng.randrange(42)}
        free=rng.sample([x for x in range(83) if x!=heads[' ']],len(set(txt))-1)
        heads.update(zip(sorted(set(txt)-{' '}),free))
        q=rng.randrange(42,83)
        partner=next((a for a,h in heads.items() if h==q),None)
        moves={a:rng.sample(range(42),42)+rng.sample(range(42,83),41) for a in heads}
        perm=list(range(83));perm[heads[' ']],perm[q]=q,heads[' '];moves[' ']=perm
        root=rng.sample(range(83),83);deck=root;ct=[];truth={}
        for t,a in enumerate(txt):
            if t in positions:truth[t]={deck[h]:ch for ch,h in heads.items()}
            ct.append(deck[heads[a]]);deck=[deck[x] for x in moves[a]]
        fit=domains(txt,ct,positions,[partner])
        for t,d in truth.items():
            for c,opts in enumerate(fit[t]): assert d.get(c,'<unseen>') in opts
        controls.append(hashlib.sha256(json.dumps([root,heads,moves]).encode()).hexdigest())
    files=[Path(__file__),corpus,here/'crib_exchange_residence.py',here/'crib_fixed_space_partner.py',here/'naugam_transcribing_scan.py']
    here.joinpath('crib_shared_state_reads.json').write_text(json.dumps(dict(records=report,controls=controls,
        coordinates='raw0, shared root; post-header shared first move; E3 previously examined, other openings exposed',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
    for r in report: print(r['t'],r['card'],r['panels'],r['count'],r['alternatives_at_least_as_narrow'],r['allowed'] if r['count']<8 else '')

if __name__=='__main__':main()
