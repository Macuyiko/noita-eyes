import hashlib,itertools,json,random,re,string,sys,unicodedata
from pathlib import Path
import z3
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(P))
from worker import regex
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(p):return json.loads(p.read_text())
def main():
    pre=load(P/'preflight.json');assert pre['status']=='FAILED_FIXED_KEY_GATE';assert pre['worker_sha256']==sha(P/'worker.py') and pre['preflight_sha256']==sha(P/'preflight.py') and pre['runtime_sha256']==sha(ROOT/'experiments/word_feedback/runtime.py') and pre['truth_sha256']==sha(P/'truth.json')
    resource=load(ROOT/'experiments/word_feedback/resource.json');assert pre['resource_sha256']==sha(ROOT/'experiments/word_feedback/resource.json')=='c90534ae6da35a2caf075dc34964066d788a1f5fefb18988b187a43cd7e26000';auto=resource['automaton'];alphabet=resource['alphabet'];terminal=set();children=[[] for _ in range(auto['states'])]
    for a,c,b in auto['transitions']:
        if c==36:assert b==auto['root'];terminal.add(a)
        else:assert b<a;children[a].append((c,b))
    language,full,prefix=regex(auto,alphabet);residual=[];eps=z3.Re('')
    # Validate every node's encoded transition/epsilon structure, then derive
    # the entire finite root language by an independent set-valued induction.
    for state in range(auto['states']):
        expected_full=([eps] if state in terminal else [])+[z3.Concat(z3.Re(alphabet[c]),full[b]) for c,b in children[state]]
        expected_prefix=[eps]+[z3.Concat(z3.Re(alphabet[c]),prefix[b]) for c,b in children[state]]
        f=z3.Union(*expected_full) if len(expected_full)>1 else expected_full[0];p=z3.Union(*expected_prefix) if len(expected_prefix)>1 else expected_prefix[0];assert full[state].eq(f) and prefix[state].eq(p)
        words={''} if state in terminal else set()
        for c,b in children[state]:words.update(alphabet[c]+s for s in residual[b])
        assert words;residual.append(words)
    assert residual[auto['root']]==set(resource['words']) and language.eq(z3.Concat(z3.Star(z3.Concat(full[auto['root']],z3.Re(' '))),prefix[auto['root']]))
    expected=[]
    for n in [5,7]:
        for length in range(1,5):
            for letters in itertools.product('ab ',repeat=length):
                text=''.join(letters);parts=text.split(' ');ok=all(w in {'a','ab','bba'} for w in parts[:-1]) and any(w.startswith(parts[-1]) for w in ['a','ab','bba']);expected.append([n,text,'sat' if ok else 'unsat'])
    assert expected==pre['tiny']
    path=ROOT/'experiments/homophonic_language/resources/en.txt';lines=path.read_text(encoding='utf-8-sig').splitlines();start=next(i for i,s in enumerate(lines) if s.startswith('*** START OF '));end=next(i for i,s in enumerate(lines) if s.startswith('*** END OF '));body=unicodedata.normalize('NFC','\n'.join(lines[start+1:end])).lower();body=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in body)).strip();assert hashlib.sha256(body.encode()).hexdigest()==resource['normalized_sha256'] and sha(path)==resource['source_sha256']
    shape=load(ROOT/'data/corpus.json')['full'];assert sum(map(len,shape.values()))==1036;truth=load(P/'truth.json');rng=random.Random(344001);q=rng.sample(range(83),83);inc=rng.sample(range(1,83),37);assert q==truth['q'] and inc==truth['increments'];reserve=body[8*len(body)//10:];inverse={v:i for i,v in enumerate(q)}
    for index,(name,row) in enumerate(shape.items()):
        at=reserve.index(' ',(index+1)*len(reserve)//11)+1;text=reserve[at:at+len(row)-1];assert at==truth['offsets_in_last20pct'][name] and text==truth['plaintext'][name];out=[rng.randrange(83)]
        for c in text:out.append(inverse[(q[out[-1]]+inc[alphabet.index(c)])%83])
        assert out==truth['raw'][name];parts=text.split(' ');assert all(w in residual[auto['root']] for w in parts[:-1]) and any(w.startswith(parts[-1]) for w in residual[auto['root']])
    assert truth['source_sha256']==sha(path) and truth['key_sha256']==digest([q,inc]) and truth['input_sha256']==digest(truth['raw'])
    job=load(P/'fixed.job.json');result=load(P/'fixed.freeze.json');scale=pow((q[1]-q[0])%83,-1,83);cq=[((v-q[0])*scale)%83 for v in q];cs=[v*scale%83 for v in inc]
    assert job=={'n':83,'alphabet':alphabet,'automaton':auto,'prefixes':[row[:2*len(row)//3] for row in truth['raw'].values()],'fixed_q':cq,'fixed_increments':cs,'timeout_ms':10000};assert sum(len(row)-1 for row in job['prefixes'])==679
    assert result==pre['fixed_result'] and result['status']=='unknown' and result['reason_unknown']=='timeout' and result['q'] is None and result['increments'] is None and result['train_texts'] is None and result['job_sha256']==sha(P/'fixed.job.json') and result['worker_sha256']==sha(P/'worker.py') and result['formula_sha256']==sha(P/'fixed.freeze.smt2') and result['version']=='4.15.3'
    process=pre['fixed_process'];assert process['exit_code']==0 and process['watchdog'] is None and process['reaped'] and result['worker_pid']==process['pid'] and result['worker_executable']==process['launched_executable'] and process['sampled_private_peak']<process['parent_private_limit_bytes'] and process['parent_limit_seconds']==60
    assert pre['runtime_probes']==load(P/'runtime_probes.json') and [p['watchdog'] for p in pre['runtime_probes']]==['WALL_LIMIT','MEMORY_LIMIT'];assert all(p['reaped'] for p in pre['runtime_probes'])
    assert not any((P/f'{label}.job.json').exists() for label in ['plant','actual','control'])
    dependencies=[ROOT/'data/corpus.json',path,ROOT/'experiments/word_feedback/resource.json',ROOT/'experiments/word_feedback/prepare.py',ROOT/'experiments/word_feedback/runtime.py']+[P/f for f in ['PLAN.md','worker.py','preflight.py','preflight.json','truth.json','fixed.job.json','fixed.freeze.json','fixed.freeze.smt2','runtime_probes.json']]
    out={'status':'PASS','preflight_sha256':sha(P/'preflight.json'),'checker_sha256':sha(Path(__file__)),'hashes':{str(p.relative_to(ROOT)):sha(p) for p in dependencies},'tiny_cases':240,'regex_nodes_checked':2*auto['states'],'known_key_body_replay_cells':1027,'fixed_prefix_cells':679,'unknown_key_jobs':0,'scope':'Regex DAG grammar structure and finite dictionary induction/source-key-IV regeneration/direct supplied-key replay/hash/process verification. No solver search replay, full-size SAT result, unknown-key recovery or cipher exclusion.'};(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='hashes'},indent=2))
if __name__=='__main__':main()
