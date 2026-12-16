"""Propagate independent card trajectories through the observed common-prefix tree."""
import hashlib
import json
from pathlib import Path
from block_width import ROOT, match


def prefix_tree(rows):
    children=[{}]
    for row in rows:
        v=0
        for c in row:
            if c not in children[v]:
                children[v][c]=len(children)
                children.append({})
            v=children[v][c]
    return children


def screen(children,n,d,width,start):
    full=(1<<n)-1
    ends=1|(1<<d)
    head=sum(1<<((start+i)%n) for i in range(width))
    states=[[] for _ in children]
    for c in range(n):
        back=[full]*len(children)
        for v in reversed(range(len(children))):
            g=full
            for output,w in children[v].items():
                mask=back[w]
                mask=((mask<<1)&full)|(mask>>(n-1))
                if mask&ends:
                    mask|=ends
                g&=mask
                if output==c:
                    g&=head
            if not g:
                return False
            back[v]=g
        for v,edges in enumerate(children):
            states[v].append(back[v])
            for output,w in edges.items():
                g=back[v] & (head if output==c else full)
                if g&ends:
                    g|=ends
                back[w]&=(g>>1)|((g&1)<<(n-1))
                if not back[w]:
                    return False
    for dom in states:
        unused=full
        for g in sorted(dom,key=int.bit_count):
            options=g&unused
            if not options:
                if not match(dom,n):
                    return False
                break
            unused^=options&-options
    return True


if __name__=='__main__':
    import random
    rng=random.Random(1386)
    for k in range(8):
        n=11
        start=rng.randrange(n)
        width=5
        heads=[(start+i)%n for i in range(width)]
        deck=rng.sample(range(n),n)
        rows=[]
        prefix=rng.choices(heads,k=8)
        for _ in range(4):
            state=deck.copy()
            row=[]
            for h in prefix+rng.choices(heads,k=25):
                row.append(state[h])
                if h in heads[:2]:
                    state[0],state[2]=state[2],state[0]
                state=state[1:]+state[:1]
            rows.append(row)
        assert screen(prefix_tree(rows),n,2,width,start)
    file=ROOT/'data/corpus.json'
    rows=json.loads(file.read_text())['full']
    previous=Path(__file__).with_name('block_width.json')
    thresholds=json.loads(previous.read_text())['results']
    reports={}
    for reset in (0,1):
        tree=prefix_tree([r[reset:] for r in rows.values()])
        floor,origins=thresholds[str(reset)]
        for width in range(floor,84):
            passed=[s for s in (origins if width==floor else range(83)) if screen(tree,83,2,width,s)]
            if passed:
                reports[reset]=[width,passed]
                print(reset,width,passed,flush=True)
                break
    files=[file,previous,Path(__file__),Path(__file__).with_name('block_width.py'),
           Path(__file__).with_name('guarded_wheel.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=reports,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        coordinates='zero-based header-inclusive, full nine panels, shared root raw0 or raw1')))
