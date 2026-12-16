import itertools,json,math,random,subprocess
from core import *
from source_model import construct
MASK=(1<<64)-1
def python_batch(request):
    rows,param,C,key,T,state,attempts=request;key=key[:];n=param[0]
    def nxt():
        nonlocal state
        x=state;x^=x>>12;x^=(x<<25)&MASK;x^=x>>27;state=x;return(x*2685821657736338717)&MASK
    v=literal(rows,key,param,C);E=v['fitness'];bad=v['bad'];best=E;bestbad=bad;bestkey=key[:];validkey=key[:]if not bad else None;validcost=E if not bad else None;stats=[0]*5
    for _ in range(attempts):
        if validkey is not None:break
        i=nxt()%n;j=nxt()%(n-1);j+=j>=i;key[i],key[j]=key[j],key[i]
        v=literal(rows,key,param,C);trial=v['fitness'];tb=v['bad'];delta=trial-E
        if tb==0:validkey=key[:];validcost=trial
        accepted=delta<=0 or ((nxt()>>11)+.5)*2**-53<math.exp(-delta/T);stats[0]+=1
        if accepted:
            stats[1]+=1;stats[2 if delta>0 else 3 if delta<0 else 4]+=1;E=trial;bad=tb
            if E<best:best=E;bestbad=bad;bestkey=key[:]
        else:key[i],key[j]=key[j],key[i]
    return dict(key=key,fitness=E,bad=bad,best_key=bestkey,best_fitness=best,best_bad=bestbad,valid_key=validkey,valid_fitness=validcost,rng=state,stats=stats)

def main():
    config=json.loads((HERE/'config.json').read_bytes());C=costs(config);param=config['parameter']
    compiler=Path('C:/Users/Seppe/AppData/Local/uv/cache/archive-v0/dzuCFbhjo3XwQezrBKwWA/ziglang/zig.exe')
    subprocess.run([str(compiler),'cc','-O3','-shared','-o','profile.dll','profile.c','-lm'],cwd=HERE,check=True)
    save('build.json',dict(compiler=str(compiler),compiler_sha256=sha(compiler),source_sha256=sha(HERE/'profile.c'),binary_sha256=sha(HERE/'profile.dll')))
    sources=construct(config);count=0
    for i,src in enumerate(sources):
        save('source'+str(i)+'.json',src);rng=random.Random(913700+i)
        keys=[src['key']]+[rng.sample(range(83),83)for _ in range(1000)]
        for key in keys:
            v=literal(src['rows'],key,param,C);assert score(src['rows'],key,param,C)==(v['fitness'],v['bad']);count+=1
        assert literal(src['rows'],src['key'],param,C)['heads']==src['words']
    tiny=[[0,1,1,2,3,2,0,4]];tc=[71,341]
    for key in itertools.permutations(range(5)):
        v=literal(tiny,list(key),[5,1,1,2],tc);assert score(tiny,list(key),[5,1,1,2],tc)==(v['fitness'],v['bad']);count+=1
    key=random.Random(913778).sample(range(83),83);request=(tiny,param,C,key,1.3*4096,913888,1000)
    assert native_batch(request)==python_batch(request)
    src=sources[1];request=(src['rows'],param,C,src['key'],1024,913889,1000)
    assert native_batch(request)==python_batch(request)and native_batch(request)['stats'][0]==0
    # First proposal restores the true root; penalize legal heads heavily to force rejection.
    state=913889
    def nxt():
        nonlocal state
        x=state;x^=x>>12;x^=(x<<25)&MASK;x^=x>>27;state=x;return(x*2685821657736338717)&MASK
    i=nxt()%83;j=nxt()%82;j+=j>=i;key=src['key'][:];key[i],key[j]=key[j],key[i]
    request=(src['rows'],param,[40960]*41,key,1024,913889,1000);native=native_batch(request)
    assert native==python_batch(request)and native['stats'][0]==1 and native['stats'][1]==0 and native['valid_key']==src['key']and native['bad']>0
    paths=list(HERE.glob('*.py'))+[HERE/n for n in ['PLAN.md','config.json','profile.c','profile.dll','build.json','source0.json','source1.json']]+[ROOT/'data/corpus.json']
    save('preflight.json',dict(status='PASS',scores=count,proposal_trace=1000,rejected_valid_proposal=True,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
    print('PREFLIGHT PASS',count)
if __name__=='__main__':main()
