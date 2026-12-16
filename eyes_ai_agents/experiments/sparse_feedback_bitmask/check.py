import hashlib,itertools,json,random,re,string,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def canonical(q):
    n=len(q);scale=pow((q[1]-q[0])%n,-1,n);return [((v-q[0])*scale)%n for v in q]
def edges(raw):return sorted({(row[i-1],row[i]) for row in raw.values() for i in range(1,2*len(row)//3)})
def main():
    pre=json.loads((P/'preflight.json').read_text());assert pre['status']=='PASS' and pre['worker_sha256']==sha(P/'worker.py')
    for case in pre['cases']:
        j=case['job'];n=j['n'];expected=[]
        for tail in itertools.permutations(range(2,n)):
            q=[0,1]+list(tail);support={(q[b]-q[a])%n for a,b in j['edges']}
            if 0 not in support and len(support)<=j['cap']:expected.append(q)
        assert expected==case['keys']
    assert pre['selfloop']=={'n':5,'cap':4,'edges':[[0,0]],'timeout_ms':5000}
    f=pre['fixed83'];assert f['status']=='sat' and f['job']['cap']==82 and f['job']['timeout_ms']==5000
    q=f['job']['fixed_q'];assert q==canonical(q) and sorted(q)==list(range(83))
    assert f['job']['edges']==[[a,b] for a in range(83) for b in range(83) if a!=b]
    assert {(q[b]-q[a])%83 for a,b in f['job']['edges']}==set(range(1,83))
    # Exhaustively verify the unsigned8-bit implementation has no overflow/sign
    # mismatch for every possible pair of83coordinate values, including loops.
    for a in range(83):
        for b in range(83):
            temp=(b+83-a)&255;d=temp-83 if temp>=83 else temp
            assert d==(b-a)%83 and 0<=d<83
    r=json.loads((P/'result.json').read_text());assert r['terminal'] and r['character_fits']==0
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    truth=json.loads((P/'truth.json').read_text());assert r['truth_sha256']==sha(P/'truth.json')
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    source=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',source,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',source,re.M)
    alpha=string.ascii_lowercase+string.digits+' ';body=unicodedata.normalize('NFC',source[a.end():b.start()]).lower();body=re.sub(' +',' ',''.join(c if c in alpha[:-1] else ' ' for c in body)).strip();values=[alpha.index(c) for c in body];reserve=values[8*len(values)//10:];at=(len(reserve)-1027)//3;assert at==truth['source_offset'];plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1];at+=len(row)-1
    assert truth['plaintext']==plain;randomizer=random.Random(340001);q=randomizer.sample(range(83),83);incs=randomizer.sample(range(1,83),37)
    assert q==truth['q'] and incs==truth['increments'] and truth['key_sha256']==digest([q,incs])
    raw={}
    for name,text in plain.items():
        initial=randomizer.randrange(83);angle=q[initial];out=[initial]
        for ch in text:angle=(angle+incs[ch])%83;out.append(q.index(angle))
        raw[name]=out
    assert truth['raw']==raw
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    datasets={'plant':raw,'actual':rows,'control':control};assert [p['label'] for p in r['profiles']]==['plant','actual','control']
    witness_hashes={};summary=[]
    for profile in r['profiles']:
        label=profile['label'];data=datasets[label];jobpath=P/f'{label}.job.json';job=json.loads(jobpath.read_text());expected={'n':83,'cap':37,'edges':[list(e) for e in edges(data)],'timeout_ms':90000};assert job==expected
        assert profile['input_sha256']==digest(data) and sum(2*len(row)//3-1 for row in data.values())==679
        process=profile['process'];assert process['reaped'];native=profile['result']
        if process['exit_code']==0 and not process['watchdog']:
            assert native==json.loads((P/f'{label}.freeze.json').read_text()) and native['job_sha256']==sha(jobpath) and native['worker_sha256']==sha(P/'worker.py')
            formula=P/f'{label}.freeze.smt2';assert native['formula_sha256']==sha(formula) and native['formula_bytes']==formula.stat().st_size and native['version']=='4.15.3'
        if native['q'] is not None:
            key=native['q'];support=set(native['support']);assert native['status']=='sat' and key[:2]==[0,1] and sorted(key)==list(range(83)) and len(support)<=37 and 0 not in support
            actual={(key[b]-key[a])%83 for a,b in edges(data)};assert actual<=support and profile['actual_prefix_support']==sorted(actual)
            reserve_cells=[(name,i,(key[row[i]]-key[row[i-1]])%83) for name,row in data.items() for i in range(2*len(row)//3,len(row))]
            assert len(reserve_cells)==348 and profile['reserve_membership']==sum(d in support for name,i,d in reserve_cells)
            assert profile['first_reserve_unsupported']==next(([name,i,d] for name,i,d in reserve_cells if d not in support),None)
            if label=='plant':assert profile['canonical_q_matches']==sum(a==b for a,b in zip(canonical(q),key))
            witness_hashes[label]=digest([key,native['support']])
        else:assert native['support'] is None and native['status'] in ['unknown','unsat','WORKER_ERROR','UNKNOWN_WATCHDOG']
        summary.append({'profile':label,'status':native['status'],'reason':native.get('reason_unknown'),'solver_seconds':native.get('solver_seconds'),'process_seconds':process['seconds'],'q_matches':profile.get('canonical_q_matches')})
    actual_job=(P/'actual.job.json').read_bytes();control_job=(P/'control.job.json').read_bytes()
    assert actual_job==control_job and edges(rows)==edges(control)
    assert sha(P/'actual.freeze.smt2')==sha(P/'control.freeze.smt2')
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'source_key_sha256':truth['key_sha256'],'plaintext_sha256':digest(plain),'fitted_q_support_sha256':witness_hashes,
         'identical_actual_control_jobs':True,'prefix_source_label_coverage':len({c for row in raw.values() for c in row[:2*len(row)//3]}),'summary':summary,
         'scope':'Independent tiny all-q feasibility, all6889coordinate arithmetic, source/wheel/support/SAT witness/reserve/hash/process checks; control identical transition graph not negative null; native fullsize UNSAT/UNKNOWN branches not certified.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
