from hashlib import sha256
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_bytes())
def forward(chart,deck,ct):
    cards=deck.copy();word=[]
    for c in ct:
        p=cards.index(c)
        if not p%2:break
        u=(p-1)//2;t=p+1;z=chart[u]
        save=cards[:]
        cards[p],cards[t],cards[z]=save[z],save[p],save[t]
        word.append(u)
    return word,cards
def main():
    corpus=ROOT/'data/corpus.json';rows=load(corpus)['full']
    assert sum(map(len,rows.values()))==1036
    frozen=load(HERE/'full_panel.json');z,w,deck=(frozen[k] for k in ('recipe','word','deck'))
    assert len(z)==41 and len(w)==118 and sorted(deck)==list(range(83))
    for u in range(41):
        path=set()
        while True:
            assert u not in path and 0<=u<41
            path.add(u)
            if z[u]==0:break
            u=(z[u]-1)//2
    decoded,end=forward(z,deck,rows['E2'])
    assert decoded==w and w[41:71]==w[76:106]
    for u,c in zip(reversed(w),reversed(rows['E2']),strict=True):
        t=end.index(c);assert t==2*u+2
        h=t-1;s=z[u];old=end[:];end[h],end[t],end[s]=old[t],old[s],old[h]
    assert end==deck
    earlier=ROOT/'experiments/three_slot_incremental_assembly/rev_22.json'
    assert w[22:]==load(earlier)['word']
    others={name:len(forward(z,deck,row)[0]) for name,row in rows.items() if name!='E2'}
    # Independently count replaying projections in an existing forest enumerator.
    sys.path.insert(0,str(ROOT/'experiments/three_slot_local_words'))
    from run import charts
    checked={}
    for key,r in load(HERE/'projection.json').items():
        seq=r['word'];k=max(seq)+1;ct=[rows['E2'][i] for i in r['positions']]
        fit=total=0
        for chart in charts(k):
            total+=1;state=list(range(3*k));m={};inverse={}
            for c,u in zip(ct,seq):
                h=2*u;t=h+1;s=chart[u];v=state[h]
                if m.setdefault(v,c)!=c or inverse.setdefault(c,v)!=v:break
                state[h],state[t],state[s]=state[s],state[h],state[t]
            else:
                assert inverse[29]<2*k and inverse[29]%2==0
                fit+=1
        assert total==r['count'] and fit==r['fit']==1
        checked[key]=[total,fit]
    files=[HERE/n for n in ['full_panel.json','full_body.json','projection.json','join.cpp','joins.py','project.cpp','probe.py','rewire.cpp','rewire.py','diverse.cpp','beam.py','header.py','alternate.py','audit.py','cnf.py','solve.py','pattern.py','cnf_results.json','pattern_results.json']]+[corpus,earlier]
    result=dict(full_panel=True,period_distinct=len(set(w[41:76])),used_inputs=len(set(w)),parent_inputs=len({(s-1)//2 for s in z if s}),
                frozen_common_entry_prefixes=others,checked=checked,
                hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files})
    (HERE/'audit.json').write_text(json.dumps(result,indent=2))
    print({k:v for k,v in result.items() if k!='hashes'})
if __name__=='__main__':main()
