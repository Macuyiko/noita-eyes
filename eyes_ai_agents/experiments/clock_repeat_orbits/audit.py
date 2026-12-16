from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations
import json

from lift import HERE, WINDOWS, encode
from omit import enumeration


def digest(data):
    return sha256(data).hexdigest()


def checked_json(name):
    b=(HERE/f'{name}.json').read_bytes()
    return json.loads(b),digest(b)


def placements(rows,edges):
    graph=[[] for _ in range(83)]
    for a,b,offset in edges:
        graph[a].append((b,offset))
        graph[b].append((a,-offset))
    times=[set() for _ in graph]
    for row in rows:
        for t,c in enumerate(row):
            times[c].add(t%83)
    order=set(range(83))
    groups=[]
    while order:
        a=min(order)
        coords={a:0}
        agenda=deque([a])
        while agenda:
            c=agenda.popleft()
            for nxt,shift in graph[c]:
                need=(coords[c]+shift)%83
                if nxt in coords:
                    assert coords[nxt]==need
                    continue
                coords[nxt]=need
                agenda.append(nxt)
        assert len(set(coords.values()))==len(coords)
        order.difference_update(coords)
        heads={(position-t)%83 for c,position in coords.items() for t in times[c]}
        options=[]
        for translate in range(83):
            positions=sum(1<<((q+translate)%83) for q in coords.values())
            codes=sum(1<<((h+translate)%83) for h in heads)
            options.append((positions,codes))
        groups.append((len(heads),len(coords),options))
    return [p for _,_,p in sorted(groups,key=lambda g:(-g[0],-g[1]))]


def independent_search(rows, edges, width):
    groups=placements(rows,edges)
    # Static ordering, with direct future-domain checks.
    def subtree(i,occupied,heads,maximum):
        nonlocal nodes
        nodes+=1
        if i==maximum:
            return True
        domain=[(p,h) for p,h in groups[i] if not p&occupied and (heads|h).bit_count()<=width]
        for p,h in domain:
            u,v=occupied|p,heads|h
            if all(any(not q&u and (v|k).bit_count()<=width for q,k in constraints)
                   for constraints in groups[i+1:maximum]):
                if subtree(i+1,u,v,maximum):
                    return True
        return False
    nodes=0
    occupied,heads=groups[0][0]
    for limit in (3,6,10,len(groups)):
        if len(groups)<limit:
            continue
        if not subtree(1,occupied,heads,limit):
            return dict(prefix_groups=limit,nodes=nodes)
    raise AssertionError('expected an independent exclusion')


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(blob)['full']
    assert sum(map(len,full.values()))==1036
    result,d0=checked_json('result')
    lift,d1=checked_json('lift')
    omit,d2=checked_json('omit')
    assert all(r['corpus_sha256']==digest(blob) for r in (result,lift,omit))
    assert (lift['prior_sha256'],omit['prior_sha256'])==(d0,d1)
    assert result['code_sha256']==digest((HERE/'probe.py').read_bytes())
    assert lift['driver_sha256']==digest((HERE/'lift.py').read_bytes())
    assert omit['driver_sha256']==digest((HERE/'omit.py').read_bytes())
    assert lift['source_sha256']==omit['source_sha256']==digest((HERE/'lift.cpp').read_bytes())
    for trial in result['trials']:
        length=WINDOWS[trial['window']][-1]
        assert [x['checked'] for x in trial['cases']]==[1,length,length*(length-1)//2]
    stats=[]
    checks=[]
    for frame,name in [(s,w) for s in (0,1) for w in ('H2','H3')]:
        selection=enumeration(full,name)
        rows=[r[frame:] for r in full.values()]
        a,i,b,j,length=WINDOWS[name]
        whole=[(x,y,j-i) for x,y in zip(full[a][i:i+length],full[b][j:j+length])]
        next_result,=[r for r in lift['trials'] if (r['offset'],r['window'])==(frame,name)]
        assert next_result['probes'][0]['status']=='NO' and next_result['lower']==65
        assert next_result['probes'][0]['input_sha256']==digest(encode([(rows,83,whole,64)]))
        checks.append(dict(frame=frame,window=name,variant='whole',**independent_search(rows,whole,64)))
        batches=[r for r in omit['batches'] if (r['offset'],r['name'])==(frame,name)]
        assert [r['part'] for r in batches]==list(range(6))
        outcomes=Counter()
        sizes=Counter()
        all_tested=[]
        for batch in batches:
            cases=selection[batch['part']::6]
            assert batch['input_sha256']==digest(encode([(rows,83,edges,64) for edges,_ in cases]))
            for r,(edges,omitted) in zip(batch['results'],cases,strict=True):
                assert r['omitted']==[list(x) for x in omitted]
                outcomes[r['status']]+=1
                for drop in omitted:
                    sizes[len(drop)]+=1
                all_tested.append((r['nodes'],edges,r['omitted']))
        assert outcomes=={'NO':len(selection)} and sizes=={1:length,2:length*(length-1)//2}
        _,edges,cuts=max(all_tested,key=lambda r:r[0])
        checks.append(dict(frame=frame,window=name,variant=cuts[0],**independent_search(rows,edges,64)))
        stats.append(dict(frame=frame,window=name,unique=outcomes['NO'],omissions=sizes))
    control=lift['control']
    assert lift['control']['recovery']['used']==37
    for i,row in enumerate(control['rows']):
        ranks=control['recovery']['ranks']
        assert sorted(ranks)==list(range(83))
        reconstructed=[ranks.index((h+t)%83) for t,h in enumerate(control['recovery']['heads'][i])]
        assert reconstructed==row
    final=dict(receipts=[d0,d1,d2],omissions=stats,independent_searches=checks)
    (HERE/'audit.json').write_text(json.dumps(final,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(final,indent=2))


if __name__=='__main__':
    main()
