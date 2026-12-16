"""Audit held-out equalities against their transitive closure before scoring."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from paperclip_header_shift import run, ties, CORPUS

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    path=Path(__file__)
    results={}
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        for hold,pairs in e.items():
            names=[k for k in e if k!=hold]
            adj=defaultdict(set)
            for k in names:
                for a,b in e[k]:
                    adj[a].add(b);adj[b].add(a)
            independent=[]
            for a,b in pairs:
                todo=[a];seen={a}
                for v in todo:
                    for w in adj[v]-seen:todo.append(w);seen.add(w)
                if b not in seen:independent.append((a,b))
            log.write('\nTEST '+hold+'\n')
            w=run(data,e,'E2',22,1,names,log)
            known=len(pairs)-len(independent)
            entry=dict(model=w,already_implied=known,independent_pairs=independent)
            if 'hits' in w:entry['independent_hits']=w['hits'][hold]-known
            print(hold,len(independent),entry.get('independent_hits'),flush=True)
            results[hold]=entry
    files=[path,CORPUS,path.with_name('paperclip_header_shift.py'),path.with_name('paperclip_hidden_predecessor.py')]
    path.with_suffix('.json').write_text(json.dumps(dict(results=results,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))

if __name__=='__main__':main()
