import hashlib,itertools,json,random,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALPHA='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'
SUPPORT=list(range(36))+[ALPHA.index('_')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def physical(row,key,n=83,decrypt=False):
    # Independently track card-to-position map, not producer's list of cards.
    positions={c:c for c in range(n)};out=[]
    for t,c in enumerate(row):
        front=next(c for c,p in positions.items() if p==0)
        i=positions[c];j=(i+(-1 if decrypt else 1)*(key[t%len(key)]+front+1))%n
        p=next(c for c,pos in positions.items() if pos==j)
        out.append(p);positions[c],positions[p]=j,i
    return out

def source():
    data=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig')
    a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',data,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',data,re.M)
    text=re.sub(' +',' ',''.join(c if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' else ' ' for c in data[a.end():b.start()].upper())).strip().replace(' ','_')
    return text[4*len(text)//5:]

def failed_gate(report):
    assert report['status']=='FAILED_RUNTIME_GATE'
    assert report['unknown_key_jobs']==report['actual_jobs']==report['control_jobs']==0
    for name,value in report['hashes'].items():assert sha(ROOT/name)==value
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    for tiny in report['tiny_oracles']:
        expected=[list(k) for k in itertools.product(range(1,6),repeat=2)
                  if all(all(v in tiny['support'] for v in physical(row,k,5,True)) for row in tiny['raw'])]
        assert expected==tiny['compatible_keys']
    for name in ['fixed_initial_failure.json','fixed_finite_failure.json']:
        item=json.loads((HERE/name).read_text());assert item['status']=='unknown' and item['reason']=='timeout'
        job=item['job'];assert job['timeout_ms']==5000
        assert [physical(row,job['fixed_key']) for row in report['fixed_plaintext']]==job['prefixes']
    jobpath=HERE/'fixed_dual.job.json';job=json.loads(jobpath.read_text());native=json.loads((HERE/'fixed_dual.freeze.json').read_text())
    assert job['timeout_ms']==5000 and job['fixed_key']==[83,1,41,7,66,33,2]
    assert [physical(row,job['fixed_key']) for row in report['fixed_plaintext']]==job['prefixes']
    assert [physical(row,job['fixed_key'],decrypt=True) for row in job['prefixes']]==report['fixed_plaintext']
    assert native['status']=='unknown' and native['reason_unknown']=='timeout' and native['key'] is None
    assert native['job_sha256']==sha(jobpath) and native['worker_sha256']==sha(HERE/'worker.py')
    assert native['formula_sha256']==sha(HERE/'fixed_dual.freeze.smt2') and native['nodes']==14
    smt=(HERE/'fixed_dual.freeze.smt2').read_text();assert '(lambda ' not in smt and '(forall ' not in smt
    assert not (HERE/'preflight.json').exists() and not list(HERE.glob('plant*.job.json'))
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
        'scope':'Failed runtime gate retained; independent physical tiny oracles/fixed83 truth replay, source/formula/hash/native-status audit. No unknown-key recovery, no target fits, no certification of native branches.'}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))

