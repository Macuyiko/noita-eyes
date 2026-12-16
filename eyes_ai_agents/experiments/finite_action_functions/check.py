import hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def inverse(table):
    assert sorted(table)==list(range(len(table)))
    return [table.index(i) for i in range(len(table))]

def readout(text,initial,permutations):
    n=len(initial);positions=inverse(initial);inv={c:inverse(p) for c,p in permutations.items()};out=[]
    for c in text:positions=[inv[c][p] for p in positions];out.append(positions.index(0))
    return out

def sat(job,answer):
    n=job['degree'];perms=answer['permutations'];alphabet=set(''.join(job['plain'].values()));assert set(perms)==alphabet
    assert len({p[0] for p in perms.values()})==len(perms)
    for c,p in perms.items():assert inverse(p)==answer['inverses'][c]
    for name,text in job['plain'].items():
        Q=answer['frames'][name];assert inverse(Q)==answer['frame_inverses'][name]
        initial=answer['initials'][name];inverse(initial)
        assert initial==[Q[inverse(perms[text[0]])[i]] for i in range(n)]
        assert readout(text,initial,perms)==job['raw'][name]

def tiny_oracle(job):
    n=job['degree'];alphabet=sorted(set(''.join(job['plain'].values())));permutations=list(itertools.permutations(range(n)));name=next(iter(job['plain']))
    for candidates in itertools.product(permutations,repeat=len(alphabet)):
        if len({p[0] for p in candidates})<len(alphabet):continue
        lookup=dict(zip(alphabet,candidates))
        for initial in permutations:
            if readout(job['plain'][name],initial,lookup)==job['raw'][name]:return True
    return False

def main():
    inputs=json.loads((P/'inputs.json').read_bytes())
    for path,digest in inputs['hashes'].items():assert sha((R/path).read_bytes())==digest
    corpus=json.loads((R/'data/corpus.json').read_bytes());assert sum(map(len,corpus['full'].values()))==1036
    assert sha((P/'preflight.json').read_bytes())==inputs['preflight_sha256'];pre=json.loads((P/'preflight.json').read_bytes());assert len(pre['cases'])==26
    tiny_sat=tiny_unsat=0
    for item in pre['cases']:
        expected=tiny_oracle(item['job']);assert expected==item['expected'] and (item['result']['status']=='SAT')==expected
        if expected:sat(item['job'],item['result']);tiny_sat+=1
        else:assert item['result']['status']=='NATIVE_UNSAT_UNCERTIFIED';tiny_unsat+=1
    known_cells=0
    for index,source in enumerate(inputs['sources']):
        assert source['seed']==361001+index and source['key_sha256']==sha(canonical(source['key']))
        key=source['key'];perms=key['permutations'];assert len(perms)==9 and len({p[0] for p in perms.values()})==9 and all(p[0] for p in perms.values())
        for p in perms.values():inverse(p)
        for name,text in source['plain'].items():
            initial=key['initials'][name];expected=source['full'][name][1:];assert len(source['full'][name])==len(corpus['full'][name])
            assert readout(text,initial,perms)==expected;known_cells+=len(text)
            # Independent concrete evaluation of every source endpoint relation.
            Q=[initial[perms[text[0]][i]] for i in range(83)];inverse(Q)
            for t in range(len(text)):
                point=0
                for c in text[t:0:-1]:point=perms[c][point]
                assert Q[point]==expected[t]
    old=json.loads((R/'experiments/book_arbitrary_iv/result.json').read_bytes());returns=json.loads((R/'experiments/return_word_folding/result.json').read_bytes())
    selected={(c['name'],c['profile']) for c in returns['cases'] if c['result']['status']=='NO_FORCED_CONTRADICTION'};assert selected=={('actual','printable'),('control','letters')}
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_bytes());ctrl=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    probes=json.loads((P/'runtime_probes.json').read_bytes());assert [p['watchdog'] for p in probes]==['WALL_LIMIT','MEMORY_LIMIT'] and all(p['reaped'] for p in probes)
    processes=json.loads((P/'processes.json').read_bytes());assert len(processes)==len(inputs['jobs'])==4
    records=[]
    for job,process in zip(inputs['jobs'],processes):
        name=job['name'];payload=job['payload'];assert process['name']==name and process['reaped'] and process['parent_limit_seconds']==120 and process['parent_private_limit_bytes']==1536*1024**2
        assert process['launched_executable']!=process['requested_executable']
        if job['kind']=='fresh_known_answer':
            source=inputs['sources'][int(name[-1])];assert payload['plain']==source['plain'] and payload['raw']=={n:r[1:] for n,r in source['full'].items()}
        else:
            source=next(s for s in old['cases'] if (s['name'],s['profile'])==(job['old_name'],job['profile']));assert payload['plain']==source['result']['passages']
            raw=corpus['full'] if job['old_name']=='actual' else ctrl;assert payload['raw']=={n:r[1:] for n,r in raw.items()}
        assert payload['degree']==83 and payload['timeout_ms']==30000 and sum(map(len,payload['raw'].values()))==1027
        jp=P/(name+'.job.json');assert json.loads(jp.read_bytes())==payload
        if process['watchdog'] or process['exit_code']:
            assert process['status']=='UNKNOWN_PROCESS';records.append(dict(name=name,status='UNKNOWN_PROCESS',process=process));continue
        answer=json.loads((P/(name+'.result.json')).read_bytes());assert answer['status']==process['status'] and answer['job_sha256']==sha(jp.read_bytes()) and answer['z3_version']=='4.15.3'
        if 'formula_sha256' in answer:
            formula=(P/(name+'.smt2')).read_bytes();assert sha(formula)==answer['formula_sha256'] and len(formula)==answer['formula_bytes']<=64*1024**2
            alphabet=set(''.join(payload['plain'].values()));expected=4*83*(len(alphabet)+len(payload['plain']))+1+1027
            assert answer['assertions']==formula.count(b'(assert ')==expected
            substrings={text[a:b] for text in payload['plain'].values() for a in range(1,len(text)) for b in range(a+1,len(text)+1)}
            assert answer['trie_vertices']==len(substrings)+1 and answer['width']==7
        if answer['status']=='SAT':sat(payload,answer)
        else:assert answer['status'] in ('UNKNOWN','UNKNOWN_BUILD_LIMIT','UNKNOWN_Z3_EXCEPTION','NATIVE_UNSAT_UNCERTIFIED')
        record={k:v for k,v in answer.items() if k not in ('permutations','inverses','frames','frame_inverses','initials')};record.update(name=name,process=process);records.append(record)
    receipt=dict(status='PASS',tiny_cases=26,tiny_sat=tiny_sat,tiny_unsat=tiny_unsat,known_source_body_cells=known_cells,
      calibration_sat=sum(r['status']=='SAT' for r in records[:2]),frozen_source_sat=sum(r['status']=='SAT' for r in records[2:]),records=records,
      inputs_sha256=sha((P/'inputs.json').read_bytes()),processes_sha256=sha((P/'processes.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in receipt.items() if k!='records'},indent=2));print(json.dumps([dict(name=r['name'],status=r['status'],reason=r.get('reason'),vertices=r.get('trie_vertices'),assertions=r.get('assertions')) for r in records],indent=2))

if __name__=='__main__':main()
