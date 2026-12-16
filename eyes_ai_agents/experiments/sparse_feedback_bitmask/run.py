import hashlib,json,random,subprocess,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def canonical(q):
    a=pow((q[1]-q[0])%83,-1,83);return [((v-q[0])*a)%83 for v in q]
def edges(rows):return sorted({(row[i-1],row[i]) for row in rows.values() for i in range(1,2*len(row)//3)})
def main():
    pre=json.loads((P/'preflight.json').read_text());assert pre['status']=='PASS' and pre['worker_sha256']==sha(P/'worker.py')
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    m=model('en');reserve=m['values'][8*len(m['values'])//10:];at=(len(reserve)-1027)//3;offset=at;plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[name])==len(row)-1
    rng=random.Random(340001);q=rng.sample(range(83),83);increments=rng.sample(range(1,83),37);inverse=[q.index(v) for v in range(83)];raw={}
    for name,text in plain.items():
        prev=rng.randrange(83);out=[prev]
        for c in text:prev=inverse[(q[prev]+increments[c])%83];out.append(prev)
        raw[name]=out
    truth={'q':q,'increments':increments,'plaintext':plain,'raw':raw,'source_offset':offset,'key_sha256':digest([q,increments])};(P/'truth.json').write_text(json.dumps(truth,indent=2)+'\n')
    deps=[ROOT/'data/corpus.json',P/'PLAN.md',P/'worker.py',P/'preflight.py',P/'preflight.json',Path(__file__),ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/omission_actual/inputs.json',ROOT/'experiments/numeric_middle_deck/run.py']
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'truth_sha256':sha(P/'truth.json'),'profiles':[],'character_fits':0}
    for label,data in [('plant',raw),('actual',rows),('control',control)]:
        job={'n':83,'cap':37,'edges':[list(e) for e in edges(data)],'timeout_ms':90000};path=P/f'{label}.job.json';out=P/f'{label}.freeze.json';path.write_text(json.dumps(job,indent=2)+'\n');start=time.perf_counter()
        with (P/f'{label}.stdout').open('w') as stdout,(P/f'{label}.stderr').open('w') as stderr:
            process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path),str(out)],stdout=stdout,stderr=stderr);killed=False
            try:code=process.wait(timeout=180)
            except subprocess.TimeoutExpired:process.kill();code=process.wait();killed=True
        runtime={'exit_code':code,'pid':process.pid,'watchdog':killed,'reaped':True,'seconds':time.perf_counter()-start}
        result=json.loads(out.read_text()) if code==0 and out.exists() else {'status':'UNKNOWN_WATCHDOG' if killed else 'WORKER_ERROR','q':None,'support':None}
        entry={'label':label,'input_sha256':digest(data),'process':runtime,'result':result}
        # Key/mask-only native freeze already written; no suffix influences witness.
        if result['q'] is not None:
            cq=result['q'];support=set(result['support']);entry['actual_prefix_support']=sorted({(cq[b]-cq[a])%83 for a,b in edges(data)})
            reserve_pairs=[(name,i,row[i-1],row[i]) for name,row in data.items() for i in range(2*len(row)//3,len(row))]
            entry['reserve_membership']=sum((cq[b]-cq[a])%83 in support for name,i,a,b in reserve_pairs)
            entry['first_reserve_unsupported']=next(([name,i,(cq[b]-cq[a])%83] for name,i,a,b in reserve_pairs if (cq[b]-cq[a])%83 not in support),None)
            if label=='plant':entry['canonical_q_matches']=sum(a==b for a,b in zip(canonical(q),cq))
        r['profiles'].append(entry);(P/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(label,result['status'],runtime['seconds'],entry.get('canonical_q_matches'),flush=True)
    r['terminal']=True;(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
