from pathlib import Path
import sys,json,random
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def write(name,rows):
    (HERE/name).write_text('\n'.join(' '.join(map(str,r)) for r in rows))
def main():
    rows=[r[1:] for r in load_corpus().values()]
    write('eyes.in',[(len(r),*r) for r in rows])
    older=ROOT/'experiments/r3_schedule_grid'
    ids={(x['family'],x['stride'],x['width']) for p in older.glob('eyes*.json') if (x:=json.loads(p.read_text()))['status']!='unsat'}
    jobs=[tuple(map(int,l.split())) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:3])) in ids]
    assert len(jobs)==173
    write('eyes.jobs',jobs)
    records=[]
    for family in range(1,5):
        for trial in range(3):
            i,s,k,*G=next(j for j in jobs if j[0]==family and j[1]==37)
            rng=random.Random(106900+10*i+trial);key=rng.sample(range(83),83)
            words=[[rng.randrange(k) for _ in row] for row in rows]
            # Use exactly the requested shared flanks, with an independent extra head.
            words[8][32:65]=words[7][33:66]
            words[8][65:98]=words[7][67:100]
            words[6][68:101]=words[7][71:104]
            for p in (7,8):words[p][:20]=words[6][:20]
            ct=[]
            for w in words:
                deck=key[:];r=[]
                for h in w:
                    r.append(deck[h]);deck=[deck[v] for v in G] if h==0 else deck[s:]+deck[:s]
                ct.append(r)
            tag=f'plant{i}_{trial}'
            write(tag+'.in',[(len(r),*r) for r in ct]);write(tag+'.jobs',[(i,s,k,*G)])
            records.append(dict(tag=tag,key=key,heads=words))
    (HERE/'plants.json').write_text(json.dumps(records))
if __name__=='__main__':main()
