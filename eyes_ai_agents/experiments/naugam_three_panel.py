"""Join local physical East blocks using a single extra West input."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
from overlap_naugam_forks import ROOT,components,decode,fill

def trace(deck,word,d,s):
    deck=deck.copy();out=[]
    for h in word:
        out.append(deck[h])
        v=(h+d)%83;deck[h],deck[v]=deck[v],deck[h]
        if s:deck=deck[-s:]+deck[:-s]
    return out,deck

def arrange(options):
    pool=IDPool();clauses=[];covers=defaultdict(set);by_label=defaultdict(set);by_slot=defaultdict(set)
    for b,opts in enumerate(options):
        select=[]
        for start,width,mapping in opts:
            var=pool.id(('start',b,start));select.append(var)
            for j in range(width):covers[(start+j)%83].add(var)
            for label,slot in mapping.items():
                token=pool.id(('west',label,slot))
                by_label[label].add(token);by_slot[slot].add(token)
                clauses.append([-var,token])
        clauses.append(select)
    for group in [*covers.values(),*by_label.values(),*by_slot.values()]:
        if len(group)>1:
            clauses+=CardEnc.atmost(sorted(group),1,vpool=pool,encoding=EncType.seqcounter).clauses
    with Solver(name='cadical195',bootstrap_with=clauses) as solver:
        if not solver.solve():return None
        model=set(solver.get_model())
        return [next(a for a,_,_ in group if pool.id(('start',b,a)) in model) for b,group in enumerate(options)]

def run(rows,local,k):
    a,b,w=rows
    pairs=list(zip(a,b,strict=True));old=local['decks']
    head=[decode(deck,text,0) for deck,text in zip(old,rows[:2])]
    entry=trace(old[1],head[1][:8],1,0)[1]
    gs=components(pairs)
    gs=[set.union(*(g for g in gs if len(g)>2))]+[g for g in gs if len(g)==2]
    blocks=[]
    assert w[8] in w[9:]
    insert_ref=b[8+w[9:].index(w[8])]
    for g in gs:
        ids=[i for i,(x,y) in enumerate(pairs) if (0,x) in g]
        width=local['block_width'] if len(g)>2 else len(ids)+1
        base=0 if len(g)>2 else head[0][ids[0]]
        reads={(i,row[i]-base) for row in head for i in ids}
        west=[(w[i if i<8 else i+1],entry.index(b[i])-base,i>=8) for i in ids]
        blocks.append((base,width,reads,west))
    assert (1,insert_ref) in gs[0]
    attempted=0
    for d in range(1,83):
        inv=pow(d,-1,83)
        for guard in range(k,84-k):
            s=(guard-d)%83;rate=s*inv%83
            choices=[]
            for _,width,reads,_ in blocks:
                starts=set(range(83))
                for i,h in reads:
                    starts&={((v-i*s)*inv-h)%83 for v in range(k)}
                    if not starts:break
                if not starts:break
                choices.append(sorted(starts))
            if len(choices)!=len(blocks):continue
            for fixed in choices[0]:
                z=(fixed+entry.index(insert_ref)-rate-1)%83
                ins=(z*d+8*s)%83
                if ins>=k:continue
                options=[]
                for n,((_,width,_,west),starts) in enumerate(zip(blocks,choices)):
                    opts=[]
                    for start in ([fixed] if n==0 else starts):
                        mapping={w[8]:z}
                        for c,h,post in west:
                            slot=(start+h-post*rate)%83
                            if post:
                                if slot==z:slot=(z+1)%83
                                elif slot==(z+1)%83:slot=z
                            if mapping.setdefault(c,slot)!=slot:break
                        else:
                            if len(set(mapping.values()))==len(mapping):
                                opts.append((start,width,mapping))
                    if not opts:break
                    options.append(opts)
                if len(options)!=len(blocks):continue
                attempted+=1
                starts=arrange(options)
                if starts is None:continue
                decks=[];words=[]
                for deck,text in zip(old,rows[:2]):
                    slots={c:(start+deck.index(c)-base)*d%83 for start,(base,width,_,_) in zip(starts,blocks)
                           for c in set(text) if base<=deck.index(c)<base+width}
                    initial=fill(slots);decks.append(initial)
                    state=initial.copy();word=[]
                    for c in text:
                        h=state.index(c);word.append(h)
                        state=trace(state,[h],d,s)[1]
                    words.append(word)
                inputs=words[1][:8]+[ins]+words[1][8:]
                origins,_=trace(list(range(83)),inputs,d,s)
                assert len(set(zip(w,origins)))==len(set(w))==len(set(origins))
                decks.append(fill(dict(zip(w,origins))));words.append(inputs)
                for deck,word,text in zip(decks,words,rows):
                    assert max(word)<k and trace(deck,word,d,s)[0]==text
                assert sum(x!=y for x,y in zip(words[0],words[1],strict=True))==2
                assert all((h+d+s)%83>=k for h in range(k))
                return dict(K=k,D=d,S=s,insert=ins,decks=decks,words=words),attempted
    return None,attempted

if __name__=='__main__':
    src=ROOT/'data/corpus.json';prev=Path(__file__).with_name('overlap_naugam_forks.json')
    data=json.loads(src.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    names=['E4','E5','W4'];starts=[57,58,59];ends=[98,99,101]
    rows=[data[p][i:j] for p,i,j in zip(names,starts,ends)]
    result,attempts=run(rows,json.loads(prev.read_bytes()),37)
    if result:
        result['next_heads']=[trace(deck,word,result['D'],result['S'])[1].index(data[p][end])
                              for deck,word,p,end in zip(result['decks'],result['words'],names,ends)]
        result['previous_heads']=[(deck.index(data[p][start-1])-result['D']-result['S'])%83
                                  for deck,p,start in zip(result['decks'],names,starts)]
        result['east_difference_positions']=[57+i for i,(x,y) in enumerate(zip(*result['words'][:2])) if x!=y]
        assert data['W4'][73]==data['W4'][101]==37 and data['E5'][71]!=data['E5'][99]
    out=dict(witness=result,attempts=attempts,names=names,starts=starts,ends=ends,
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prev,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(attempts,{k:v for k,v in (result or {}).items() if k not in ('decks','words')})
