import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
data=json.loads((ROOT/'experiments/saved_triple_physical/inputs.json').read_bytes())['actual']
failure=r['results']['actual']['contradictions'][0]
name,end=failure['panel'],failure['position'];row=data['full'][name];chart=data['chart']
loc=list(range(1,84));blank=0;tokens=[]
for c in row:
    target=loc[c];tokens.append(target);loc[c],blank=blank,target
BAD={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}

def summarize(begin):
    history=[0]*9
    for i in range(begin,end):
        for c in range(9):history[c]+=int(chart[tokens[i]]>>c&1)<<(i-begin)
    blocks=[[c for c in range(9) if history[c]==h] for h in sorted(set(history),reverse=True)]
    chosen={c for c in range(9) if chart[tokens[end]]>>c&1}
    possible=[()];offset=0
    for b in blocks:
        options=list(itertools.combinations(range(offset,offset+len(b)),len(set(b)&chosen)))
        possible=[x+y for x in possible for y in options];offset+=len(b)
    return blocks,possible

probes=[]
for start in range(failure['suffix_start'],end+1):
    blocks,possible=summarize(start)
    probes.append(dict(start=start,allowed=sum(p not in BAD for p in possible),possible=len(possible)))
start=max(p['start'] for p in probes if p['allowed']==0)
blocks,possible=summarize(start)
cells=[dict(position=i,ciphertext=row[i],token=tokens[i],mask=chart[tokens[i]],
    cards=[c for c in range(9) if chart[tokens[i]]>>c&1]) for i in range(start,end+1)]
out=dict(hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in
    ['result.json','CERTIFICATE_NOTE.md','certificate.py']},
    panel=name,known_suffix=[start,end],failed_position=end,cells=cells,
    chart_nogood=sorted(set((c['token'],c['mask']) for c in cells)),
    blocks=blocks,possible_positions=possible,shortening_probes=probes)
(HERE/'certificate.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
