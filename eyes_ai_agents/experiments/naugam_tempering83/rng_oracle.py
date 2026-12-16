import itertools,json,math,random,subprocess
from core import HERE,ROOT,sha,save,source,physical,score,native_batch
MASK=(1<<64)-1
def nextvalue(state):
    state^=state>>12;state^=(state<<25)&MASK;state^=state>>27;state&=MASK
    return state,(state*2685821657736338717)&MASK
def python_batch(rows,param,key,T,state,attempts):
    key=key[:];E=physical(rows,key,param)[0];best=E;bestkey=key[:];stats=[0]*5;n=param[0]
    for _ in range(attempts):
        if not best:break
        state,x=nextvalue(state);i=x%n;state,x=nextvalue(state);j=x%(n-1);j+=j>=i
        key[i],key[j]=key[j],key[i];trial=physical(rows,key,param)[0];delta=trial-E
        if delta<=0:accepted=True
        else:state,x=nextvalue(state);u=((x>>11)+0.5)*2**-53;accepted=u<math.exp(-delta/T)
        stats[0]+=1
        if accepted:
            stats[1]+=1;stats[2 if delta>0 else 3 if delta<0 else 4]+=1;E=trial
            if E<best:best=E;bestkey=key[:]
        else:key[i],key[j]=key[j],key[i]
    return dict(key=key,energy=E,best_key=bestkey,best_energy=best,rng=state,stats=stats)
def main():
    assert not(HERE/'preflight.json').exists()
    old=json.loads((ROOT/'experiments/naugam_origin_dfs/build.json').read_bytes());compiler=old['compiler'];assert __import__('pathlib').Path(compiler).is_file()
    version=subprocess.run([compiler,'version'],capture_output=True,text=True,check=True).stdout.strip()
    command=[compiler,'cc','-O3','-shared','-o',str(HERE/'anneal.dll'),str(HERE/'anneal.c'),'-lm']
    built=subprocess.run(command,capture_output=True,text=True,check=True);save('build.json',dict(compiler=compiler,version=version,command=command,stderr=built.stderr,source_sha256=sha(HERE/'anneal.c'),dll_sha256=sha(HERE/'anneal.dll')))
    src=source();save('source.json',src);assert physical(src['rows'],src['key'],src['parameter'])==(0,src['words'])and score(src['rows'],src['key'],src['parameter'])==0
    rng=random.Random(910777)
    for _ in range(1000):
        key=list(range(29));rng.shuffle(key);assert physical(src['rows'],key,src['parameter'])[0]==score(src['rows'],key,src['parameter'])
    smallrows=[[0,1,1,2,3,2,0,4]];param=[5,1,1,2]
    for key in itertools.permutations(range(5)):assert physical(smallrows,list(key),param)[0]==score(smallrows,list(key),param)
    request=(smallrows,param,[3,1,4,0,2],1.3,910888,1000);expected=python_batch(*request);observed=native_batch(request)
    assert expected==observed and expected['stats'][0]==1000
    result=dict(status='PASS',score_controls=1121,metropolis_proposals_exactly_replayed=1000,metropolis_stats=observed['stats'],
                source_sha256=sha(HERE/'source.json'),hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'anneal.c',HERE/'anneal.dll',HERE/'build.json',HERE/'core.py',HERE/'preflight.py']})
    save('preflight.json',result);print(json.dumps({k:v for k,v in result.items()if k!='hashes'},indent=2))
if __name__=='__main__':main()
