"""Four fixed conditional recovery plants; no actual Noita fitting."""
import concurrent.futures
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path
import engine

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LENGTHS=[99,103,118,102,137,124,119,120,114]
ALIGN=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(role,i):return int.from_bytes(hashlib.sha256(f'N81|20261030|{role}|{i}'.encode()).digest()[:8],'big')


def plant(i):
    rng=random.Random(seed('plant',i))
    k=rng.randrange(1,82);deck=rng.sample(range(83),83)
    active=[0,82]+rng.sample([p for p in range(1,82) if p!=k],24)
    mapping=rng.sample(active,26)
    base=[[rng.randrange(26) for _ in range(n)] for n in LENGTHS]
    plain=engine.copy_plain(base,ALIGN)
    rows=[];slots=[]
    for row in plain:
        d=list(deck);raw=[];positions=[]
        for x in row:
            p=mapping[x];c=d.pop(p);d.insert(k,c);raw.append(c);positions.append(p)
        assert engine.literal(deck,k,raw)==positions
        rows.append(raw);slots.append(positions)
    for a,s,b,t,n in ALIGN:
        assert slots[a][s:s+n]==slots[b][t:t+n]
        forward={};reverse={}
        for x,y in zip(rows[a][s:s+n],rows[b][t:t+n]):
            assert forward.setdefault(x,y)==y and reverse.setdefault(y,x)==x
    key={'deck':deck,'depth':k,'active':sorted(active),'letter_slots':mapping}
    return {'index':i,'key':key,'key_sha256':digest(key),'base_plain':base,'plain':plain,
            'rows':rows,'slots':slots,'raw_sha256':digest(rows),'copy_graph':'three registered selector-word hypotheses'}


