from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json

from disjoint import types_for
from run import HERE, literal_times, serialize


def digest(x):
    return sha256(x).hexdigest()


def read(name):
    blob=(HERE/f'{name}.json').read_bytes()
    return json.loads(blob),digest(blob)


def matching(slots,n):
    """Match every slot to a label or return a reachable Hall core."""
    owned=[-1]*n
    for initial in sorted(range(len(slots)),key=lambda x:slots[x].bit_count()):
        seen=0
        reached=[]

        def assign(rank):
            nonlocal seen
            reached.append(rank)
            options=slots[rank]&~seen
            while options:
                selected=options&-options
                options^=selected
                if seen&selected:
                    continue
                label=selected.bit_length()-1
                seen|=selected
                if owned[label]<0 or assign(owned[label]):
                    owned[label]=rank
                    return True
            return False

        if not assign(initial):
            union=0
            for r in reached:
                union|=slots[r]
            assert union.bit_count()<len(set(reached))
            return dict(slots=sorted(set(reached)),
                        labels=[c for c in range(n) if union&(1<<c)])
    return None


def feasible_inventories(types,n,limit):
    masks=[sum(1<<c for c in labels) for _,_,labels in types]

    @lru_cache(None)
    def suffix(i,remaining,cost):
        if remaining==0:
            return int(cost==0)
        if i==len(types) or cost<=0:
            return 0
        l,k,_=types[i]
        return sum(suffix(i+1,remaining-x*l,cost-x*k)
                   for x in range(min(remaining//l,cost//k)+1))

    stats=Counter()
    selected=[]
    outcomes=[]

    def follow(i,remaining,cost):
        if remaining==0:
            assert cost==0
            stats['len_cost_inventories']+=1
            domains=[]
            union=0
            for t,copies in selected:
                needed=types[t][0]*copies
                if masks[t].bit_count()<needed:
                    stats['single_type_conflict']+=1
                    return
                domains.append((masks[t],needed))
                union |= masks[t]
            if union.bit_count()!=n:
                stats['unavailable_label']+=1
                return
            slots=[mask for mask,num in domains for _ in range(num)]
            if matching(slots,n) is not None:
                stats['hall_conflict']+=1
                return
            stats['feasible']+=1
            outcomes.append([(types[t][0],types[t][1],count) for t,count in selected])
            return
        l,k,_=types[i]
        for x in range(min(remaining//l,cost//k)+1):
            d,h=remaining-l*x,cost-k*x
            if not suffix(i+1,d,h):
                continue
            if x:
                selected.append((i,x))
            follow(i+1,d,h)
            if x:
                selected.pop()

    for cost in range(limit+1):
        if suffix(0,n,cost):
            follow(0,n,cost)
    assert stats['len_cost_inventories']==sum(suffix(0,n,k) for k in range(limit+1))
    return stats,outcomes


def replay_control(control):
    for key,value in control['hashes'].items():
        assert digest(json.dumps(control[key]).encode())==value
    for row,word in zip(control['rows'],control['words']):
        assert [control['pools'][p]['deck'][(h+t)%len(control['pools'][p]['deck'])]
                for t,(p,h) in enumerate(word)]==row


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(blob)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    initial,a=read('result')
    allocation,b=read('disjoint')
    joins,c=read('join')
    assert all(r['corpus_sha256']==digest(blob) for r in (initial,allocation,joins))
    assert allocation['prior_sha256']==a and joins['prior_sha256']==b
    for result,field,file in ((initial,'code_sha256','run.py'),(allocation,'code_sha256','disjoint.py'),
                              (joins,'driver_sha256','join.py')):
        assert result[field]==digest((HERE/file).read_bytes())
    assert initial['source_sha256']==digest((HERE/'orbit.cpp').read_bytes())
    for r in [joins,allocation]:
        for name,key in r['source_sha256'].items():
            assert key==digest((HERE/name).read_bytes())
    assert len(allocation['batches'])==10
    all_census=[r for batch in allocation['batches'] for r in batch['rows']]
    assert len(all_census)==102 and all(r['complete'] for r in all_census)
    entries=[]
    local={0:literal_times(full.values(),83),1:literal_times([r[1:] for r in full.values()],83)}
    for frame in (0,1):
        r=[r for r in initial['trials'] if r['offset']==frame]
        assert [q['length'] for q in r]==list(range(1,23))
        previous={}
        for q in r:
            length=q['length']
            assert q['input_sha256']==digest(serialize([(local[frame],length)]))
            assert q['status']=='FIT' and q['lower']==len(q['heads'])
            assert all((i-t)%length in q['heads'] for i,c in enumerate(q['labels_by_rank'])
                       for t in local[frame][c])
            previous[length]=q['lower']
        optimal,=[q for q in allocation['outcomes'] if q['offset']==frame and q['max_length']==22]
        assert optimal['status']=='OPTIMAL'
        types=types_for([q for q in all_census if q['offset']==frame],previous,83,22)
        counts,witnesses=feasible_inventories(types,83,optimal['best_lower'])
        assert witnesses and all(sum(k*count for _,k,count in q)==optimal['best_lower'] for q in witnesses)
        got,=[r for r in joins['trials'] if r['label']==f'raw{frame}']
        fixed=sorted(tuple(r[:3]) for r in optimal['types_used'])
        assert fixed in map(sorted,witnesses)
        assert sorted((r['length'],r['cap'],r['copies']) for r in got['types'])==fixed
        entries.append(dict(offset=frame,checked=counts,lower=optimal['best_lower'],
                            inventories=witnesses,physical_probe=got['status']))
    q=[r for r in initial['trials'] if r['offset']==1 and r['length'] in (13,15)]
    slots=[]
    for r in q:
        length=r['length']
        permitted=set(r['heads'])
        for pos in range(length):
            slots.append(sum(1<<c for c,times in enumerate(local[1])
                             if {(pos-t)%length for t in times}<=permitted))
    hall=matching(slots,83)
    assert hall is not None
    for control in initial['controls']:
        replay_control(control)
    outcome=dict(receipts=[a,b,c],optimal_inventory_checks=entries,
                 raw1_length13_heads8_length15_heads9_hall=hall)
    blob=json.dumps(outcome,indent=2)+'\n'
    (HERE/'audit.json').write_text(blob,encoding='utf-8')
    for e in entries:
        print(e['offset'],e['lower'],e['checked'],flush=True)
    print('Hall core',hall,flush=True)


if __name__=='__main__':
    main()
