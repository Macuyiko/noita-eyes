"""Screen arbitrary affine read alphabets on the separation-two wheel."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random
from block_width import domain, match, observations, ROOT
from guarded_wheel import guarded
from block_tree import prefix_tree


def tester(rows,n,d):
    obs=observations(rows,n)
    order=sorted(range(n),key=lambda c:-sum(map(len,obs[c])))
    @lru_cache(None)
    def check(mask):
        domains=[(1<<n)-1]*n
        for c in order:
            for times in obs[c]:
                if times:
                    domains[c] &= domain(times,mask,d,n)
                if not domains[c]:
                    return 'empty'
        return 'survives' if match(domains,n) else 'matching'
    return check


def layouts(n,d):
    for stride in range(1,(n+1)//2):
        for start in range(n):
            order=[(start+i*stride)%n for i in range(n)]
            heads=set()
            for h in order:
                if not guarded(heads|{h},d,n):
                    break
                heads.add(h)
            yield stride,start,order,heads


def cut_failure(rows,n,d,mask):
    full=(1<<n)-1
    ends=1|(1<<d)
    for panel,row in enumerate(rows):
        cuts=[[] for _ in row]
        for c in range(n):
            forward=full
            before=[]
            for value in row:
                if value==c:
                    forward &= mask
                before.append(forward)
                if forward&ends:
                    forward |= ends
                forward=(forward>>1)|((forward&1)<<(n-1))
            back=full
            for t in reversed(range(len(row))):
                back=((back<<1)&full)|(back>>(n-1))
                if back&ends:
                    back |= ends
                if row[t]==c:
                    back &= mask
                cuts[t].append(back&before[t])
        for t,dom in enumerate(cuts):
            if not match(dom,n):
                labels=list(range(n))
                for c in range(n):
                    smaller=[v for v in labels if v!=c]
                    if smaller and not match([dom[v] for v in smaller],len(smaller)):
                        labels=smaller
                union=0
                for c in labels:
                    union |= dom[c]
                assert union.bit_count()<len(labels)
                return dict(panel=panel,elapsed=t,labels=labels,
                            slots=[x for x in range(n) if union>>x&1])
    return None


def tree_check(rows,n,d,mask):
    tree=prefix_tree(rows)
    full=(1<<n)-1
    ends=1|(1<<d)
    domains=[[full]*n for _ in tree]
    for v in reversed(range(len(tree))):
        for value,w in tree[v].items():
            for c,future in enumerate(domains[w]):
                past=((future<<1)&full)|(future>>(n-1))
                if past&ends:
                    past |= ends
                domains[v][c] &= past & (mask if value==c else full)
    for v,edges in enumerate(tree):
        if not match(domains[v],n):
            labels=list(range(n))
            for c in range(n):
                rest=[x for x in labels if x!=c]
                if rest and not match([domains[v][x] for x in rest],len(rest)):
                    labels=rest
            union=0
            for c in labels:
                union |= domains[v][c]
            assert union.bit_count()<len(labels)
            return dict(node=v,labels=labels,slots=[x for x in range(n) if union>>x&1])
        for value,w in edges.items():
            for c,past in enumerate(domains[v]):
                if c==value:
                    past &= mask
                if past&ends:
                    past |= ends
                domains[w][c] &= (past>>1)|((past&1)<<(n-1))
    return None


def plants():
    rng=random.Random(1387)
    for stride,start,order,heads in rng.sample(list(layouts(11,2)),20):
        def run(active,special):
            key=rng.sample(range(11),11)
            rows=[]
            for _ in range(4):
                state=key.copy()
                row=[]
                for _ in range(29):
                    h=rng.choice(sorted(active))
                    row.append(state[h])
                    if h in special:
                        state[0],state[2]=state[2],state[0]
                    state=state[1:]+state[:1]
                rows.append(row)
            mask=sum(1<<x for x in active)
            assert tester(rows,11,2)(mask)=='survives'
            assert cut_failure(rows,11,2,mask) is None
            assert tree_check(rows,11,2,mask) is None
            return rows
        special={h for h in heads if (h-1)%11 in heads}
        for row in run(heads,special):
            assert all(a!=b for a,b in zip(row,row[1:]))
        run(set(order[:5]),set(order[:2]))


if __name__=='__main__':
    plants()
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_text())['full']
    data={}
    for reset in (0,1):
        check=tester([r[reset:] for r in rows.values()],83,2)
        counts=Counter()
        successes={'guarded':[],'width37':[]}
        for stride,start,order,heads in layouts(83,2):
            for spec,layout in [('guarded',heads),('width37',order[:37])]:
                outcome=check(sum(1<<x for x in layout))
                counts[spec+' '+outcome]+=1
                if outcome=='survives':
                    successes[spec].append([stride,start,len(layout)])
        data[reset]=dict(counts=dict(counts),survivors=successes)
        data[reset]['cut_checks']=[]
        for stride,start,width in successes['width37']:
            mask=sum(1<<((start+i*stride)%83) for i in range(width))
            cert=cut_failure([r[reset:] for r in rows.values()],83,2,mask)
            data[reset]['cut_checks'].append(cert)
            node=tree_check([r[reset:] for r in rows.values()],83,2,mask)
            data[reset]['tree_failure']=node
            print('cut',cert,'tree',node,flush=True)
        print(reset,counts,flush=True)
    files=[corpus,Path(__file__),Path(__file__).with_name('block_width.py'),
           Path(__file__).with_name('guarded_wheel.py'),Path(__file__).with_name('block_tree.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=data,
        coordinates='raw header-inclusive zero-based; full panels shared initial deck at raw0 or raw1',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
