"""Can a single additional pair command extend a frozen nine-cell witness?"""
import json
import hashlib
from itertools import permutations,product
from pivot_seven_openings import HERE,ROOT,START,action


def main():
    src=ROOT/'data/corpus.json'
    prior=HERE/'pivot_seven_boundary.json'
    rows=list(json.loads(src.read_bytes())['full'].values())
    roots=[r for r in json.loads(prior.read_bytes())['history'][-1]['cases'] if r['status']=='physical replay']
    hits=[]
    for wi,r in enumerate(roots):
        edges=list(map(tuple,r['edges']))
        bound={int(c):tuple(pair) for c,pair in r['chart'].items()}
        states=[]
        for row,h in zip(rows,r['header_edges']):
            st=START
            if h:
                code,st=action(st,h)
                bound[row[0]]=code
            for c in row[1:9]:st=dict(action(st,e) for e in edges)[bound[c]]
            states.append(st)
        for extra in permutations(range(1,13),2):
            if any(set(extra)==set(e) for e in edges):continue
            chart={}
            for row,st in zip(rows,states):
                c=row[9]
                menu=set(dict(action(st,e) for e in edges+[extra]))
                possible=menu&{bound[c]} if c in bound else menu-set(bound.values())
                chart[c]=chart.get(c,possible)&possible
            for values in product(*chart.values()):
                if len(set(values))==len(values):
                    hits.append(dict(root=wi,extra=extra,extension=dict(zip(chart,values))))
                    break
    print('fixed-chart one-edge extensions',len(hits))
    # Independently decode from card locations; then freeze the partial chart
    # and ask for simultaneous support at raw10, allowing unused pairs.
    predictions=[]
    for hit in hits:
        r=roots[hit['root']]
        edges=[tuple(e) for e in r['edges']]+[hit['extra']]
        chart={int(c):v for c,v in r['chart'].items()}
        chart.update(hit['extension'])
        for row,h in zip(rows,r['header_edges']):chart[row[0]]=tuple(sorted(h)) if h else None
        available={}
        words=[]
        for row in rows:
            deck=list(START)
            word=[]
            for c in row[:10]:
                pair=chart[c]
                if pair is None:
                    word.append(None)
                    continue
                u,v=(deck.index(card) for card in pair)
                h=next(i for i,e in enumerate(edges) if set(e)=={u,v})
                i,j=edges[h]
                deck[0],deck[i],deck[j]=deck[i],deck[j],deck[0]
                word.append(h)
            words.append(word)
            menu={tuple(sorted((deck[i],deck[j]))) for i,j in edges}
            c=row[10]
            ok=menu&{tuple(chart[c])} if c in chart and chart[c] is not None else menu-{tuple(v) for v in chart.values() if v is not None}
            assert c not in chart or chart[c] is not None
            available[c]=available.get(c,ok)&ok
        extends=any(len(set(combo))==len(combo) for combo in product(*available.values()))
        predictions.append(dict(extends=extends,domains={k:sorted(v) for k,v in available.items()},words=words))
    print('raw10 joint extensions',sum(r['extends'] for r in predictions))
    out=dict(next_cell=predictions,hits=hits,retrospective=True,coords='raw9 after raw0:9 fit, all nine',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,HERE/'pivot_seven_openings.py',HERE/'pivot_single_extra.py')})
    (HERE/'pivot_single_extra.json').write_text(json.dumps(out))
if __name__=='__main__':main()