def execute(case,mode):
    folder=HERE/'results'/f'{mode}_{case["index"]}';folder.mkdir()
    prefix=[r[:-10] for r in case['rows']]
    coverage=len(set(x for row in prefix for x in row))
    if coverage<83 and mode=='aligned':
        report={'gate':False,'diagnosis':'UNKNOWN_COVERAGE','coverage':coverage,'process_launched':False,'fit':None}
    else:
        data={'rows':prefix,'n':83,'cap':26,'seed':seed('fit',case['index'])&0x7fffffff,
              'wall':600,'deterministic':300,'alignments':ALIGN if mode=='aligned' else []}
        with (folder/'input.json').open('x',encoding='utf-8') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
        start=time.monotonic()
        process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
        with (folder/'live_process.json').open('x',encoding='utf-8') as f:json.dump({'pid':process.pid,'parent_pid':os.getpid(),'monotonic_start':start,'deadline':720},f)
        killed=False;kill_record=None
        try:stdout,stderr=process.communicate(timeout=720)
        except subprocess.TimeoutExpired:
            if process.poll() is None:
                killed=True
                if os.name=='nt':
                    kill=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True)
                    kill_record={'exitcode':kill.returncode,'stdout':kill.stdout,'stderr':kill.stderr}
                else:process.kill()
            stdout,stderr=process.communicate()
        elapsed=time.monotonic()-start
        (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
        fit=json.loads(stdout) if not killed and process.returncode==0 else None
        report={'process_elapsed':elapsed,'parent_deadline':720,'kill_requested':killed,'kill_record':kill_record,
                'reaped':process.poll() is not None,'exitcode':process.returncode,'process_launched':True,
                'coverage':coverage,'fit':fit,'gate':False,
                'diagnosis':'UNKNOWN_PARENT_TIMEOUT' if killed else 'WORKER_ERROR' if not fit else 'UNKNOWN_NATIVE' if fit['status']=='UNKNOWN' else 'UNVERIFIED_'+fit['status']}
        if fit and fit['key']:
            k=fit['key'];truth=case['key'];mirrored=truth['depth']>41
            expected_deck=truth['deck'][::-1] if mirrored else truth['deck']
            expected_depth=82-truth['depth'] if mirrored else truth['depth']
            exact=k['deck']==expected_deck and k['depth']==expected_depth
            prefix_ok=True;correct=0;suffix=0;selected=[]
            for raw,real_slots,returned in zip(case['rows'],case['slots'],k['prefix_slots']):
                value=engine.literal(k['deck'],k['depth'],raw)
                if value is None:prefix_ok=False;continue
                selected.append(value)
                prefix_ok &= value[:-10]==returned and set(returned)<=set(k['active'])
                expected=[82-p if mirrored else p for p in real_slots]
                correct+=sum(a==b for a,b in zip(value[:-10],expected[:-10]))
                suffix+=sum(p in k['active'] for p in value[-10:])
            equality_ok=all(selected[a][s:s+n]==selected[b][t:t+n] for a,s,b,t,n in ALIGN) if len(selected)==9 else False
            report['evaluation']={'exact_key_mod_reflection':exact,'prefix_replay':prefix_ok,'prefix_slot_correct':correct,
                                  'prefix_total':946,'suffix_membership':suffix,'suffix_total':90,'assumed_equalities':equality_ok}
            report['gate']=bool(exact and prefix_ok and correct==946 and suffix>=81 and (equality_ok or mode=='ablation'))
            report['diagnosis']='PASS' if report['gate'] else 'WRONG_OR_NONPREDICTIVE_KEY'
        report['hashes']={p:sha(folder/p) for p in ['input.json','events.jsonl','progress.log','stdout.txt','stderr.txt'] if (folder/p).exists()}
    with (folder/'result.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(mode,case['index'],report['diagnosis'],'coverage',coverage,'elapsed',report.get('process_elapsed'),flush=True)
    return report


def main():
    out=HERE/'results';out.mkdir(exist_ok=True)
    assert not (out/'index.json').exists()
    p=json.loads((out/'preflight.json').read_text());assert len(p['cases'])==32
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_text())['full'];assert list(map(len,raw.values()))==LENGTHS and sum(map(len,raw.values()))==1036
    prior=ROOT/'experiments/interior_recency/results/index.json'
    old=json.loads(prior.read_text());assert sha(engine.PRIOR/'model.py')==old['code_hashes']['model.py']
    cases=[plant(i) for i in range(4)];assert len({c['key_sha256'] for c in cases})==4
    for c in cases:
        with (out/f'plant_{c["index"]}.json').open('x',encoding='utf-8') as f:json.dump(c,f,separators=(',',':'))
    bindings={'current':{p:sha(HERE/p) for p in ['PROTOCOL.md','engine.py','preflight.py','worker.py','run.py']},
              'prior':{'experiments/interior_recency/model.py':sha(engine.PRIOR/'model.py')},
              'corpus':sha(corpus),'preflight':sha(out/'preflight.json')}
    with (out/'bindings.json').open('x',encoding='utf-8') as f:json.dump(bindings,f,indent=2)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:aligned=list(pool.map(lambda c:execute(c,'aligned'),cases))
    admitted=all(r['gate'] for r in aligned)
    ablations=[]
    if admitted:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:ablations=list(pool.map(lambda c:execute(c,'ablation'),cases))
    index={'experiment':'N81','admitted':admitted,'actual_target_fits':0,'solution_claim':False,
           'aligned_workers':sum(r['process_launched'] for r in aligned),'ablation_workers':len(ablations),
           'bindings_sha256':sha(out/'bindings.json'),'plant_hashes':{str(i):sha(out/f'plant_{i}.json') for i in range(4)},
           'result_hashes':{f'{mode}_{i}':sha(out/f'{mode}_{i}'/'result.json') for mode,values in [('aligned',aligned),('ablation',ablations)] for i in range(len(values))}}
    with (out/'index.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2)
    print('N81 terminal; admission',admitted,'actual target fits0; ablation workers',len(ablations),flush=True)


if __name__=='__main__':main()
