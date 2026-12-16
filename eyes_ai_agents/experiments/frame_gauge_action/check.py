import collections,hashlib,importlib.util,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
spec=importlib.util.spec_from_file_location('pinned_independent_replay',R/'experiments/finite_action_functions/check.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)

def change(plain,perms,initials,ref):
    n=len(initials[ref]);after=[initials[ref][perms[plain[ref][0]][x]] for x in range(n)];u=after[0]
    swap=list(range(n));swap[0],swap[u]=swap[u],swap[0]
    # Derive inverse coordinate map first, independently of producer h=S o Q.
    inverseQ=[after.index(i) for i in range(n)];back=[inverseQ[swap[x]] for x in range(n)];forward=[back.index(x) for x in range(n)]
    assert forward[0]==0
    np={};nd={}
    for c,perm in perms.items():
        row=[None]*n
        for x in range(n):row[forward[x]]=forward[perm[x]]
        np[c]=row
    for name,deck in initials.items():
        row=[None]*n
        for x in range(n):row[forward[x]]=deck[x]
        nd[name]=row
    assert [nd[ref][np[plain[ref][0]][x]] for x in range(n)]==swap
    return np,nd,forward

def exhaustive():
    records=[]
    for n in (2,3,4):
        tables=list(itertools.permutations(range(n)));multiplicity=collections.Counter();digest=hashlib.sha256();count=0;plain=dict(A='abba',B='baab')
        for a,b in itertools.product(tables,repeat=2):
            if a[0]==b[0]:continue
            perms=dict(a=list(a),b=list(b))
            for A,B in itertools.product(tables,repeat=2):
                initials=dict(A=list(A),B=list(B));np,nd,h=change(plain,perms,initials,'A')
                before=[old.readout(plain[name],initials[name],perms) for name in ('A','B')]
                after=[old.readout(plain[name],nd[name],np) for name in ('A','B')];assert before==after
                raw=tuple(a)+tuple(b)+tuple(A)+tuple(B);normalized=tuple(np['a']+np['b']+nd['A']+nd['B']);multiplicity[normalized]+=1;count+=1
                digest.update(bytes(raw+normalized+tuple(before[0]+before[1])))
        assert set(multiplicity.values())=={math.factorial(n-1)}
        records.append(dict(degree=n,physical_keys=count,normalized_keys=len(multiplicity),orbit_size=math.factorial(n-1),digest=digest.hexdigest()))
    return records

def reference(payload,names):return sorted(names,key=lambda name:(-len(set(payload['raw'][name])),names.index(name)))[0]

def main():
    inputs=json.loads((P/'inputs.json').read_bytes())
    for path,digest in inputs['hashes'].items():assert sha((R/path).read_bytes())==digest
    corpus=json.loads((R/'data/corpus.json').read_bytes());assert sum(map(len,corpus['full'].values()))==1036
    assert sha((P/'preflight.json').read_bytes())==inputs['preflight_sha256'];pre=json.loads((P/'preflight.json').read_bytes())
    gauge=exhaustive();assert gauge==pre['gauge'];assert sum(v['physical_keys'] for v in gauge)==249704
    assert len(pre['tiny'])==26
    for item in pre['tiny']:
        expected=old.tiny_oracle(item['job']);assert expected==item['expected'] and (item['result']['status']=='SAT')==expected
        if expected:
            old.sat(item['job'],item['result']);n=item['job']['degree'];u=item['job']['raw'][item['job']['reference_panel']][0];swap=list(range(n));swap[0],swap[u]=swap[u],swap[0]
            assert item['result']['frames'][item['job']['reference_panel']]==swap
    cells=0
    for index,source in enumerate(inputs['sources']):
        assert source['seed']==362001+index and source['key_sha256']==sha(canonical(source['key'])) and source['normalized_key_sha256']==sha(canonical(source['normalized']))
        raw={name:r[1:] for name,r in source['full'].items()};ref=reference(dict(raw=raw),corpus['names']);assert ref==source['reference_panel']
        np,nd,h=change(source['plain'],source['key']['permutations'],source['key']['initials'],ref)
        assert source['gauge']==h and source['normalized']==dict(permutations=np,initials=nd)
        for name,text in source['plain'].items():
            assert len(source['full'][name])==len(corpus['full'][name])
            assert old.readout(text,source['key']['initials'][name],source['key']['permutations'])==old.readout(text,nd[name],np)==raw[name];cells+=len(text)
    parent=json.loads((R/'experiments/finite_action_functions/inputs.json').read_bytes());probes=json.loads((P/'runtime_probes.json').read_bytes())
    assert [p['watchdog'] for p in probes]==['WALL_LIMIT','MEMORY_LIMIT'] and all(p['reaped'] for p in probes)
    processes=json.loads((P/'processes.json').read_bytes());assert len(processes)==len(inputs['jobs'])==4
    gate=True;records=[]
    for index,(job,process) in enumerate(zip(inputs['jobs'],processes)):
        name=job['name'];payload=job['payload'];assert process['name']==name
        assert payload['degree']==83 and payload['timeout_ms']==30000 and payload['reference_panel']==reference(payload,corpus['names'])
        assert sum(map(len,payload['raw'].values()))==1027
        if index<2:
            source=inputs['sources'][index];assert payload['plain']==source['plain'] and payload['raw']=={n:r[1:] for n,r in source['full'].items()}
        else:
            original=next(j for j in parent['jobs'] if j['name']==name);expected=json.loads(json.dumps(original));expected['payload']['reference_panel']=payload['reference_panel'];assert job==expected
        jp=P/(name+'.job.json');assert json.loads(jp.read_bytes())==payload
        if process['status']=='UNRUN_GATE':
            assert index>=2 and not gate and not (P/(name+'.result.json')).exists();records.append(dict(name=name,status='UNRUN_GATE'));continue
        assert process['reaped'] and process['parent_limit_seconds']==120 and process['parent_private_limit_bytes']==1536*1024**2 and process['launched_executable']!=process['requested_executable']
        if process['watchdog'] or process['exit_code']:
            assert process['status']=='UNKNOWN_PROCESS';answer=dict(status='UNKNOWN_PROCESS')
        else:
            answer=json.loads((P/(name+'.result.json')).read_bytes());assert answer['status']==process['status'] and answer['job_sha256']==sha(jp.read_bytes()) and answer['z3_version']=='4.15.3'
            if 'formula_sha256' in answer:
                formula=(P/(name+'.smt2')).read_bytes();assert len(formula)==answer['formula_bytes']<=64*1024**2 and sha(formula)==answer['formula_sha256']
                alphabet=set(''.join(payload['plain'].values()));assert formula.count(b'(assert ')==answer['assertions']==4*83*(len(alphabet)+9)+1+1027+83
                assert answer['trie_vertices']==1+len({text[a:b] for text in payload['plain'].values() for a in range(1,len(text)) for b in range(a+1,len(text)+1)})
                ref=payload['reference_panel'];u=payload['raw'][ref][0];swap=list(range(83));swap[0],swap[u]=swap[u],swap[0]
                assert answer['reference_panel']==ref and answer['fixed_frame']==swap
            if answer['status']=='SAT':old.sat(payload,answer);assert answer['frames'][payload['reference_panel']]==answer['fixed_frame']
        if index<2:gate=gate and answer['status']=='SAT'
        record={k:v for k,v in answer.items() if k not in ('permutations','inverses','frames','frame_inverses','initials')};record.update(name=name,process=process);records.append(record)
    receipt=dict(status='PASS',gauge_physical_keys=249704,gauge_checks=gauge,tiny_cases=26,known_source_body_cells=cells,calibration_gate=gate,actual_jobs_run=sum(r['status']!='UNRUN_GATE' for r in records[2:]),records=records,
      inputs_sha256=sha((P/'inputs.json').read_bytes()),processes_sha256=sha((P/'processes.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in receipt.items() if k not in ('records','gauge_checks')},indent=2));print(json.dumps([dict(name=r['name'],status=r['status'],reason=r.get('reason')) for r in records],indent=2))

if __name__=='__main__':main()
