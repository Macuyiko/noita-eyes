from hashlib import sha256
from itertools import product
import json

import numpy as np

from run import FROZEN,HERE,MARKERS,WIDTHS,bytes_for


def hash_(body):
    return sha256(body).hexdigest()


def read(name):
    body=(HERE/f'{name}.json').read_bytes()
    return json.loads(body),hash_(body)


def reconstruct(rows,markers,circular=False):
    labels=sorted(set(range(83))-set(markers))
    occ={c:set() for c in labels}
    starts=[]
    cuts=[]
    traces=[]
    n=len(labels)
    for i,row in enumerate(rows):
        boundaries=[t for t,label in enumerate(row) if label in markers]
        phase=[]
        for t,c in enumerate(row):
            earlier=[j for j in boundaries if j<t]
            if earlier:
                clock=t-max(earlier)-1
            elif circular and boundaries:
                clock=t+len(row)-boundaries[-1]-1
            else:
                clock=t
            if c in markers:
                cuts.append([i,t,c,clock])
                phase.append(None)
            else:
                occ[c].add(clock%n)
                phase.append(clock)
        starts.append(phase[0])
        traces.append(phase)
    return labels,[sorted(occ[c]) for c in labels],starts,cuts,traces


def vector_minimum(pool,selection):
    n=len(pool)
    a,b,c,d,e=[[sum(1<<((q-t)%n) for t in pool[label]) for q in range(n)]
               for label in selection]
    low=(1<<64)-1
    data=[d[i]|e[j] for i in range(n) for j in range(n)]
    left=np.array([x&low for x in data],dtype=np.uint64).reshape(n,n)
    right=np.array([x>>64 for x in data],dtype=np.uint64).reshape(n,n)
    i,j=np.ogrid[:n,:n]
    free=(i>0)&(j>0)&(i!=j)
    answer=n
    tally=0
    for x,y in product(range(1,n),repeat=2):
        if x==y:
            continue
        remain=free&(i!=x)&(i!=y)&(j!=x)&(j!=y)
        fix=a[0]|b[x]|c[y]
        size=np.bitwise_count(left|np.uint64(fix&low))+np.bitwise_count(right|np.uint64(fix>>64))
        answer=min(answer,int(size[remain].min()))
        tally+=int(remain.sum())
    return answer,tally


def replay(rowdata,markers,record,circular):
    labels,_pool,_starts,_cuts,clocks=reconstruct(rowdata,markers,circular)
    n=len(labels)
    ranks=record['ranks']
    deck=[labels[ranks.index(i)] for i in range(n)]
    assert sorted(deck)==labels
    pos={label:i for i,label in enumerate(deck)}
    used=set()
    for row,clock in zip(rowdata,clocks):
        predicted=[]
        for label,t in zip(row,clock):
            if t is None:
                predicted.append(label)
            else:
                h=(pos[label]-t)%n
                used.add(h)
                predicted.append(deck[(h+t)%n])
        assert predicted==row
    assert used==set(record['heads'])
    assert hash_(bytes(deck))==record['key_sha256']
    return len(used)+len(markers)


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    data=json.loads(blob)
    raw=[data['full'][name] for name in data['names']]
    assert len(raw)==9 and sum(map(len,raw))==1036
    base,b1=read('result')
    compare,b2=read('compare')
    circ,b3=read('circular')
    assert [compare['prior_sha256'],circ['prior_sha256']]==[b1,b2]
    assert all(v['corpus_sha256']==hash_(blob) for v in (base,compare,circ))
    assert base['cover_sha256']==circ['source_sha256']==hash_((FROZEN/'cover.cpp').read_bytes())
    assert base['witness_sha256']==hash_((FROZEN/'witness.cpp').read_bytes())
    for proof,field,driver in ((base,'code_sha256','run.py'),(compare,'driver_sha256','compare.py'),
                              (circ,'driver_sha256','circular.py')):
        assert proof[field]==hash_((HERE/driver).read_bytes())
    controls=[]
    for control in base['calibration']:
        rows,markers=control['rows'],control['markers']
        deck=control['deck']
        trace=control['trace']
        assert hash_(bytes(deck))==control['key_sha256']
        assert hash_(json.dumps(trace).encode())==control['trace_sha256']
        for actions,actual in zip(trace,rows):
            phase=0
            desired=[]
            for delimiter,k in actions:
                if delimiter:
                    desired.append(k)
                    phase=0
                else:
                    desired.append(deck[(k+phase)%len(deck)])
                    phase+=1
            assert desired==actual
        controls.append(replay(rows,markers,control['fit'],False))
    p=circ['control']
    _,_,_,_,phases=reconstruct(p['rows'],p['markers'],True)
    assert p['deck_sha256']==hash_(bytes(p['deck']))
    for row,phase,w in zip(p['rows'],phases,p['words']):
        assert [c if t is None else p['deck'][(k+t)%81] for c,k,t in zip(row,w,phase)]==row
    controls.append(replay(p['rows'],p['markers'],p['result'],True))
    checklist=[]
    for off,markers in product((0,1),sorted(MARKERS)):
        filtered=[row[off:] for row in raw]
        key=lambda r:r['offset']==off and tuple(r['markers'])==markers
        a,=[r for r in base['trials'] if key(r)]
        b,=[r for r in compare['trials'] if key(r)]
        c,=[r for r in circ['trials'] if key(r)]
        labels,pool,starts,cuts,_=reconstruct(filtered,markers)
        assert a['cuts']==cuts
        assert a['dense_input_sha256']==hash_(bytes_for([(pool,-1)]))
        dense=sorted(range(len(pool)),key=lambda c:(-len(pool[c]),c))[:5]
        assert dense==a['dense']['labels']
        width,tally=vector_minimum(pool,dense)
        assert [width,tally]==[a['dense']['minimum'],a['dense']['assignments']]
        assert [r['total_cap'] for r in a['trials']]==list(WIDTHS)
        for r in [*a['trials'],b]:
            assert r['cap']==r['total_cap']-len(markers) and r['status']=='NO'
            assert r['input_sha256']==hash_(bytes_for([(pool,r['cap'])]))
        _,cycle_pool,phases0,_,_=reconstruct(filtered,markers,True)
        assert phases0==c['initial_phase'] and c['status']=='NO' and c['total_cap']==52
        assert c['input_sha256']==hash_(bytes_for([(cycle_pool,c['cap'])]))
        fitted=replay(filtered,markers,a['witness'],False)
        assert fitted==a['witness']['total_codes']
        checklist.append(dict(offset=off,markers=markers,dense_minimum=width,
                              dense_assignments=tally,linear_upper=fitted,
                              linear_52=b['status'],circular_52=c['status'],
                              raw_cut_positions=[[data['names'][i],p+off,m] for i,p,m,_ in cuts]))
    result=dict(input_sha256=hash_(blob),receipts=[b1,b2,b3],cases=checklist,physical_controls=controls)
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print([(r['offset'],r['markers'],r['dense_minimum'],r['linear_52'],r['circular_52'],r['linear_upper'])
           for r in checklist],flush=True)


if __name__=='__main__':
    main()
