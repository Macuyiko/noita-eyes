import gzip
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
CORPUS=HERE.parents[1]/'data/corpus.json'
CAP=(29,29,7,7,7)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def literal_rows(control):
    owner={slot:p for p,pool in enumerate(control['linear_pools']) for slot in pool}
    result=[]
    for row in control['rows']:
        deck=control['root'].copy()
        prev=None
        phase=0
        ranks=[]
        for c in row:
            p=owner[deck.index(c)]
            pool=control['linear_pools'][p]
            choose=phase%len(pool)
            expected=deck[pool[choose]]
            if expected==prev:
                expected=deck[pool[(choose+1)%len(pool)]]
            assert c==expected
            ranks.append(p)
            prev=c
            if p==0:
                deck=[deck[i] for i in control['updates'][phase%2]]
                phase=0
            else:
                phase+=1
        result.append(ranks)
    return result


def independent(rows,allsets):
    sets=allsets.copy()
    assigned=np.full(sets.shape,-1,dtype=np.int8)
    inverse=np.full(sets.shape,-1,dtype=np.int8)
    endpoints=np.empty((len(sets),len(rows)),dtype=np.int16)
    for pos,row in enumerate(rows):
        first={c:t for t,c in reversed(list(enumerate(row)))}
        tab=np.array([first.get(c,len(row)) for c in range(83)],np.int16)
        choices=tab[sets]
        label=choices.argmin(axis=1)
        order=np.arange(len(sets))
        where=choices[order,label]
        phase=where%4
        has=where<len(row)
        old=assigned[order,label]
        also=inverse[order,phase]
        fine=~has|(((old<0)|(old==phase))&((also<0)|(also==label)))
        assigned[order[has],label[has]]=phase[has]
        inverse[order[has],phase[has]]=label[has]
        endpoints[:,pos]=where
        sets,assigned,inverse,endpoints=(table[fine] for table in (sets,assigned,inverse,endpoints))
    phase_count=len(sets)

    # Count residue conflicts independently, using bit populations and
    # batched per-label incidence instead of the producer's row traversal.
    occ=np.zeros((len(sets),83),np.uint8)
    for p,row in enumerate(rows):
        by_depth=np.zeros((len(row)+1,83),np.uint8)
        for t,c in enumerate(row):
            by_depth[t+1,c]=(1<<(t%2))|(1<<(2+t%3))
        by_depth=np.bitwise_or.accumulate(by_depth,axis=0)
        occ|=by_depth[endpoints[:,p],:]
    lut=[]
    for b in range(32):
        even={j for j in range(2) if b&(1<<j)}
        third={j for j in range(2,5) if b&(1<<j)}
        allowed=(even if len(even)==1 else set())|(third if len(third)==1 else set())
        lut.append(sum(1<<j for j in allowed))
    choices=np.array(lut,np.uint8)[occ]
    possible=np.all((choices!=0)|(occ==0),axis=1)
    pool_count=int(np.count_nonzero(possible))
    choices,sets,endpoints,assigned=(table[possible] for table in (choices,sets,endpoints,assigned))
    feasible=np.ones(len(choices),dtype=bool)
    for subset in range(1,32):
        capacity=sum(CAP[i] for i in range(5) if subset&(1<<i))
        in_subset=((choices&subset)==choices)&(choices!=0)
        feasible &= np.count_nonzero(in_subset,axis=1)<=capacity
    phase_ways=np.array([1,1,2,6,24])[np.count_nonzero(assigned[feasible]<0,axis=1)]
    return np.concatenate((sets[feasible],endpoints[feasible]),axis=1),phase_count,pool_count,int(phase_ways.sum())


