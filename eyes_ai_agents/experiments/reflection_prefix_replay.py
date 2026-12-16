import hashlib,json,random
from pathlib import Path
from reflection_bounded_chart import test
from reflection_circle_chart import HERE,N

def main():
    source=HERE.parent/'data/corpus.json'
    layout=HERE/'reflection_fork_return.json'
    classes=json.loads(layout.read_bytes())['heads_by_class']
    heads={h:b for b,g in enumerate(classes) for h in g}
    rows=[r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    rng=random.Random(1868);deck=rng.sample(range(N),N);plants=[]
    for row in rows:
        d=deck[:];out=[]
        for _ in row:
            b=rng.randrange(2);h=rng.choice(classes[b]);out.append(d[h]);d=[d[(b-x)%N] for x in range(N)]
        plants.append(out)
    # Share one bijection across all panels in each 8-cell block. This retains
    # every aligned equality and all within-block repetition patterns.
    blocked=[[] for row in rows]
    for i in range(0,max(map(len,rows)),8):
        while True:
            permutation=rng.sample(range(N),N)
            if all(not i or i>=len(row) or blocked[j][-1]!=permutation[row[i]] for j,row in enumerate(rows)):break
        for j,row in enumerate(rows):
            blocked[j].extend(permutation[c] for c in row[i:i+8])
    results={}
    for name,data in [('target',rows),('plant',plants),('block',blocked),('reverse',[r[::-1] for r in rows])]:
        cases=[]
        for width in (8,12,16,24,32):
            fit=test([r[:width] for r in data],heads,(width+1)//2,40000)
            fit['width']=width
            if fit['status']:
                slots=fit['slot_chart']
                replay=[]
                for row in data:
                    d=[slots.index(p) for p in range(N)]
                    for i,c in enumerate(row):
                        h=d.index(c)
                        if h not in heads:break
                        d=[d[(heads[h]-p)%N] for p in range(N)]
                    else:i=len(row)
                    replay.append(i)
                assert min(replay)>=width
                fit['replay']=replay
            cases.append(fit)
        results[name]=cases
    return dict(results=results,budget=40000,control_seed=1868,frame='body prefixes at raw1; no reachable state excluded at these widths',
                plantkey=hashlib.sha256(bytes(deck)).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,layout,Path(__file__),HERE/'reflection_bounded_chart.py',HERE/'reflection_circle_chart.py')})

if __name__=='__main__':print(json.dumps(main()))

