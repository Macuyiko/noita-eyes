"""Check the two smallest unresolved origins and a sample from the largest."""
import hashlib
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
from pathlib import Path
import stutter_word_branches as branch
import stutter_word_refits as refit

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_all_start_census.json'
PHASES=HERE/'stutter_start_phases.json'


def screen(job):
    start,words,control=job
    branch.START=start
    result=branch.screen((words,control))
    return start,result


def resolve(job):
    start,word,tasks=job
    refit.START=start
    return start,refit.resolve((word,tasks))


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    closed={1}|{r['start'] for r in json.loads(PHASES.read_bytes())['records'] if r['status']=='NO' and not r['control']}
    order=sorted((n,s) for s,n in enumerate(data['counts']) if s not in closed and n)
    chosen=[order[0][1],order[1][1],order[-1][1]]
    jobs=[];final={}
    for s in chosen:
        ints=data['words'][s]
        if s==chosen[-1]:ints=[ints[i*len(ints)//256] for i in range(256)]
        words=[format(w,'024b') for w in ints]
        final[s]={w:{} for w in words}
        jobs.extend((s,words[i::5],c) for i in range(5) for c in (False,True))
    with ProcessPoolExecutor(max_workers=15) as pool:rs=list(pool.map(screen,jobs))
    for s,r in rs:
        mode='displaced' if r['control'] else 'actual'
        for w,ds in r['records']:
            cell=final[s][w]
            if ds[0]!='UNKNOWN':
                assert cell.get('short',ds[0])==ds[0]
                cell['short']=ds[0]
            cell[mode]='NO' if ds[0]=='NO' else ds[1]
    more=[]
    for s,table in final.items():
        for w,cell in table.items():
            cell.setdefault('short','UNKNOWN')
            if cell['short']=='NO':
                assert 'YES' not in cell.values()
                cell.update(actual='NO',displaced='NO')
            tasks=[k for k,v in cell.items() if v=='UNKNOWN']
            if tasks:more.append((s,w,tasks))
    with ProcessPoolExecutor(max_workers=12) as pool:checked=list(pool.map(resolve,more))
    for s,(w,row) in checked:
        for k,r in row.items():final[s][w][k]=r['status']
        if final[s][w]['short']=='NO':
            assert 'YES' not in final[s][w].values()
            final[s][w].update(actual='NO',displaced='NO')
    counts={s:{k:dict(Counter(cell[k] for cell in table.values())) for k in ('short','actual','displaced')} for s,table in final.items()}
    print(counts)
    paths=[Path(__file__),PRIOR,PHASES,HERE/'stutter_word_branches.py',HERE/'stutter_word_refits.py',HERE/'stutter_card18_joint.py',HERE.parent/'data/corpus.json']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(counts=counts,starts=chosen,records=rs,rechecks=checked,coords='raw1:26 all nine with N1734 fork; same caps and matched continuation control as N1736; all target data previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),separators=(',',':')))