def main():
    if (HERE/'result.json').exists():
        r=json.loads((HERE/'result.json').read_text())
        if r.get('stage')=='mechanical_gate':failed_gate(r);return
    pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS'
    assert pre['worker_sha256']==sha(HERE/'worker.py') and pre['z3_version']=='4.15.3'
    for tiny in pre['tiny_cases']:
        job=tiny['job'];n=job['n'];period=job['period']
        expected=[list(k) for k in itertools.product(range(1,n+1),repeat=period)
                  if all(all(v in job['support'] for v in physical(row,k,n,True)) for row in job['prefixes'])]
        assert expected==tiny['keys']
        assert tiny['nodes']==len({tuple(row[:t+1]) for row in job['prefixes'] for t in range(len(row))})
    fixed=pre['fixed83'];job=fixed['job']
    assert [physical(p,job['fixed_key']) for p in fixed['plaintext']]==job['prefixes']
    assert [physical(r,job['fixed_key'],decrypt=True) for r in job['prefixes']]==fixed['plaintext']
    failure=json.loads((HERE/'fixed_initial_failure.json').read_text())
    assert failure['status']=='unknown' and failure['reason']=='timeout'
    r=json.loads((HERE/'result.json').read_text());rows=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values()))==1036
    for name,value in r['hashes'].items():assert sha(ROOT/name)==value
    text=source();assert digest(text)==r['source_sha256'];audited=[]
    for index,case in enumerate(r['plants']):
        h=[1,0,1,0][index];rng=random.Random(333001+index);key=[rng.randrange(1,84) for _ in range(7)]
        assert h==case['h'] and key==case['key'] and digest(key)==case['key_sha256']
        cursor=9000+index*2000;prefixes={};plaintext={};raw={}
        for p,(name,row) in enumerate(rows.items()):
            inputs=[]
            for t in range(7):
                parent=tuple(row[h:h+t]);edge=(parent,row[h+t])
                if edge not in prefixes:
                    siblings={v for (par,_),v in prefixes.items() if par==parent}
                    while ALPHA.index(text[cursor%len(text)]) in siblings:cursor+=1
                    prefixes[edge]=ALPHA.index(text[cursor%len(text)]);cursor+=1
                inputs.append(prefixes[edge])
            offset=9000+index*2000+200+p*140
            inputs += [ALPHA.index(c) for c in text[offset:offset+len(row)-h-7]]
            plaintext[name]=inputs;raw[name]=([rng.randrange(83)] if h else [])+physical(inputs,key)
            assert physical(raw[name][h:],key,decrypt=True)==inputs
        assert raw==case['raw'] and plaintext==case['plaintext']
        assert digest(raw)==case['input_sha256'] and digest(plaintext)==case['plaintext_sha256']
        for a in rows:
            for b in rows:
                for t in range(1,8):assert (rows[a][h:h+t]==rows[b][h:h+t])==(raw[a][h:h+t]==raw[b][h:h+t])
        result=case['result'];gate=result['status']=='sat' and result['key']==key and result.get('prefix_supported') and all(result['texts'][name]==''.join(ALPHA[v] for v in vs) for name,vs in plaintext.items())
        assert bool(gate)==case['gate'];audited.append((f'plant{index}',h,raw,result))
    gate=len(r['plants'])==4 and all(p['gate'] for p in r['plants']);assert r['gate']==gate
    if not gate:assert not r['actual'] and not r['control']
    else:
        ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
        for label,raw in [('actual',rows),('control',control)]:
            assert len(r[label])==2
            for entry in r[label]:audited.append((f"{label}{entry['h']}",entry['h'],raw,entry['result']))
    receipts=[]
    for label,h,raw,result in audited:
        jobpath=HERE/f'{label}.job.json';job=json.loads(jobpath.read_text())
        expected={'n':83,'period':7,'support':SUPPORT,'prefixes':[r[h:2*len(r)//3] for r in raw.values()],'timeout_ms':120000}
        assert job==expected and sum(map(len,job['prefixes']))==(679 if h else 688)
        assert set(job)=={'n','period','support','prefixes','timeout_ms'}
        process=json.loads((HERE/f'{label}.process.json').read_text());assert process==result['process'] and process['reaped']
        if not process['watchdog'] and process['exit_code']==0:
            freeze=json.loads((HERE/f'{label}.freeze.json').read_text())
            assert all(result[k]==v for k,v in freeze.items())
            assert freeze['job_sha256']==sha(jobpath) and freeze['worker_sha256']==sha(HERE/'worker.py')
            formula=HERE/f'{label}.freeze.smt2';assert freeze['formula_sha256']==sha(formula)
            smt=formula.read_text();assert '(lambda ' not in smt and '(forall ' not in smt
            assert freeze['formula_bytes']==formula.stat().st_size
            nodes=len({tuple(row[:t+1]) for row in job['prefixes'] for t in range(len(row))})
            assert freeze['nodes']==nodes
            assert freeze['status'] in ['sat','unsat','unknown']
            if freeze['status']=='unknown':assert freeze['key'] is None
            if freeze['status']=='sat':
                key=freeze['key'];values={name:physical(row[h:],key,decrypt=True) for name,row in raw.items()}
                assert result['prefix_supported']==all(v in SUPPORT for name,row in raw.items() for v in values[name][:2*len(row)//3-h])
                reserve=[v for name,row in raw.items() for v in values[name][2*len(row)//3-h:]]
                assert len(reserve)==348 and result['reserve_supported']==sum(v in SUPPORT for v in reserve)
                assert result['texts']=={name:''.join(ALPHA[v] for v in vs) for name,vs in values.items()}
        receipts.append({'profile':label,'status':result['status'],'input_sha256':digest(raw),'native_branch_certified':False})
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'scope':'Independent physical source/witness replay, tiny exhaustive oracle/finite-array representation/input-budget/hash audit; no certification of native full83 search or UNSAT.',
             'profiles':receipts}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