def placements(rows,witness):
    labels=witness[:4]
    ends=witness[4:]
    pinned={}
    known={}
    for row,end in zip(rows,ends):
        assert all(c not in labels for c in row[:end])
        if end<len(row):
            c=row[end]
            assert c in labels
            assert pinned.setdefault(end%4,c)==c
        for t,c in enumerate(row[:end]):
            known.setdefault(c,[]).append(t)
    assert len(set(pinned.values()))==len(pinned)
    kind={}
    for c,positions in known.items():
        domains=[]
        for order,offset in ((2,0),(3,2)):
            residues={t%order for t in positions}
            if len(residues)==1:
                domains.append(offset+next(iter(residues)))
        kind[c]=domains
    seats=[i for i,count in enumerate(CAP) for _ in range(count)]
    match=[None]*len(seats)
    def place(c,visited):
        for j,b in enumerate(seats):
            if b not in kind[c] or j in visited:
                continue
            visited.add(j)
            if match[j] is None or place(match[j],visited):
                match[j]=c
                return True
        return False
    for c in kind:
        assert place(c,set())
    return len(kind)


def summary(table,rows,names,offset):
    out={}
    histories=set(map(tuple,table[:,4:].tolist()))
    greatest=max(map(min,histories))
    for n in (1,3,5,greatest):
        eligible=table[np.min(table[:,4:],axis=1)>=n]
        if not len(eligible):
            continue
        positions=[]
        for j,row in enumerate(rows):
            values=sorted(set(eligible[:,4+j].tolist()))
            allowed=[k+offset if k<len(row) else None for k in values]
            labels=sorted({row[k] for k in values if k<len(row)})
            positions.append(dict(panel=names[j],raw=allowed,labels=labels))
        out[n]=dict(sets=len(eligible),positions=positions)
    return dict(histories=len(histories),latest_earliest_body=greatest,conditioned=out)


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)
    names=full['names']
    target=[full['full'][n] for n in names]
    receipt=(HERE/'result.json').read_bytes()
    result=json.loads(receipt)
    assert sum(map(len,target))==1036 and sha(raw)==result['corpus_sha256']
    assert sha((HERE/'run.py').read_bytes())==result['source_sha256']
    assert sha((HERE.parent/'post_r3_screen'/'run.py').read_bytes())==result['prior_sha256']
    compact=np.array(list(itertools.combinations(range(83),4)),np.int16)
    controls=result['controls']
    for p in controls:
        assert sha(bytes(p['root']))==p['deck_sha256']
        assert literal_rows(p)==p['words']
        assert [next((i for i,c in enumerate(word) if c==0),len(word)) for word in p['words']]==p['first']
    assert controls[1]['first'][2]==len(controls[1]['rows'][2])
    rename=result['rename']
    all_rows=dict(plant_raw0=controls[0]['rows'],plant_raw1=controls[1]['rows'],
                  plant_raw1_relabel=[[rename[c] for c in row] for row in controls[1]['rows']],
                  eyes_raw0=target,eyes_raw1=[r[1:] for r in target])
    audited={}
    for tag,rows in all_rows.items():
        expected=result['cases'][tag]
        table=gzip.decompress((HERE/(tag+'.i16.gz')).read_bytes())
        assert sha(table)==expected['table_sha256']
        assert sha(json.dumps(rows).encode())==expected['data_sha256']
        frozen=np.frombuffer(table,dtype='<i2').reshape(-1,13)
        actual,phase,pools,orders=independent(rows,compact)
        assert np.array_equal(actual,frozen)
        assert (phase,pools,orders)==(expected['phase_compatible'],expected['local_pool_compatible'],expected['phase_orders'])
        if len(actual):
            picks={0,len(actual)-1,*np.linspace(0,len(actual)-1,min(100,len(actual)),dtype=int)}
            maximum=max(placements(rows,actual[i].tolist()) for i in picks)
        else:
            picks=set()
            maximum=0
        report=summary(actual,rows,names,expected['offset'])
        report.update(sets=len(actual),seat_match_samples=len(picks),max_sampled_observations=maximum)
        audited[tag]=report
    out=dict(corpus_sha256=sha(raw),result_sha256=sha(receipt),cards_by_phase=CAP,cases=audited)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print({k:(v['sets'],v['histories'],v['latest_earliest_body']) for k,v in audited.items()},flush=True)


if __name__=='__main__':
    main()
