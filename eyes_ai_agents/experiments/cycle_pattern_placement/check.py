import collections,gzip,hashlib,itertools,json,math,random
from pathlib import Path
from audit_core import validate,masks
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def decode(row,u):
    # Independent fixed-slot deck simulation, not mutable owner dictionaries.
    deck=list(range(83));h=row[0];deck[u],deck[h]=deck[h],deck[u];out=[]
    for c in row[1:]:
        p=deck.index(c);assert p!=u;out.append(p);deck[u],deck[p]=deck[p],deck[u]
    return out

def replay(C,perm,h,selectors):
    pos=[C.index(c) for c in range(83)];hp=pos[h]
    pos=[hp if p==0 else 0 if p==hp else p for p in pos];out=[h]
    for s in selectors:
        p=s+1;out.append(pos.index(p));pos=[p if v==0 else 0 if v==p else v for v in pos]
        pos=[0 if v==0 else perm[v-1]+1 for v in pos]
    return out

def image_perm(lengths):
    out=[];start=0
    for size in lengths:out+=list(range(start+1,start+size))+[start];start+=size
    return out

def exhaustive(case):
    patterns=masks(case['times'],case['lengths']);m=len(patterns);count=0
    for q in itertools.permutations(range(m)):
        support=0
        for x,p in enumerate(q):support|=patterns[x][p]
        count+=support.bit_count()<=case['cap']
    return count

