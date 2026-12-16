import json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def read(p):return json.loads(p.read_bytes())
def main():
    corpus=ROOT/'data/corpus.json';ref=HERE.parent/'three_slot_chart_join/full_panel.json'
    rows=read(corpus)['full'];e2=read(ref);z=e2['recipe']
    parts=read(HERE/'partitions.json')['fits'];parts.update(read(HERE/'W3extended.json')['fits'])
    plant=parts.pop('plant');parts['E2']=e2
    assert set(parts)==set(rows) and sum(map(len,rows.values()))==1036
    data=dict(recipe=z,panels={})
    for name,r in list(parts.items())+[('plant',plant)]:
        ct=rows[name] if name in rows else read(HERE/'source.json')['ct']
        d=r['deck'][:];w=r['word'];assert sorted(d)==list(range(83)) and len(w)==len(ct)
        for c,u in zip(ct,w):
            h=d.index(c);assert h==2*u+1
            t=h+1;s=z[u];old=d.copy()
            d[h],d[t],d[s]=old[s],old[h],old[t]
        for c,u in zip(reversed(ct),reversed(w)):
            t=d.index(c);assert t==2*u+2
            h=t-1;s=z[u];old=d.copy()
            d[h],d[t],d[s]=old[t],old[s],old[h]
        assert d==r['deck']
        if name in rows:data['panels'][name]=dict(deck=d,word=w)
    for u in range(41):
        seen=set()
        while z[u]:
            assert u not in seen;seen.add(u);u=(z[u]-1)//2
    def ties(a,i,b,j,n):return sum(parts[a]['word'][i+t]==parts[b]['word'][j+t] for t in range(n))
    facts=dict(H1=ties('E2',41,'E2',76,30),H2=ties('E4',59,'E5',60,31),H3=ties('E4',70,'W4',73,32))
    assert facts['H1']==30
    (HERE/'all_panels.json').write_text(json.dumps(data,indent=2))
    paths=[corpus,ref]+[HERE/f for f in ['all_panels.json','run.py','pack.py','sets.cpp','partition.cpp','partition.py','audit.py','partitions.json','W3extended.json','source.json','packing4.json','packing5.json','packing6.json']]
    (HERE/'audit.json').write_text(json.dumps(dict(cells=1036,ties=facts,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
    print(facts)
if __name__=='__main__':main()
