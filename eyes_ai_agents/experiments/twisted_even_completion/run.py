from concurrent.futures import ProcessPoolExecutor,as_completed
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time
import engine as E
import encoding

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')


def full_extension(receipt,maps,labels):
    model=json.loads((HERE/(receipt['name']+'.model.json')).read_bytes());chart={int(c):9*p[0]+p[1] for c,p in model['chart'].items()};ps=model['actions']
    path=ROOT/'experiments/twisted_extension_reduction/run.py';spec=importlib.util.spec_from_file_location('frozen_extension',path);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
    free=sorted(set(range(83))-set(labels)-{14,48,50,71});q=M.extend(chart,ps,set(free[:4]))
    for m,p in zip(maps,ps):assert all(M.act(p,q[c])==q[d] for c,d in m.items())
    out=dict(main_case=receipt['name'],full_chart=q,actions=ps,prefix_signs_not_imposed=True,
             scope='Compatible full relative readout only; no physical history/initializer/input-letter map/plaintext',
             full_chart_sha256=E.digest(q),extension_code_sha256=sha(path))
    save(receipt['name']+'.full_readout.json',out);return out


def main():
    assert not (HERE/'result.json').exists();start=time.monotonic();rng=random.Random(745);tiny=[]
    pairs=list(itertools.permutations(range(3),2));perms=list(itertools.permutations(range(3)))
    for i in range(16):
        chart=rng.sample(pairs,6);inverse={q:c for c,q in enumerate(chart)};p=rng.choice([p for p in perms if not encoding.sign(p)])
        last=[0,1,2] if i%2==0 else [1,2,0];maps=[{c:inverse[E.action(q,pair)] for c,pair in enumerate(chart)} for q in (p,last)]
        if i>=8:maps[-1]=dict(enumerate([1,0,2,3,4,5]))
        count=sum(all(E.action(last,q[c])==q[d] for c,d in maps[-1].items()) and any(all(E.action(p,q[c])==q[d] for c,d in maps[0].items()) for p in perms if not encoding.sign(p)) for q in itertools.permutations(pairs))
        receipt=E.worker((f'tiny{i:02}',3,list(range(6)),maps,[0],last,not bool(count),15,None));assert receipt['status']==('SAT' if count else 'UNSAT')
        checked=E.check_proof(receipt) if not count else None
        if checked:assert checked['verified']
        tiny.append(dict(maps=maps,last=last,valid_charts=count,receipt=receipt,check=checked));print(receipt['name'],receipt['status'],flush=True)
    cases=[dict(index=i,signs=[0,a,b],last=last) for i,(a,b,last) in enumerate((a,b,last) for a,b,last in itertools.product((0,1),(0,1),E.STUTTERS) if a or b)]
    sources=[E.plant(745000+c['index'],c['signs'],c['last']) for c in cases];save('sources.json',sources)
    controls=E.batch([(f'source{c["index"]}',9,list(range(68)),s['maps'],c['signs'],c['last'],False,180,s) for c,s in zip(cases,sources)],'controls')
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'encoding.py',HERE/'engine.py',Path(__file__),ROOT/'experiments/twisted_odd_certificate/audit.json',ROOT/'experiments/ordered_rup_repair/audit.json',ROOT/'experiments/twisted_extension_reduction/run.py',E.CHECK]
    out=dict(hashes={str(p.relative_to(ROOT)):sha(p) for p in paths},tiny=tiny,cases=cases,sources_sha256=sha(HERE/'sources.json'),controls=controls,actual=[],checks=[],extensions=[],complete=False)
    save('result.json',out)
    if not all(c['status']=='SAT' for c in controls):out.update(complete=True,stop='positive case-recovery gate failed');save('result.json',out);return
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    fullmaps=[dict(zip(raw[a][s:e],raw[b][t:t+e-s])) for a,s,e,b,t in E.W]
    labels=json.loads((ROOT/'experiments/twisted_extension_reduction/result.json').read_bytes())['labels'];maps=[{c:d for c,d in m.items() if c in labels} for m in fullmaps]
    out.update(actual_labels=labels,actual_maps=maps);save('result.json',out)
    tasks=[(f'actual{c["index"]}',9,labels,maps,c['signs'],c['last'],True,180,None) for c in cases]
    out['actual']=E.batch(tasks,'actual');save('result.json',out)
    for receipt in out['actual']:
        if receipt['status']=='SAT':out['extensions'].append(full_extension(receipt,fullmaps,labels))
    with ProcessPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(E.check_proof,x) for x in out['actual'] if x['status']=='UNSAT']
        for f in as_completed(futures):
            ch=f.result();out['checks'].append(ch);print(ch['name'],ch['status'],round(ch.get('seconds',0),3),flush=True);save('result.json',out)
    out.update(complete=True,all_remaining_certified=len(out['checks'])==6 and all(x['verified'] for x in out['checks']),seconds=time.monotonic()-start)
    save('result.json',out)


if __name__=='__main__':main()