def main():
    inputs=json.loads((P/'inputs.json').read_bytes());corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes())
    assert inputs['corpus_sha256']==sha(corpuspath.read_bytes())
    assert inputs['shapes']==[len(corpus['full'][n]) for n in corpus['names']] and sum(inputs['shapes'])==1036
    for p,digest in inputs['code_hashes'].items():assert sha((P/p).read_bytes())==digest
    assert inputs['preflight_sha256']==sha((P/'preflight.json').read_bytes())
    pre=json.loads((P/'preflight.json').read_bytes());assert len(pre['tiny'])==48 and pre['damaged_rejections']==2
    tiny_positive=tiny_negative=0
    for item in pre['tiny']:
        case=item['case'];count=exhaustive(case);assert count==item['oracle_count']
        assert (item['result']['status']=='SAT')==bool(count)
        validate(item['result'],case['times'],case['lengths'],case['cap'],inputs['limits'])
        tiny_positive+=bool(count);tiny_negative+=not bool(count)
    for item in pre['budget']:validate(item['result'],[[0],[0]],[2],1,item['limits'])
    physical_cells=0
    for source in inputs['sources']:
        C=source['C'];perm=source['R'];S=source['S'];assert sorted(C)==list(range(83)) and sorted(perm)==list(range(82)) and len(S)==30
        assert source['key_sha256']==sha(canonical([C,perm,S])) and source['u']==C[0]
        todo=set(range(82));sizes=[]
        while todo:
            n=0;p=min(todo)
            while p in todo:todo.remove(p);n+=1;p=perm[p]
            sizes.append(n)
        assert sorted(sizes)==source['cycle_lengths']
        for shape,row,selectors in zip(inputs['shapes'],source['rows'],source['selectors']):
            assert len(row)==shape and set(selectors)<=set(S) and len(selectors)==shape-1
            assert row==replay(C,perm,row[0],selectors);physical_cells+=len(row)-1
        # Supplied truth is replayed only as a known-key mechanics diagnostic.
        labels=sorted(set(C)-{C[0]});q=source['true_q'];can=image_perm(source['cycle_lengths'])
        inv={p:x for x,p in zip(labels,q)}
        assert sorted(q)==list(range(82))
        for x,p in zip(labels,q):assert inv[can[p]]==C[perm[C.index(x)-1]+1]
        assert {inv[p] for p in source['true_mask']}=={C[s+1] for s in S}
    records=[];gate=True;closed_total=0
    assert [j['name'] for j in inputs['jobs']]==['source0','control0','source1','control1']
    for job in inputs['jobs']:
        name=job['name'];payload=job['payload'];source=inputs['sources'][job['pair']]
        rows=source['rows'] if job['kind']=='source' else job['rows'];labels=payload['labels'];u=payload['u']
        assert labels==sorted(set(range(83))-{u}) and u==source['u']
        assert payload['limits']==inputs['limits'] and payload['lengths']==source['cycle_lengths'] and payload['cap']==30
        codes=[decode(row,u) for row in rows];time_sets={x:set() for x in labels}
        for row,ss in zip(rows,codes):
            for t,x in enumerate(ss[:2*len(row)//3-1]):time_sets[x].add(t)
        assert payload['times']==[sorted(time_sets[x]) for x in labels]
        if job['kind']=='control':
            original=[decode(row,u) for row in source['rows']]
            for row,other,a,b in zip(rows,source['rows'],codes,original):
                split=2*len(row)//3-1;assert row[0]==other[0]
                assert collections.Counter(a[:split])==collections.Counter(b[:split]) and collections.Counter(a[split:])==collections.Counter(b[split:])
        jp=P/(name+'.job.json');assert json.loads(jp.read_bytes())==payload
        rp=P/(name+'.result.json.gz');result=json.loads(gzip.decompress(rp.read_bytes()))
        assert result['job_sha256']==sha(jp.read_bytes()) and result['worker_sha256']==sha((P/'worker.py').read_bytes()) and result['search_sha256']==sha((P/'search.py').read_bytes())
        validate(result,payload['times'],payload['lengths'],payload['cap'],payload['limits']);closed_total+=len(result['nodes'])
        record={k:result[k] for k in ('status','states','tests','seconds','hall_calls','hall_failures','memo_hits')}
        record.update(name=name,closed_nodes=len(result['nodes']),result_sha256=sha(rp.read_bytes()),job_sha256=sha(jp.read_bytes()))
        if 'limit' in result:record['limit']=result['limit']
        if result['status']=='SAT':
            frozen_path=P/(name+'.frozen.json');frozen=json.loads(frozen_path.read_bytes())
            assert sha(frozen_path.read_bytes())==result['frozen_sha256']
            assert frozen==dict(q=result['q'],support=result['support'],job_sha256=result['job_sha256'])
            q=frozen['q'];inverse={p:x for x,p in zip(labels,q)};perm=image_perm(payload['lengths']);chosen=set(frozen['support'])
            train_valid=suffix_valid=suffix_correct=0
            for panel,(row,ss) in enumerate(zip(rows,codes)):
                split=2*len(row)//3-1
                power=list(range(82))
                for t,x in enumerate(ss):
                    p=power[q[labels.index(x)]];valid=p in chosen
                    if t<split:train_valid+=valid
                    else:
                        suffix_valid+=valid
                        if job['kind']=='source':suffix_correct+=inverse[p]==source['C'][source['selectors'][panel][t]+1]
                    power=[perm[v] for v in power]
            assert train_valid==679
            record.update(frozen_sha256=result['frozen_sha256'],support_size=len(chosen),prefix_valid=train_valid,suffix_membership=suffix_valid)
            if job['kind']=='source':
                selectedG={x:inverse[perm[p]] for x,p in zip(labels,q)};trueG={x:source['C'][source['R'][source['C'].index(x)-1]+1] for x in labels}
                selectedA={inverse[p] for p in chosen};trueA={source['C'][s+1] for s in source['S']}
                record.update(suffix_selector_correct=suffix_correct,exact_reserve_action=selectedG==trueG,exact_support=selectedA==trueA,gate_passed=suffix_correct>=math.ceil(.9*348))
                gate=gate and record['gate_passed']
        elif job['kind']=='source':gate=False
        records.append(record);print(name,result['status'],'audited',len(result['nodes']),'closed nodes',flush=True)
    receipt=dict(status='PASS',source_recovery_gate=gate,actual_fits=0,records=records,tiny_positive=tiny_positive,tiny_negative=tiny_negative,physical_source_body_cells=physical_cells,independently_checked_closed_nodes=closed_total,inputs_sha256=sha((P/'inputs.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),audit_core_sha256=sha((P/'audit_core.py').read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
