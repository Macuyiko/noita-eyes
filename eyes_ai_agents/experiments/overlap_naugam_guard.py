"""Pack disjoint local witness blocks around an 83-cycle under a contiguous read window."""
import hashlib
import json
from pathlib import Path
from pysat.solvers import Solver
from overlap_naugam_forks import ROOT, components,decode,fill


def pack(blocks,choices):
    with Solver(name='cadical195') as solver:
        covers=[[] for _ in range(83)]
        opts=[]
        for (_,width,_),starts in zip(blocks,choices):
            group=[]
            for start in starts:
                v=len(opts)+1
                opts.append(start);group.append(v)
                for i in range(width): covers[(start+i)%83].append(v)
            solver.add_clause(group)
            for i,v in enumerate(group):
                for w in group[:i]:solver.add_clause([-v,-w])
        for cs in covers:
            for i,v in enumerate(cs):
                for w in cs[:i]:solver.add_clause([-v,-w])
        if not solver.solve():return None
        m=set(solver.get_model())
        return [s for i,s in enumerate(opts,1) if i in m]


def run():
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('overlap_naugam_forks.json')
    d=json.loads(source.read_bytes())['full'];assert sum(map(len,d.values()))==1036
    rows=[d['E4'][57:98],d['E5'][58:99]]
    pairs=list(zip(*rows))
    r=json.loads(prior.read_bytes());decks=r['decks']
    heads=[decode(deck,row,0) for deck,row in zip(decks,rows)]
    groups=components(pairs)
    groups=[set.union(*(g for g in groups if len(g)>2))]+[g for g in groups if len(g)==2]
    blocks=[]
    for g in groups:
        ids=[i for i,(x,y) in enumerate(pairs) if (0,x) in g]
        offset=0 if len(g)>2 else heads[0][ids[0]]
        width=r['block_width'] if len(g)>2 else 1+len(ids)
        reads={(i,head[i]-offset) for head in heads for i in ids}
        blocks.append((offset,width,sorted(reads)))
    blocks.sort(key=lambda b:-len(b[2]))
    attempts=0;witness=None
    for k in (37,41):
        for delta in range(1,83):
            inv=pow(delta,-1,83)
            for guard in range(k,84-k):
                step=(guard-delta)%83
                choices=[]
                for _,width,reads in blocks:
                    starts=None
                    for i,h in reads:
                        base=(delta*h+i*step)%83
                        allowed={((v-base)*inv)%83 for v in range(k)}
                        starts=allowed if starts is None else starts & allowed
                        if not starts:break
                    if not starts:break
                    choices.append(sorted(starts))
                if len(choices)!=len(blocks):continue
                attempts+=1
                starts=pack(blocks,choices)
                if starts is None:continue
                physical=[]
                for old,text in zip(decks,rows):
                    assigned={}
                    for (offset,width,_),start in zip(blocks,starts):
                        for j in range(width):
                            card=old[offset+j]
                            if card in text:
                                assigned[card]=((start+j)*delta)%83
                    physical.append(fill(assigned))
                words=[]
                for deck,text in zip(physical,rows):
                    current=deck.copy();word=[]
                    for c in text:
                        h=current.index(c); assert h<k
                        word.append(h);v=(h+delta)%83
                        current[h],current[v]=current[v],current[h]
                        current=current[-step:]+current[:-step] if step else current
                    words.append(word)
                edits=[i+57 for i,(x,y) in enumerate(zip(*words)) if x!=y]
                assert len(edits)==2 and all((i+delta+step)%83>=k for i in range(k))
                witness=dict(K=k,D=delta,S=step,decks=physical,words=words,edits=edits)
                break
            if witness:break
        if witness:break
    transfer=None
    if witness:
        k,delta,step=[witness[x] for x in ('K','D','S')]
        word=witness['words'][1]
        def trace(deck,inputs):
            deck=deck.copy();out=[]
            for h in inputs:
                out.append(deck[h])
                v=(h+delta)%83
                deck[h],deck[v]=deck[v],deck[h]
                if step:deck=deck[-step:]+deck[:-step]
            return out,deck
        next_heads=[]
        for j,(deck,inputs,text) in enumerate(zip(witness['decks'],witness['words'],rows)):
            actual,end=trace(deck,inputs)
            assert actual==text
            next_heads.append(end.index(d[['E4','E5'][j]][[98,99][j]]))
        fits=[]
        for insertion in range(k):
            origins,_=trace(list(range(83)),word[:8]+[insertion]+word[8:])
            target=d['W4'][59:101]
            count=0
            for i in range(1,len(target)+1):
                if len(set(zip(origins[:i],target[:i])))!=len(set(origins[:i])) or len(set(origins[:i]))!=len(set(target[:i])):
                    break
                count=i
            fits.append(count)
        transfer=dict(next_heads=next_heads,W4_raw59_to101_prefixes=fits)
    return dict(witness=witness,transfer=transfer,pack_attempts=attempts,coords='raw0 E4[57:98) E5[58:99); retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__))})


if __name__=='__main__':
    r=run()
    print(r['pack_attempts'],{k:v for k,v in (r['witness'] or {}).items() if k not in ('decks','words')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(r))
