import hashlib,itertools,json,random,sys
from pathlib import Path
from ortools.sat.python import cp_model
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(P))
from prepare import source,digest,sha
from worker import build
from runtime import launch,preflight as runtime_preflight
def accepts(text,auto,alphabet):
    arcs={(a,c):b for a,c,b in auto['transitions']};state=auto['root']
    for ch in text:
        state=arcs.get((state,alphabet.index(ch)))
        if state is None:return False
    return state in auto['final_states']
def direct(text,words):
    parts=text.split(' ');return all(p in words for p in parts[:-1]) and any(w.startswith(parts[-1]) for w in words)
def encode(text,q,inc,alphabet,iv):
    inverse={v:i for i,v in enumerate(q)};row=[iv]
    for c in text:row.append(inverse[(q[row[-1]]+inc[alphabet.index(c)])%len(q)])
    return row
def main():
    from prepare import automaton
    resource=json.loads((P/'resource.json').read_text());body,alphabet,path=source();words=set(body.split());assert sorted(words)==resource['words']
    samples=set(words)
    for w in words:samples.update(w[:i] for i in range(1,len(w)))
    for s in samples:assert accepts(s,resource['automaton'],alphabet)
    rng=random.Random(343000)
    for _ in range(128):
        sample=' '.join(rng.choice(resource['words']) for _ in range(4));sample=sample[:rng.randrange(1,len(sample)+1)];assert accepts(sample,resource['automaton'],alphabet)==direct(sample,words)
        bad=''.join(rng.choice(alphabet) for _ in range(15));assert accepts(bad,resource['automaton'],alphabet)==direct(bad,words)
    auto=automaton(['a','ab','bba'],'ab ');tiny=[]
    for n in [5,7]:
        for length in range(1,5):
            for chars in itertools.product('ab ',repeat=length):
                text=''.join(chars);job={'n':n,'size':3,'prefixes':[encode(text,list(range(n)),[1,2,3],'ab ',0)],'automaton':auto,'fixed_q':list(range(n)),'fixed_increments':[1,2,3]};m,q,inc,pl=build(job);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=2;answer=s.solve(m);expected=direct(text,{'a','ab','bba'});assert answer==(cp_model.OPTIMAL if expected else cp_model.INFEASIBLE);tiny.append([n,text,expected])
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036;reserve=body[8*len(body)//10:];rng=random.Random(343001);q=rng.sample(range(83),83);inc=rng.sample(range(1,83),37);plain={};raw={};offsets={}
    for i,(name,row) in enumerate(shape.items()):
        at=(i+1)*len(reserve)//11;at=reserve.index(' ',at)+1;part=reserve[at:at+len(row)-1];assert len(part)==len(row)-1 and not part.startswith(' ');plain[name]=part;offsets[name]=at;raw[name]=encode(part,q,inc,alphabet,rng.randrange(83));assert accepts(part,resource['automaton'],alphabet)
    truth={'seed':343001,'q':q,'increments':inc,'plaintext':plain,'raw':raw,'offsets_in_last20pct':offsets,'key_sha256':digest([q,inc]),'input_sha256':digest(raw),'plaintext_sha256':digest(plain)};(P/'truth.json').write_text(json.dumps(truth,indent=2)+'\n')
    scale=pow((q[1]-q[0])%83,-1,83);canonical=[((v-q[0])*scale)%83 for v in q];increments=[v*scale%83 for v in inc]
    job={'n':83,'size':37,'prefixes':[r[:2*len(r)//3] for r in raw.values()],'automaton':resource['automaton'],'fixed_q':canonical,'fixed_increments':increments,'seconds':10};inp=P/'fixed.job.json';out=P/'fixed.freeze.json';inp.write_text(json.dumps(job)+'\n');runtime=runtime_preflight(P);process=launch([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(inp),str(out)],'fixed',P,60);result=json.loads(out.read_text()) if process['exit_code']==0 and out.exists() else {'status':'PARENT_STOP','q':None}
    ok=result['status']=='OPTIMAL' and result['q']==canonical and result['increments']==increments
    r={'status':'PASS' if ok else 'FAILED_FIXED_KEY_GATE','worker_sha256':sha(P/'worker.py'),'resource_sha256':sha(P/'resource.json'),'preflight_sha256':sha(Path(__file__)),'runtime_sha256':sha(P/'runtime.py'),'tiny':tiny,'word_prefix_checks':len(samples),'random_language_checks':256,'runtime_probes':runtime,'fixed_process':process,'fixed_result':result,'truth_sha256':sha(P/'truth.json')}
    (P/'preflight.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status'],result['status'],process,flush=True)
if __name__=='__main__':main()
