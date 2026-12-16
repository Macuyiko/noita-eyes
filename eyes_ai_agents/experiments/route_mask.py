"""Retrospective retrieval with actual coordinates erased globally and candidate offsets ignored."""
from pathlib import Path
import itertools,json,hashlib
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
def find(rows,donor,targets,width,gap,erase):
    a,b=donor
    ignore={gap[i] for i in erase}
    missing={(k,t+i) for k,t in targets for i in ignore}
    assert rows[a][b+gap[0]]==rows[a][b+gap[1]]
    def pattern(k,t):
        return [(i,j,rows[k][t+i]==rows[k][t+j]) for i,j in itertools.combinations(range(width),2)
                if i not in ignore and j not in ignore and (k,t+i) not in missing and (k,t+j) not in missing]
    rules={(i,j):eq for i,j,eq in pattern(a,b)}
    hits=[];calls=[]
    for k,r in rows.items():
        for t in range(len(r)-width+1):
            if all(rules[i,j]==eq for i,j,eq in pattern(k,t)):
                hits.append((k,t))
                if len(erase)==1 and (k,t+gap[1-erase[0]]) not in missing:
                    x=t+gap[erase[0]];y=t+gap[1-erase[0]]
                    calls.append([k,x,r[y],r[x]])
    assert set(targets)<=set(hits)
    return dict(donor=donor,targets=targets,width=width,gap=gap,erase=erase,hits=hits,calls=calls)
if __name__=='__main__':
    out=[]
    for config in [(('E2',37),[('W1',32),('W1',62)],25,[12,16]),(('W2',12),[('W3',17),('E3',18)],23,[9,11])]:
        for erase in [[0,1],[0],[1]]:
            res=find(D,*config,erase);print(res['hits'],res['calls']);out.append(res)
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [P,C]},coordinates='raw zero-based all nine all starts',results=out))+'\n')
