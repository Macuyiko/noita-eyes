"""Complete only unobserved chart slots around the frozen four-copy replay."""
import hashlib
import json
from pathlib import Path
from four_copy_no_doubles import ROOT,PAIR,layout,N


def extension(row,cells,key,left,right,budget=100000):
    moves={int(h):v for h,v in key['moves'].items()}
    hs={int(h):v for h,v in key['heads'].items()}
    heads=sorted(set(hs.values()))
    assert all(h not in ab for h,ab in moves.items())
    lo=min(cells);hi=max(cells)+1
    def advance(deck,h):
        d=deck[:]
        if h in moves:
            a,b=moves[h];d[a],d[b]=d[b],d[a]
        return d[1:]+d[:1]
    def reverse(deck,h):
        d=deck[-1:]+deck[:-1]
        if h in moves:
            a,b=moves[h];d[a],d[b]=d[b],d[a]
        return d
    initial=list(range(N))
    chart={};used=set()
    forward=initial
    for t,h in cells.items():
        slot=forward[hs[h]]
        assert chart.setdefault(row[t],slot)==slot
        used.add(slot)
        forward=advance(forward,hs[h])
    assert len(used)==len(chart)
    nodes=0
    def rec(before,after,start,end,prefix,suffix):
        nonlocal nodes
        nodes+=1
        if nodes>budget:raise TimeoutError
        if start==lo-left and end==hi+right:
            slots={v:c for c,v in chart.items()}
            spare=iter(sorted(set(range(N))-set(slots.values())))
            deck=[slots[x] if x in slots else next(spare) for x in before]
            root=deck[:]
            word=prefix+[hs[h] for h in cells.values()]+suffix
            for t,h in enumerate(word,start):
                assert deck[h]==row[t]
                deck=advance(deck,h)
            return dict(start=start,root=root,heads=word)
        choices=[]
        for backwards in (True,False):
            if (start==lo-left if backwards else end==hi+right):continue
            c=row[start-1 if backwards else end]
            deck=before if backwards else after
            options=[]
            for h in heads:
                slot=deck[(h-1)%N if backwards else h]
                if (slot==chart[c] if c in chart else slot not in used):options.append((h,slot))
            choices.append((len(options),backwards,c,options))
        _,backwards,c,options=min(choices)
        fresh=c not in chart
        for h,slot in options:
            if fresh:chart[c]=slot;used.add(slot)
            if backwards:r=rec(reverse(before,h),after,start-1,end,[h]+prefix,suffix)
            else:r=rec(before,advance(after,h),start,end+1,prefix,suffix+[h])
            if r:return r
            if fresh:del chart[c];used.remove(slot)
    try:out=rec(initial,forward,lo,hi,[],[])
    except TimeoutError:return dict(status='cap',nodes=nodes)
    return dict(status='replayed' if out else 'excluded',witness=out,nodes=nodes)


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('four_copy_no_doubles.json')
    src=json.loads(prior.read_bytes())['results'][0]
    key=src['key']
    rows=json.loads(source.read_bytes())['full']
    result={}
    controls={}
    for n,cells in layout(PAIR).items():
        result[n]={}
        for direction,maxlen in [('left',min(cells)),('right',len(rows[n])-max(cells)-1)]:
            tests=[]
            for i in range(1,maxlen+1):
                r=extension(rows[n],cells,key,i if direction=='left' else 0,i if direction=='right' else 0)
                tests.append(r)
                if r['status']!='replayed':break
            result[n][direction]=tests
            print(n,direction,len(tests),tests[-1]['status'],tests[-1]['nodes'])
        # Plant known flanks on the true entry deck, on both sides simultaneously.
        import random
        rng=random.Random(37)
        hs={int(h):v for h,v in key['heads'].items()}
        moves={int(h):v for h,v in key['moves'].items()}
        deck=key['roots'][n].copy();r=rows[n][:]
        for t in range(min(cells)-1,min(cells)-9,-1):
            h=rng.choice(sorted(set(hs.values())))
            deck=deck[-1:]+deck[:-1]
            if h in moves:
                a,b=moves[h];deck[a],deck[b]=deck[b],deck[a]
            r[t]=deck[h]
        deck=key['roots'][n].copy()
        for t,h in cells.items():
            v=hs[h];assert deck[v]==r[t]
            if v in moves:
                a,b=moves[v];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        extra=min(8,len(r)-max(cells)-1)
        for t in range(max(cells)+1,max(cells)+1+extra):
            h=rng.choice(sorted(set(hs.values())));r[t]=deck[h]
            if h in moves:
                a,b=moves[h];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        controls[n]=extension(r,cells,key,8,extra)
        assert controls[n]['status']=='replayed'
    out=dict(result=result,controls=controls,key_sha256=src['key_sha256'],coordinates='raw0, W1[32,96), E2[37,106); pinned reads in middle',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
