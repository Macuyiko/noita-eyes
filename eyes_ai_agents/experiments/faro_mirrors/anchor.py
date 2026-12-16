"""Six-step injectivity of binary perfect faros, applied to shared-reset forks."""
import hashlib
import json
from pathlib import Path
from random import Random
from one_break import BASE, CORPUS, HERE, deck, physical, tokens
from two_switch import faro


def main():
    inventory=[]
    for n in range(8):
        counts=[]
        for start in range(82):
            states=[start]
            for _ in range(n):
                states=[faro(s,b) for s in states for b in (0,1)]
            assert set(states)=={(2**n*start+r)%82 for r in range(2**n)}
            counts.append(len(set(states)))
        assert min(counts)==max(counts)==min(82,2**n)
        inventory.append(min(counts))
    data=json.loads(CORPUS.read_bytes())['full']
    records=[]
    for a,b,end in [('E1','W1',50),('E4','E5',43)]:
        by_top=[]
        for top in sorted(set(range(83))-{r[1] for r in data.values()}):
            order=[top]+[c for c in range(83) if c!=top]
            u,v=[tokens(data[n][1:end],order) for n in (a,b)]
            diff=[i+1 for i,(x,y) in enumerate(zip(u,v)) if x!=y]
            # From a common accumulated update, the first distinct token can
            # choose a different class. Probe the farthest eligible anchor
            # within six operations. The equal head there also chooses the
            # same class. Then identical tokens again force equal heads.
            anchors=[]
            choices=[]
            frontier=0
            while True:
                fork=next((i for i in diff if i>frontier),None)
                if fork is None:
                    frontier=end-1
                    break
                possible=[i for i in range(fork+1,min(fork+7,end)) if i not in diff]
                choices.append([fork,possible])
                if not possible:
                    frontier=fork-1
                    break
                frontier=max(possible)
                anchors.append(frontier)
            by_top.append(dict(diff=diff,anchors=anchors,choices=choices,frontier=frontier))
        assert all(r==by_top[0] for r in by_top)
        records.append(dict(left=a,right=b,end=end,**by_top[0]))
        print(a,b,by_top[0],flush=True)
    # Show that the two sets of premises are jointly attainable with both shuffles.
    initial=deck(BASE+179)
    raw=[data[n][1:] for n in data]
    q=[tokens(r,initial) for r in raw]
    rng=Random(1364002)
    cases=[(0,1,49),(6,8,42)]
    for trial in range(5000):
        rule={};ok=True
        for a,b,end in cases:
            perm=list(range(82))
            for i in range(end):
                x,y=perm[q[a][i]],perm[q[b][i]]
                bit=rule[x] if x in rule else rule[y] if y in rule else rng.randrange(2)
                if any(rule.setdefault(h,bit)!=bit for h in (x,y)):
                    ok=False
                    break
                perm=[faro(h,bit) for h in perm]
            if not ok:
                break
        if not ok:
            continue
        slots=sorted(set(range(82))-rule.keys())
        ones=41-sum(rule.values())
        if not 0<=ones<=len(slots):
            continue
        selected=set(rng.sample(slots,ones))
        rule=[rule.get(h,int(h in selected)) for h in range(82)]
        heads=physical(raw,initial,rule,False)
        assert physical(heads,initial,rule,True)==raw and sum(rule)==41
        for a,b,end in cases:
            assert all(rule[x]==rule[y] for x,y in zip(heads[a][:end],heads[b][:end]))
        assert heads[6][38]!=heads[8][38]
        witness=dict(trial=trial,deck=initial,rule=rule,e4_e5_raw39=[heads[6][38],heads[8][38]],
                     key_sha256=hashlib.sha256(bytes(initial+rule)).hexdigest())
        break
    else:
        raise RuntimeError('balanced witness search capped')
    print('balanced witness',trial,witness['e4_e5_raw39'])
    files=[CORPUS,Path(__file__),HERE/'two_switch.py',HERE/'one_break.py']
    (HERE/'anchor.json').write_text(json.dumps(dict(states=inventory,records=records,witness=witness,
        coordinates='zero-based raw, common reset before raw1, end exclusive',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=2)+'\n')


if __name__=='__main__':
    main()
