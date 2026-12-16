"""Pairwise head-distance constraints from consecutive visits of a marked card."""
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
N = 83
ALL = (1 << N) - 1


def shift(mask, k):
    return ((mask << k) | (mask >> (N-k))) & ALL


def values(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def inverse(mask):
    return sum(1 << ((-i) % N) for i in values(mask))


def gaps(text, ct):
    last = {}
    for j, card in enumerate(ct):
        if card in last:
            yield text[last[card]:j+1]
        last[card] = j


def screen(text, ct, rate, inherited=None):
    intervals = [(w,False) for w in gaps(text,ct)]
    # Reading backwards reads head h+1+r after the forward update.
    # Reflect the reversed deck to restore D=1 and rate=r. All relative
    # head differences then have the opposite sign.
    intervals += [(w,True) for w in gaps(text[::-1],ct[::-1])]
    letters = sorted(set(text))
    domains = inherited.copy() if inherited is not None else {
        (a,b): (1 if a == b else ALL-1) for a in letters for b in letters}
    def narrow(a,b,mask):
        new = domains[a,b] & mask
        if not new:
            raise ValueError
        if new == domains[a,b]:
            return False
        domains[a,b] = new
        domains[b,a] = inverse(new)
        return True
    try:
        changed = True
        while changed:
            changed = False
            for word,rev in intervals:
                a = word[0]
                # The first read moves this card by 1+rate. Before the
                # next read it can only hold its relative lane or move back one.
                positions = 1 << ((1+rate) % N)
                for b in word[1:-1]:
                    heads = domains[b,a] if rev else domains[a,b]
                    # From lane p the read head may be p-1 (passive hit),
                    # or any allowed head except p-1 and p (ordinary travel).
                    passive = positions & shift(heads,1)
                    ordinary = positions
                    if heads.bit_count() <= 2:
                        for p in values(positions):
                            if not (heads & ~((1<<p) | (1<<((p-1)%N)))):
                                ordinary ^= 1<<p
                    positions = shift(ordinary,rate) | shift(passive,(rate-1)%N)
                if rev:
                    changed |= narrow(word[-1],a,positions)
                else:
                    changed |= narrow(a,word[-1],positions)
            for a in letters:
                for b in letters:
                    left = domains[a,b]
                    for c in letters:
                        right = domains[b,c]
                        if left.bit_count()+right.bit_count() > N:
                            continue
                        mask = 0
                        for pos in values(left):
                            mask |= shift(right,pos)
                        changed |= narrow(a,c,mask)
        return domains
    except ValueError:
        return False


def search(text,ct,rate,limit=500):
    nodes=0
    def visit(domains):
        nonlocal nodes
        if nodes>=limit:
            return 'capped'
        nodes+=1
        domains=screen(text,ct,rate,domains)
        if not domains:
            return 'excluded'
        choices=[(m.bit_count(),a,b,m) for (a,b),m in domains.items() if a<b and m.bit_count()>1]
        if not choices:
            ref=text[0]
            deck=list(range(N))
            output=[]
            for c in text:
                h=next(values(domains[ref,c]))
                output.append(deck[h])
                k=(h+1)%N
                deck[h],deck[k]=deck[k],deck[h]
                deck=deck[-rate:]+deck[:-rate] if rate else deck
            pairs=set(zip(ct,output))
            return 'fit' if len(pairs)==len(set(output))==len(set(ct)) else 'excluded'
        _,a,b,m=min(choices)
        for k in values(m):
            trial=domains.copy()
            trial[a,b]=1<<k
            trial[b,a]=1<<((-k)%N)
            result=visit(trial)
            if result!='excluded':
                return result
        return 'excluded'
    return dict(status=visit(None),nodes=nodes)


def pure(text,ct):
    # D=0. For a nonzero rotation use units of its step, so rate=1.
    for step in (0,1):
        edges = defaultdict(list)
        for i,(a,y) in enumerate(zip(text,ct,strict=True)):
            u,v = ('head',a),('card',y)
            edges[v].append((u,i*step)); edges[u].append((v,-i*step))
        seen = {}
        for root in edges:
            if root in seen:
                continue
            seen[root]=0
            stack=[root]
            used={root[0]:{0},'card' if root[0]=='head' else 'head':set()}
            while stack:
                u=stack.pop()
                for v,delta in edges[u]:
                    val=(seen[u]+delta)%N
                    if v in seen:
                        if seen[v]!=val:
                            break
                    elif val in used[v[0]]:
                        break
                    else:
                        seen[v]=val;used[v[0]].add(val);stack.append(v)
                else:
                    continue
                break
            else:
                continue
            break
        else:
            return True
    return False


def run():
    corpus=ROOT/'data/corpus.json'
    quotes=Path(__file__).with_name('waite_source_repeat.json')
    prior=Path(__file__).with_name('hermetic_charts.py')
    texts=json.loads(quotes.read_text(encoding='utf-8-sig'))['sources'][0]['hits']
    mead=next(n.value.value.replace(' ','') for n in ast.parse(prior.read_text()).body
              if isinstance(n,ast.Assign) and n.targets[0].id=='MEAD')
    data=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rng=random.Random(1414)
    for rate in range(83):
        deck=rng.sample(range(N),N)
        text=rng.choices(range(18),k=67)
        ct=[]
        for h in text:
            ct.append(deck[h])
            b=(h+1)%N
            deck[b],deck[h]=deck[h],deck[b]
            deck=deck[-rate:]+deck[:-rate] if rate else deck
        assert screen(text,ct,rate)
        fixed={(a,b):1<<((b-a)%N) for a in set(text) for b in set(text)}
        assert screen(text,ct,rate,fixed)==fixed
        assert pure(text,[(h-i*rate)%N for i,h in enumerate(text)])
    rows=[]
    for text in texts+[mead]:
        ct=data['E4'][1:] if text==mead else data['E1'][32:99]
        row={}
        for name,c in [('target',ct),('rotated',ct[1:]+ct[:1])]:
            rates=[r for r in range(N) if screen(text,c,r)]
            row[name]=dict(rates=rates,pure_screen=pure(text,c),
                           branches={r:search(text,c,r) for r in rates})
        rows.append(dict(text=text,**row))
    return dict(cases=rows,coords='E1 raw32:99 / E4 raw1:119; retrospective',plants=83,
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (corpus,quotes,prior,Path(__file__))})


if __name__=='__main__':
    report=run()
    print([(r['text'][:8],r['target']) for r in report['cases']])
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
