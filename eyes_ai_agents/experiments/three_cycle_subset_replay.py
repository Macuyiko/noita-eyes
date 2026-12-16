import hashlib,json,random
from pathlib import Path
from three_cycle_fixed_classes import ROOT,trial,expand

def main():
    source=ROOT/'data/corpus.json'
    rows=list(json.loads(source.read_text())['full'].values())
    path=Path(__file__);previous=path.with_name('three_cycle_subset_layouts.json')
    cohorts=json.loads(previous.read_text())['survivors']
    answers=[];plants=[]
    for f in (0,1):
        output=[]
        for i,case in enumerate(cohorts[f]):
            p,q,w,M=case
            a,b=expand(p,q,w)
            verdicts={}
            for width in (48,64,96,137):
                v=trial([r[f:f+width] for r in rows],case,50000)
                verdicts[width]=v
                if v['status']=='False':break
            output.append(verdicts)
            rng=random.Random(192110+10*f+i)
            used=rng.sample([j for j in range(83) if M>>j&1],37)
            deck=rng.sample(range(83),83)
            # Fixed class permitted even on the larger representative.
            rules={h:rng.choice([m for m in (a,b) if not M>>m[h]&1]) for h in used}
            ct=[]
            for _ in rows:
                d=deck[:];r=[]
                for h in rng.choices(used,k=16):
                    r.append(d[h]);nxt=d[:]
                    for x,y in enumerate(rules[h]):nxt[y]=d[x]
                    d=nxt
                ct.append(r)
            check=trial(ct,case,50000)
            assert check['status']=='True'
            plants.append([hashlib.sha256(bytes(deck+used+[int(rules[h]==b) for h in used]+list(a)+list(b))).hexdigest(),check['key_hash']])
            print(f,i,M.bit_count(),[(k,v['status']) for k,v in verdicts.items()],flush=True)
        answers.append(output)
    path.with_suffix('.json').write_text(json.dumps(dict(tests=answers,plants=plants,frame='Same cohorts; nine raw[f:f+width) or all remaining cells; previously exposed.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,previous,path.with_name('three_cycle_fixed_classes.py'))})))
if __name__=='__main__':main()
