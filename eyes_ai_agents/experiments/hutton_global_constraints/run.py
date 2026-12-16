import hashlib,json,random,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALPHA='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'
SUPPORT=list(range(36))+[ALPHA.index('_')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def transform(row,key,decrypt=False):
    deck=list(range(83));out=[]
    for t,c in enumerate(row):
        i=deck.index(c);j=(i+(-1 if decrypt else 1)*(key[t%7]+deck[0]+1))%83
        out.append(deck[j]);deck[i],deck[j]=deck[j],deck[i]
    return out
def source_text():
    raw=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig')
    a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',raw,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',raw,re.M)
    norm=re.sub(' +',' ',''.join(c if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' else ' ' for c in raw[a.end():b.start()].upper())).strip().replace(' ','_')
    return norm[4*len(norm)//5:]
def plant(rows,h,index,source):
    rng=random.Random(333001+index);key=[rng.randrange(1,84) for _ in range(7)]
    prefixes={};cursor=9000+index*2000;plain={};raw={}
    for p,(name,row) in enumerate(rows.items()):
        inputs=[]
        for t in range(7):
            parent=tuple(row[h:h+t]);edge=(parent,row[h+t])
            if edge not in prefixes:
                siblings={v for (par,_),v in prefixes.items() if par==parent}
                while ALPHA.index(source[cursor%len(source)]) in siblings:cursor+=1
                prefixes[edge]=ALPHA.index(source[cursor%len(source)]);cursor+=1
            inputs.append(prefixes[edge])
        offset=9000+index*2000+200+p*140
        inputs += [ALPHA.index(c) for c in source[offset:offset+len(row)-h-7]]
        assert len(inputs)==len(row)-h
        plain[name]=inputs;raw[name]=([rng.randrange(83)] if h else [])+transform(inputs,key)
    return {'h':h,'key':key,'key_sha256':digest(key),'plaintext':plain,'raw':raw,'input_sha256':digest(raw),'plaintext_sha256':digest(plain)}
def job(raw,h,label):
    data={'n':83,'period':7,'support':SUPPORT,'prefixes':[r[h:2*len(r)//3] for r in raw.values()],'timeout_ms':120000}
    path=HERE/f'{label}.job.json';out=HERE/f'{label}.freeze.json';path.write_text(json.dumps(data,indent=2)+'\n')
    started=time.perf_counter()
    with (HERE/f'{label}.stdout').open('w') as stdout,(HERE/f'{label}.stderr').open('w') as stderr:
        proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(path),str(out)],stdout=stdout,stderr=stderr)
        timedout=False
        try:code=proc.wait(timeout=180)
        except subprocess.TimeoutExpired:
            proc.kill();code=proc.wait();timedout=True
    process={'exit_code':code,'watchdog':timedout,'seconds':time.perf_counter()-started,'reaped':True,'pid':proc.pid}
    (HERE/f'{label}.process.json').write_text(json.dumps(process,indent=2)+'\n')
    if timedout:return {'status':'UNKNOWN_WATCHDOG','key':None,'process':process}
    if code:return {'status':'WORKER_ERROR','key':None,'process':process}
    result=json.loads(out.read_text());result['process']=process
    # This replay follows the key-only freeze; no selection using these outputs.
    if result['key'] is not None:
        values={name:transform(r[h:],result['key'],True) for name,r in raw.items()}
        result['texts']={name:''.join(ALPHA[v] for v in vs) for name,vs in values.items()}
        result['prefix_supported']=all(v in SUPPORT for name,r in raw.items() for v in values[name][:2*len(r)//3-h])
        result['reserve_supported']=sum(v in SUPPORT for name,r in raw.items() for v in values[name][2*len(r)//3-h:])
    return result
def main():
    pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS' and pre['worker_sha256']==sha(HERE/'worker.py')
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    source=source_text()
    deps=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'ENCODING_REPAIR.md',HERE/'worker.lambda_initial.py',HERE/'worker.finite_initial.py',HERE/'fixed_initial_failure.json',HERE/'fixed_finite_failure.json',Path(__file__),HERE/'worker.py',HERE/'preflight.json',ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/omission_actual/inputs.json']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'source_sha256':digest(source),'plants':[],'actual':[],'control':[],'gate':False}
    for i,h in enumerate([1,0,1,0]):
        case=plant(rows,h,i,source);(HERE/f'plant{i}.truth.json').write_text(json.dumps(case,indent=2)+'\n')
        result=job(case['raw'],h,f'plant{i}');case['result']=result
        case['gate']=result['status']=='sat' and result['key']==case['key'] and result.get('prefix_supported') and all(result['texts'][name]==''.join(ALPHA[v] for v in vs) for name,vs in case['plaintext'].items())
        report['plants'].append(case);(HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')
        print('plant',i,'h',h,result['status'],'gate',case['gate'],'process secs',result['process']['seconds'],flush=True)
        if not case['gate']:break
    report['gate']=len(report['plants'])==4 and all(c['gate'] for c in report['plants'])
    if report['gate']:
        ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
        for label,raw in [('actual',rows),('control',control)]:
            for h in [0,1]:
                result=job(raw,h,f'{label}{h}');report[label].append({'h':h,'result':result})
                print(label,h,result['status'],result.get('texts'),flush=True)
                (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
