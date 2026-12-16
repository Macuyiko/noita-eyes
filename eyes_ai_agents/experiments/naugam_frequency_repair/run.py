import ctypes,itertools,json,random,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PREV=HERE.parent/'naugam_frequency_tempering'
sys.path.insert(0,str(PREV))
from core import literal,library,arrays,sha,digest
PARAM=[83,33,8,41]
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def evaluator(rows):
    dll=library();L,ct,C,key=arrays(rows,list(range(83)),[0]*41);bad=ctypes.c_int()
    def score(root):
        key[:]=root;E=dll.profile(*PARAM,len(rows),L,ct,C,key,ctypes.byref(bad));assert E==4096*bad.value;return bad.value
    return score
def main():
    assert not(HERE/'result.json').exists()
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    srcs=[json.loads((PREV/f'source{i}.json').read_bytes())for i in range(2)];prior=[json.loads((PREV/f'control{i}.json').read_bytes())for i in range(2)]
    paths=[HERE/'PLAN.md',HERE/'run.py',ROOT/'data/corpus.json']+[PREV/n for n in ['core.py','profile.c','profile.dll','source0.json','source1.json','control0.json','control1.json','audit.json']]
    hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}
    checks=0
    for i,src in enumerate(srcs):
        oracle=evaluator(src['rows']);truth=literal(src['rows'],src['key'],PARAM,[0]*41);assert truth['bad']==0 and truth['heads']==src['words']and oracle(src['key'])==0
        rng=random.Random(914000+i)
        for _ in range(500):
            key=rng.sample(range(83),83);assert oracle(key)==literal(src['rows'],key,PARAM,[0]*41)['bad'];checks+=1
    dll=library();tiny=[[0,1,1,2,3,2,0,4]]
    for key in itertools.permutations(range(5)):
        key=list(key);L,ct,C,k=arrays(tiny,key,[0]*2);bad=ctypes.c_int();E=dll.profile(5,1,1,2,1,L,ct,C,k,ctypes.byref(bad))
        assert bad.value==literal(tiny,key,[5,1,1,2],[0,0])['bad']and E==4096*bad.value;checks+=1
    save('preflight.json',dict(status='PASS',scores=checks,hashes=hashes))
    outcomes=[]
    for case,src in enumerate(srcs):
        key=prior[case]['selected']['key'][:];oracle=evaluator(src['rows']);error=oracle(key);initial=key[:];history=[];begin=time.perf_counter();stop='MOVE_CAP'
        for step in range(200):
            if error==0:stop='PHYSICAL_ZERO';break
            scores=[];best=error;move=None
            for i,j in itertools.combinations(range(83),2):
                key[i],key[j]=key[j],key[i];b=oracle(key);scores.append(b);key[i],key[j]=key[j],key[i]
                if b<best:best=b;move=[i,j]
            history.append(dict(step=step,key=key[:],bad=error,scores=scores,move=move,best=best))
            if move is None:stop='LOCAL_MINIMUM';break
            i,j=move;key[i],key[j]=key[j],key[i];error=best
            if error==0:stop='PHYSICAL_ZERO';break
            if time.perf_counter()-begin>=180:stop='TIME_GUARD';break
        replay=literal(src['rows'],key,PARAM,[0]*41);assert replay['bad']==error
        out=dict(case=case,initial_key=initial,initial_bad=oracle(initial),history=history,key=key,bad=error,heads=replay['heads'],stop=stop,seconds=time.perf_counter()-begin,
                 exact_key=key==src['key'],exact_heads=replay['heads']==src['words'],true_root_positions=sum(a==b for a,b in zip(key,src['key'])))
        outcomes.append(out);save(f'control{case}.json',out);print(case,'initial',out['initial_bad'],'final',error,'scans',len(history),'exact',out['exact_key'],'seconds',out['seconds'],flush=True)
    save('result.json',dict(status='TERMINAL',actual_run=False,hashes=hashes,preflight_sha256=sha(HERE/'preflight.json'),outcomes=[dict(case=o['case'],bad=o['bad'],stop=o['stop'],exact_key=o['exact_key'],exact_heads=o['exact_heads'],sha256=sha(HERE/f'control{o["case"]}.json'))for o in outcomes]))
if __name__=='__main__':main()
