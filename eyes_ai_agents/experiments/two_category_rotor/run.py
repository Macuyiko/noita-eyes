import hashlib,json,random,subprocess,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
from preflight import encode
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    pre=json.loads((P/'preflight.json').read_text());assert pre['status']=='PASS' and pre['worker_sha256']==sha(P/'worker.py')
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    m=model('en');reserve=m['values'][8*len(m['values'])//10:];at=len(reserve)//2;plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[name])==len(row)-1
    rng=random.Random(336001);deck=list(range(83));rng.shuffle(deck);mapping=list(range(36));rng.shuffle(mapping);mapping.append(36)
    heads=list(range(1,72,2));plant={name:[rng.randrange(83)]+encode([mapping[c] for c in text],deck,heads) for name,text in plain.items()}
    truth={'deck':deck,'positions':[deck.index(c) for c in range(83)],'character_to_head':mapping,'plaintext':plain,'raw':plant}
    (P/'truth.json').write_text(json.dumps(truth,indent=2)+'\n')
    deps=[ROOT/'data/corpus.json',P/'PLAN.md',P/'worker.py',P/'preflight.py',P/'preflight.json',Path(__file__),ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/omission_actual/inputs.json',ROOT/'experiments/numeric_middle_deck/run.py']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'truth_sha256':sha(P/'truth.json'),'source_model':{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},'profiles':[]}
    for label,raw in [('plant',plant),('actual',rows),('control',control)]:
        job={'n':83,'letter_heads':heads,'prefixes':[r[1:2*len(r)//3] for r in raw.values()],'timeout_ms':90000}
        path=P/f'{label}.job.json';out=P/f'{label}.freeze.json';path.write_text(json.dumps(job,indent=2)+'\n');started=time.perf_counter()
        with (P/f'{label}.stdout').open('w') as stdout,(P/f'{label}.stderr').open('w') as stderr:
            proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path),str(out)],stdout=stdout,stderr=stderr)
            timedout=False
            try:code=proc.wait(timeout=240)
            except subprocess.TimeoutExpired:proc.kill();code=proc.wait();timedout=True
        process={'pid':proc.pid,'exit_code':code,'watchdog':timedout,'reaped':True,'seconds':time.perf_counter()-started}
        entry={'label':label,'input_sha256':digest(raw),'process':process,'result':json.loads(out.read_text()) if code==0 and out.exists() else {'status':'UNKNOWN_WATCHDOG' if timedout else 'WORKER_ERROR','positions':None}}
        report['profiles'].append(entry);(P/'result.json').write_text(json.dumps(report,indent=2)+'\n')
        print(label,entry['result']['status'],process['seconds'],flush=True)
    report['terminal']=True;(P/'result.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
