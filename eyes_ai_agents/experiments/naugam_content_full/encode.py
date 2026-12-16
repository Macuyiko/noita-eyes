import itertools,json
import reference_core
from reference_core import HERE,ROOT,sha,digest,values,write,verify_clauses,decode_model

def derived(rows,param,assignments):
    n,d,s,k=param;known={(i,t):h for i,t,h in assignments};pins=set()
    for i,j in itertools.combinations(range(len(rows)),2):
        if rows[i][0]==rows[j][0]:continue
        deck=list(range(n));deck=deck[-s:]+deck[:-s]if s else deck
        for t in range(1,min(len(rows[i]),len(rows[j]))):
            if (i,t)not in known or(j,t)not in known:break
            if known[i,t]!=known[j,t]or rows[i][t]!=rows[j][t]or rows[i][t]in [rows[i][0],rows[j][0]]:break
            h=known[i,t];pins.add((deck[h],rows[i][t]));q=(h+d)%n;deck[h],deck[q]=deck[q],deck[h]
            deck=deck[-s:]+deck[:-s]if s else deck
    return sorted(pins)

def build(rows,param,assignments=None):
    c,z=reference_core.build(rows,param);assignments=assignments or[];base=len(c.clauses)
    pins=derived(rows,param,assignments);units=[]
    for i,t,h in assignments:
        assert 0<=t<len(rows[i]);e=z['paths'][i][t];assert h<len(z['heads'][e]);units.append([z['heads'][e][h]])
    for q,code in pins:
        for b,v in enumerate(z['root'][q]):units.append([v if code>>b&1 else-v])
    for seq in units:c.clause(*seq)
    z.update(condition=dict(assignments=assignments,pins=pins,base_clauses=base,units=units),clauses=len(c.clauses))
    return c,z
