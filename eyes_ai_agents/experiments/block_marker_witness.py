"""Construct an actual 83-head clock for a retained schedule if a capped search fits it."""
from hashlib import sha256
import json
from pathlib import Path
from block_marker_columns import main as column_data
from block_marker_orbit import possible

HERE=Path(__file__).resolve().parent


def physical(rows,m,offsets,L,J,cap=3000):
    offsets={int(p):set(pair) for p,pair in offsets.items()}
    templates=[]
    for p,row in enumerate(rows):
        e=0
        pos={}
        bans=set()
        for t,c in enumerate(row[1:]):
            if t%m in offsets[p]:
                assert pos.setdefault(c,e%L)==e%L
                e+=J
            else:
                bans.add((c,e%L))
                e+=1
        templates.append((pos,bans))
    opts=[]
    for p,(pos,bans) in enumerate(templates):
        opts.append([({c:(x+shift)%L for c,x in pos.items()},
                      {(c,(x+shift)%L) for c,x in bans},shift) for shift in range(L if p else 1)])
    nodes=0
    def dfs(left,positions,occupied,bans,phases):
        nonlocal nodes
        nodes+=1
        if nodes>cap:return
        if not left:
            owner={v:c for c,v in positions.items()}
            fixed=set(owner)
            def place(c,seen):
                for v in range(83):
                    if v in seen or v in fixed or (c,v) in bans:continue
                    seen.add(v)
                    if v not in owner or place(owner[v],seen):owner[v]=c;return True
                return False
            if all(place(c,set()) for c in range(83) if c not in positions):
                return [owner[i] for i in range(83)],phases
            return
        best=None
        for p in left:
            viable=[]
            for pos,bad,shift in opts[p]:
                if any((c,v) in bans or positions.get(c,v)!=v or occupied.get(v,c)!=c for c,v in pos.items()):continue
                if any((c,v) in bad for c,v in positions.items()):continue
                viable.append((pos,bad,shift))
            if not viable:return
            if best is None or len(viable)<len(best[1]):best=p,viable
        p,viable=best
        for pos,bad,shift in viable:
            sol=dfs(left-{p},positions|pos,occupied|{v:c for c,v in pos.items()},bans|bad,phases|{p:shift})
            if sol or nodes>cap:return sol
    found=dfs(set(range(len(rows))),{},{},set(),{})
    if found:
        deck,phases=found
        heads=set()
        for p,row in enumerate(rows):
            e=phases[p]
            for t,c in enumerate(row[1:]):
                slot=deck.index(c)
                h=(slot-e)%L if slot<L else slot
                assert (h==0)==(t%m in offsets[p])
                assert deck[(h+e)%L if h<L else h]==c
                heads.add(h)
                e+=J if h==0 else 1
        return dict(deck=deck,phase=phases,nodes=nodes,used_heads=len(heads),
                    key_sha256=sha256(bytes(deck)).hexdigest())


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'block_marker_orbit.json'
    candidates=json.loads(prev.read_bytes())['cases']
    target=list(json.loads(source.read_bytes())['full'].values())
    output={}
    for tag,rows in [('target',target),('control',column_data(True))]:
        tested=0
        for case in candidates[tag]:
            for item in case['passed']:
                if tested>=180:break
                tested+=1
                picks={int(p):pair for p,pair in item['offsets'].items()}
                L,J=possible(rows,case['period'],picks,wide=True)
                item=dict(offsets=picks,cycle_jump=[L,J])
                fit=physical(rows,case['period'],item['offsets'],L,J)
                if fit:
                    output[tag]=dict(period=case['period'],gap=case['gap'],options=item,
                                     tested=tested,**fit)
                    break
            if tag in output:break
            if tested>=180:break
        if tag not in output:output[tag]=dict(tested=tested,status='unresolved')
    double_step={}
    for tag,rows in [('target',target),('control',column_data(True))]:
        valid=[]
        witness=None
        tested=0
        for case in candidates[tag]:
            for item in case['passed']:
                picks={int(p):pair for p,pair in item['offsets'].items()}
                chart=possible(rows,case['period'],picks,wide=True,required_jump=2)
                if chart is None:continue
                L,J=chart
                valid.append(case['period'])
                if witness is None and tested<180:
                    tested+=1
                    fit=physical(rows,case['period'],picks,L,J)
                    if fit:witness=dict(period=case['period'],gap=case['gap'],options=dict(offsets=picks,cycle_jump=chart),**fit)
        double_step[tag]=dict(projected_by_period={m:valid.count(m) for m in set(valid)},
                              tried=tested,witness=witness)
    for tag,rows in [('target',target),('control',column_data(True))]:
        for w in [output[tag],double_step[tag]['witness']]:
            if not w or 'deck' not in w:continue
            L,J=w['options']['cycle_jump']
            word=[]
            for p,row in enumerate(rows):
                phase=w['phase'][p]%L
                deck=w['deck'][phase:L]+w['deck'][:phase]+w['deck'][L:]
                for t,c in enumerate(row[1:]):
                    h=deck.index(c)
                    assert (h==0)==(t%w['period'] in w['options']['offsets'][p])
                    word.append(h)
                    step=(J if h==0 else 1)%L
                    deck=deck[step:L]+deck[:step]+deck[L:]
            w['trigger_reads']=word.count(0)
            w['decoded_heads_sha256']=sha256(bytes(word)).hexdigest()
    return dict(results=output,double_step=double_step,coords='raw0, 1027 body reads',hashes={p.name:sha256(p.read_bytes()).hexdigest()
                for p in (source,prev,Path(__file__),HERE/'block_marker_columns.py',HERE/'block_marker_orbit.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
