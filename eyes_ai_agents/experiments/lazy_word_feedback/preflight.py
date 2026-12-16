import itertools,json,random,sys
from pathlib import Path
import z3
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.word_feedback.prepare import source,automaton,sha,digest
from experiments.word_feedback.runtime import launch,preflight as runtime_preflight
from worker import build
def direct(text):
    parts=text.split(' ');words={'a','ab','bba'};return all(p in words for p in parts[:-1]) and any(w.startswith(parts[-1]) for w in words)
def main():
    resource=json.loads((ROOT/'experiments/word_feedback/resource.json').read_text());assert sha(ROOT/'experiments/word_feedback/resource.json')=='c90534ae6da35a2caf075dc34964066d788a1f5fefb18988b187a43cd7e26000';tiny=[];auto=automaton(['a','ab','bba'],'ab ')
    for n in [5,7]:
        for length in range(1,5):
            for chars in itertools.product('ab ',repeat=length):
                text=''.join(chars);row=[0]
                for c in text:row.append((row[-1]+{'a':1,'b':2,' ':3}[c])%n)
                job={'n':n,'alphabet':'ab ','automaton':auto,'prefixes':[row],'fixed_q':list(range(n)),'fixed_increments':[1,2,3],'timeout_ms':2000};solver,*_=build(job);answer=solver.check();expected=direct(text);assert answer==(z3.sat if expected else z3.unsat);tiny.append([n,text,str(answer)])
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036;body,alphabet,path=source();reserve=body[8*len(body)//10:];rng=random.Random(344001);q=rng.sample(range(83),83);inc=rng.sample(range(1,83),37);inverse=[q.index(i) for i in range(83)];raw={};plain={};offsets={}
    for index,(name,row) in enumerate(shape.items()):
        at=reserve.index(' ',(index+1)*len(reserve)//11)+1;text=reserve[at:at+len(row)-1];assert len(text)==len(row)-1;out=[rng.randrange(83)]
        for c in text:out.append(inverse[(q[out[-1]]+inc[alphabet.index(c)])%83])
        raw[name]=out;plain[name]=text;offsets[name]=at
    truth={'seed':344001,'q':q,'increments':inc,'plaintext':plain,'raw':raw,'offsets_in_last20pct':offsets,'input_sha256':digest(raw),'key_sha256':digest([q,inc]),'source_sha256':sha(path)};(P/'truth.json').write_text(json.dumps(truth,indent=2)+'\n');scale=pow((q[1]-q[0])%83,-1,83);cq=[((v-q[0])*scale)%83 for v in q];cs=[v*scale%83 for v in inc]
    job={'n':83,'alphabet':alphabet,'automaton':resource['automaton'],'prefixes':[row[:2*len(row)//3] for row in raw.values()],'fixed_q':cq,'fixed_increments':cs,'timeout_ms':10000};inp=P/'fixed.job.json';out=P/'fixed.freeze.json';inp.write_text(json.dumps(job)+'\n');probes=runtime_preflight(P);process=launch([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(inp),str(out)],'fixed',P,60);result=json.loads(out.read_text()) if process['exit_code']==0 and out.exists() else {'status':'UNKNOWN_'+str(process['watchdog']) if process['watchdog'] else 'WORKER_ERROR','q':None};status='PASS' if result['status']=='sat' and result['q']==cq and result['increments']==cs else 'FAILED_FIXED_KEY_GATE'
    r={'status':status,'worker_sha256':sha(P/'worker.py'),'preflight_sha256':sha(Path(__file__)),'resource_sha256':sha(ROOT/'experiments/word_feedback/resource.json'),'runtime_sha256':sha(ROOT/'experiments/word_feedback/runtime.py'),'truth_sha256':sha(P/'truth.json'),'tiny':tiny,'runtime_probes':probes,'fixed_process':process,'fixed_result':result};(P/'preflight.json').write_text(json.dumps(r,indent=2)+'\n');print(status,result['status'],process,flush=True)
if __name__=='__main__':main()
