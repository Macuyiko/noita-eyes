import hashlib,itertools,json,random,time
from collections import Counter
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
TRIPLES=list(itertools.combinations(range(9),3))
MASKS=[sum(1<<c for c in t) for t in TRIPLES]
FORBIDDEN={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}
ALLOWED=[p for p in TRIPLES if p not in FORBIDDEN]
COMMAND={p:i for i,p in enumerate(ALLOWED)}
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),
         ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
KEEP=[0,2,3]
FRAMES=[a+b for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,9))]

def edges(rows):
    result={}
    for name,row in rows.items():
        loc=list(range(1,84));blank=0;path=[]
        for c in row:
            target=loc[c];path.append((blank,target));loc[c],blank=blank,target
        result[name]=path
    return result

@lru_cache(None)
def step(head,mask):
    pos=tuple(i for i,c in enumerate(head) if mask>>c&1)
    if pos not in COMMAND:return None,pos
    after=tuple(head[i] for i in pos)+tuple(head[i] for i in range(9) if i not in pos)
    return after,COMMAND[pos]

def evaluate(chart,rows,case_name):
    begin=time.perf_counter();paths=edges(rows);active={0}
    for w in KEEP:
        a,s,e,b,t=WINDOWS[w]
        active.update(x for k in range(e-s) for pair in zip(paths[a][s+k],paths[b][t+k]) for x in pair)
    free=sorted(set(range(84))-active)
    firstfree={n:next((i for i,(old,t) in enumerate(path) if t in free),len(path)) for n,path in paths.items()}
    records=[];legal=[];tied=[]
    for fi,head0 in enumerate(FRAMES):
        assert time.perf_counter()-begin<60,'layout budget exceeded'
        words={};error=None
        for name,row in rows.items():
            head=head0;word=[]
            for i,(old,target) in enumerate(paths[name]):
                assert sum(1<<c for c in head[:3])==chart[old]
                after,command=step(head,chart[target])
                if after is None:
                    error=dict(kind='EXCLUDED_INPUT',panel=name,position=i,
                        positions=list(command),before_free=i<firstfree[name])
                    break
                word.append(command);head=after
            if error:break
            words[name]=word
        if error is None:
            legal.append(fi);mismatches=[]
            for w in KEEP:
                a,s,e,b,t=WINDOWS[w]
                if words[a][s:e]!=words[b][t:t+e-s]:mismatches.append(w)
            if not mismatches:tied.append(fi)
            error=dict(kind='LEGAL',word_mismatches=mismatches,
                distinct_commands=len(set(c for row in words.values() for c in row)))
            if len(legal)==1:
                (HERE/(case_name+'_candidate.json')).write_text(json.dumps(dict(case_name=case_name,frame=list(head0),chart=chart,words=words),indent=2)+'\n')
        records.append(error)
    return dict(frames=len(records),legal_frames=legal,tied_frames=tied,free_tokens=free,
        first_free=firstfree,records=records,elapsed=time.perf_counter()-begin,
        failure_histogram=dict(Counter((e['panel']+':'+str(e['position'])) for e in records if e['kind']=='EXCLUDED_INPUT')))

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    wp='experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json'
    witness=json.loads((ROOT/wp).read_bytes());chart=witness['chart']
    assert sorted(chart)==sorted(MASKS) and chart[0]==7
    paths=edges(rows)
    for w in KEEP:
        action=witness['actions'][w]
        for a,s,e,b,t in [WINDOWS[w]]:
            for k in range(e-s):
                for x,y in zip(paths[a][s+k],paths[b][t+k]):
                    image=sum(1<<action[c] for c in range(9) if chart[x]>>c&1)
                    assert image==chart[y]
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_bytes())
    cases=dict(actual=dict(chart=chart,full=rows))
    for j,source in enumerate(sources):
        rng=random.Random(765000+j);rename=rng.sample(range(3),3)+rng.sample(range(3,9),6)
        masks=[7]+[MASKS[source['initial_board'].index(c)] for c in range(83)]
        changed=[sum(1<<rename[c] for c in range(9) if mask>>c&1) for mask in masks]
        cases[f'source{j}']=dict(chart=changed,full=source['panels'],
            known_frame=rename,source_seed=source['seed'])
    (HERE/'inputs.json').write_text(json.dumps(cases,indent=2)+'\n')
    results={}
    for name,data in cases.items():
        results[name]=evaluate(data['chart'],data['full'],name)
        if name!='actual':assert FRAMES.index(tuple(data['known_frame'])) in results[name]['tied_frames']
        print(name,{k:results[name][k] for k in ['frames','free_tokens','first_free','elapsed','failure_histogram']},
            'legal',len(results[name]['legal_frames']),'tied',len(results[name]['tied_frames']),flush=True)
    paths=['data/corpus.json',wp,'experiments/moving_triple_blank/sources.json',
        'experiments/saved_triple_physical/PLAN.md','experiments/saved_triple_physical/run.py',
        'experiments/saved_triple_physical/inputs.json']
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
