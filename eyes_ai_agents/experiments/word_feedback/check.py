import collections,hashlib,itertools,json,random,re,string,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(name):return json.loads((P/name).read_text())
def decode(rows,q,inc,alphabet):
    inv={v:alphabet[i] for i,v in enumerate(inc)};return {name:[inv.get((q[b]-q[a])%len(q)) for a,b in zip(row,row[1:])] for name,row in rows.items()}
def source():
    path=ROOT/'experiments/homophonic_language/resources/en.txt';lines=path.read_text(encoding='utf-8-sig').splitlines();start=next(i for i,s in enumerate(lines) if s.startswith('*** START OF '));end=next(i for i,s in enumerate(lines) if s.startswith('*** END OF '));alphabet=string.ascii_lowercase+string.digits+' ';text=unicodedata.normalize('NFC','\n'.join(lines[start+1:end])).lower();return re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in text)).strip(),alphabet,path
def language(text,words):
    parts=text.split(' ');return all(v in words for v in parts[:-1]) and any(w.startswith(parts[-1]) for w in words)
def validate_witness(job,result,rows,alphabet):
    q=result['q'];inc=result['increments'];n=job['n'];assert sorted(q)==list(range(n)) and q[:2]==[0,1] and len(inc)==job['size'] and len(set(inc))==len(inc) and all(1<=v<n for v in inc)
    decoded=decode(rows,q,inc,alphabet);prefix=[]
    for name,row in rows.items():prefix.append([alphabet.index(c) for c in decoded[name][:2*len(row)//3-1]])
    assert prefix==result['train_plaintext'];return decoded
def main():
    resource=load('resource.json');body,alphabet,path=source();words=set(body.split());assert resource['words']==sorted(words) and resource['alphabet']==alphabet and resource['source_sha256']==sha(path) and resource['normalized_sha256']==hashlib.sha256(body.encode()).hexdigest();assert resource['word_sha256']==digest(sorted(words))
    auto=resource['automaton'];assert digest(auto)==resource['automaton_sha256'] and auto['final_states']==list(range(auto['states']));trans={};terminal=set()
    for a,c,b in auto['transitions']:
        assert (a,c) not in trans and 0<=a<auto['states'] and 0<=b<auto['states'] and 0<=c<37;trans[a,c]=b
        if c==36:assert b==auto['root'];terminal.add(a)
        else:assert b<a
    # Reconstruct each state's entire finite residual word language, independently
    # of the producer's trie/minimization, before adding its space-reset edges.
    residual=[]
    for state in range(auto['states']):
        suffix={''} if state in terminal else set()
        for c in range(36):
            if (state,c) in trans:suffix.update(alphabet[c]+s for s in residual[trans[state,c]])
        assert suffix;residual.append(suffix)
    assert residual[auto['root']]==words
    def accepted(text):
        state=auto['root']
        for c in text:
            state=trans.get((state,alphabet.index(c)))
            if state is None:return False
        return True
    pre=load('preflight.json');assert pre['status']=='PASS' and pre['worker_sha256']==sha(P/'worker.py') and pre['runtime_sha256']==sha(P/'runtime.py') and pre['resource_sha256']==sha(P/'resource.json') and pre['preflight_sha256']==sha(P/'preflight.py')
    samples={w[:i] for w in words for i in range(1,len(w)+1)};assert len(samples)==pre['word_prefix_checks'] and all(accepted(s) for s in samples)
    rng=random.Random(343000)
    for _ in range(128):
        s=' '.join(rng.choice(resource['words']) for _ in range(4));s=s[:rng.randrange(1,len(s)+1)];assert accepted(s)==language(s,words);s=''.join(rng.choice(alphabet) for _ in range(15));assert accepted(s)==language(s,words)
    expected=[]
    for n in [5,7]:
        for length in range(1,5):
            for chars in itertools.product('ab ',repeat=length):
                text=''.join(chars);truth=language(text,{'a','ab','bba'});expected.append([n,text,truth]);current=0;row=[0]
                for c in text:current=(current+{'a':1,'b':2,' ':3}[c])%n;row.append(current)
                assert ''.join({1:'a',2:'b',3:' '}[(b-a)%n] for a,b in zip(row,row[1:]))==text
    assert expected==pre['tiny']
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036;truth=load('truth.json');assert sha(P/'truth.json')==pre['truth_sha256'];rng=random.Random(343001);q=rng.sample(range(83),83);inc=rng.sample(range(1,83),37);assert q==truth['q'] and inc==truth['increments'];reserve=body[8*len(body)//10:];iv=[]
    for i,(name,row) in enumerate(shape.items()):
        at=(i+1)*len(reserve)//11;at=reserve.index(' ',at)+1;assert at==truth['offsets_in_last20pct'][name] and truth['plaintext'][name]==reserve[at:at+len(row)-1];iv.append(rng.randrange(83));assert iv[-1]==truth['raw'][name][0]
    decoded=decode(truth['raw'],q,inc,alphabet);assert all(''.join(decoded[k])==v for k,v in truth['plaintext'].items());assert all(accepted(v) for v in truth['plaintext'].values());assert digest([q,inc])==truth['key_sha256'] and digest(truth['raw'])==truth['input_sha256'] and digest(truth['plaintext'])==truth['plaintext_sha256']
    probes=load('runtime_probes.json');assert probes==pre['runtime_probes'] and [p['watchdog'] for p in probes]==['WALL_LIMIT','MEMORY_LIMIT'];assert probes[1]['sampled_private_peak']>probes[1]['parent_private_limit_bytes'];assert all(p['reaped'] and p['exit_code']!=0 and p['requested_executable']!=p['launched_executable'] for p in probes)
    # Preserve rather than reinterpret the failed launcher and export gates.
    failed=load('runtime_probes.launcher_failure.json');assert failed[1]['watchdog']=='WALL_LIMIT' and failed[1]['sampled_private_peak']<32*1024**2;exportfail=load('preflight.failed_serialization.json');assert exportfail['status']=='FAILED_FIXED_KEY_GATE' and 'SerializeToString' in (P/'fixed.failed_serialization.stderr').read_text()
    fixed=load('fixed.freeze.json');job=load('fixed.job.json');assert fixed==pre['fixed_result'] and fixed['worker_pid']==pre['fixed_process']['pid'] and fixed['worker_executable']==pre['fixed_process']['launched_executable'] and fixed['status']=='OPTIMAL' and pre['fixed_process']['exit_code']==0
    assert fixed['formula_sha256']==sha(P/'fixed.freeze.model.pb') and fixed['job_sha256']==sha(P/'fixed.job.json') and fixed['worker_sha256']==sha(P/'worker.py')
    scale=pow((q[1]-q[0])%83,-1,83);assert fixed['q']==[((v-q[0])*scale)%83 for v in q] and fixed['increments']==[v*scale%83 for v in inc];assert job['prefixes']==[r[:2*len(r)//3] for r in truth['raw'].values()];validate_witness(job,fixed,truth['raw'],alphabet)
    r=load('result.json');assert r['terminal'] and [e['label'] for e in r['profiles']]==['plant','actual','control']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(shape,next(c['full'] for c in ci['cases'] if c['name']=='control')));data={'plant':truth['raw'],'actual':shape,'control':control};formulas={};witnesses=0
    for e in r['profiles']:
        label=e['label'];rows=data[label];job=load(label+'.job.json');native=e['result'];process=e['process'];assert e['input_sha256']==digest(rows) and e['job_sha256']==sha(P/(label+'.job.json')) and e['ordered_prefix_sha256']==digest(job['prefixes']) and job=={'n':83,'size':37,'prefixes':[row[:2*len(row)//3] for row in rows.values()],'automaton':auto,'seconds':90}
        assert sum(len(row)-1 for row in job['prefixes'])==679 and sum(len(row)-len(prefix) for row,prefix in zip(rows.values(),job['prefixes']))==348;assert process['reaped'] and process['samples']>0 and process['parent_limit_seconds']==150 and process['parent_private_limit_bytes']==2048*1024**2
        stdout=(P/(label+'.stdout')).read_text();assert e['stdout_sha256']==sha(P/(label+'.stdout')) and e['stderr_sha256']==sha(P/(label+'.stderr'));assert stdout.splitlines()[0].split()[0:2]==['BUILT',str(process['pid'])]
        formula=P/(label+'.freeze.model.pb');formulas[label]=sha(formula)
        if process['watchdog']:
            assert process['exit_code']!=0 and native['q'] is None and native['status']=='UNKNOWN_'+process['watchdog'];assert process['sampled_private_peak']>process['parent_private_limit_bytes'] if process['watchdog']=='MEMORY_LIMIT' else process['seconds']>=150
        else:
            assert process['exit_code']==0 and native==load(label+'.freeze.json') and native['worker_pid']==process['pid'] and native['worker_executable']==process['launched_executable'] and native['worker_sha256']==sha(P/'worker.py') and native['job_sha256']==e['job_sha256'] and native['formula_sha256']==formulas[label] and native['version']=='9.15.6755'
        if native['q'] is not None:
            witnesses+=1;out=validate_witness(job,native,rows,alphabet);assert all(language(''.join(out[name][:2*len(row)//3-1]),words) for name,row in rows.items());values={name:[None if c is None else alphabet.index(c) for c in text] for name,text in out.items()};assert e['decoded']==values and e['texts']=={name:''.join('?' if c is None else c for c in vals) for name,vals in out.items()};assert e['reserve_unknown']==sum(v is None for name,row in rows.items() for v in out[name][2*len(row)//3-1:])
    actual=next(e for e in r['profiles'] if e['label']=='actual');ctrl=next(e for e in r['profiles'] if e['label']=='control');assert actual['ordered_prefix_sha256']!=ctrl['ordered_prefix_sha256']
    edges=lambda rows:{(a,b) for row in rows.values() for a,b in zip(row[:2*len(row)//3],row[1:2*len(row)//3])};assert edges(shape)==edges(control)
    hist={f.name:sha(f) for f in P.glob('*') if f.is_file() and (f.suffix in ['.py','.json','.md','.stderr']) and f.name not in ['check.json','result.json']}
    audit={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'resource_sha256':sha(P/'resource.json'),'formula_sha256':formulas,'history_hashes':hist,'tiny_known_key_cases':len(expected),'fixed_prefix_cells':679,'witnesses':witnesses,'scope':'Independent finite word-language reconstruction/source-key-IV-mechanics/job/formula byte hashes/process receipts; no UNSAT proof certificate, solver search replay or historical author linkage.'};(P/'check.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps({k:v for k,v in audit.items() if k!='history_hashes'},indent=2))
if __name__=='__main__':main()
