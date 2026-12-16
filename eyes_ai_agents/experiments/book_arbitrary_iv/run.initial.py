from pathlib import Path
import collections,csv,hashlib,io,itertools,json,random,sys,time
import numpy as np

P=Path(__file__).resolve().parent;R=P.parent.parent;sys.path.insert(0,str(R))
from experiments.book_passage_prefix.run import normalize
from experiments.source_nine_traces.run import raw_rules
from experiments.formulaic_word_traces.run import first_conflict
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

class Budget(Exception):pass
def backtrack(domains,compatible,limit=10000):
    nodes=0
    def visit(ds,chosen):
        nonlocal nodes
        nodes+=1
        if nodes>limit:raise Budget('NODES')
        if not ds:return chosen
        name=min(ds,key=lambda n:(len(ds[n]),n))
        for x in ds[name]:
            following={};valid=True
            for other,values in ds.items():
                if other==name:continue
                keep=[y for y in values if compatible(name,x,other,y)]
                if not keep:valid=False;break
                following[other]=keep
            if valid:
                found=visit(following,dict(chosen,**{name:x}))
                if found is not None:return found
        return None
    try:
        witness=visit(domains,{})
        return dict(status='RELAXATION_WITNESS' if witness is not None else 'COMPLETE_UNSAT',witness=witness,nodes=nodes)
    except Budget as e:return dict(status='UNKNOWN_'+str(e),witness=None,nodes=nodes)

def solve(pool,raw):
    started=time.monotonic();names=list(raw);lengths={n:len(row) for n,row in raw.items()}
    flat=[];candidates={};source_offsets={}
    for field,text in sorted(pool.items()):
        source_offsets[field]=len(flat);flat.extend(map(ord,text))
    text=np.array(flat,dtype=np.int64);rules={};rulelists={}
    def getrules(a,b):
        key=a+'/'+b
        if key not in rules:
            rr=raw_rules(raw,a,b);rulelists[key]=rr
            rules[key]=np.array(rr,dtype=np.int64).reshape((-1,3))
        return rules[key]
    selfcases={};domains={}
    for n in names:
        candidates[n]=[[field,start] for field,value in sorted(pool.items()) for start in range(max(0,len(value)-lengths[n]+1))]
        cases=[];kept=[];rr=getrules(n,n)
        for i,(field,start) in enumerate(candidates[n]):
            at=source_offsets[field]+start;bad=first_conflict(text,at,at,rr)
            cases.append(None if bad<0 else rulelists[n+'/'+n][bad])
            if bad<0:kept.append(i)
        selfcases[n]=cases;domains[n]=kept
    checks={}
    def compatible(a,ia,b,ib):
        if names.index(a)>names.index(b):a,ia,b,ib=b,ib,a,ia
        key=f'{a}:{ia}/{b}:{ib}'
        if key not in checks:
            if len(checks)>=100000:raise Budget('PAIRS')
            if time.monotonic()-started>=60:raise Budget('TIME')
            fa,sa=candidates[a][ia];fb,sb=candidates[b][ib]
            bad=first_conflict(text,source_offsets[fa]+sa,source_offsets[fb]+sb,getrules(a,b))
            checks[key]=None if bad<0 else rulelists[a+'/'+b][bad]
        return checks[key] is None
    result=backtrack(domains,compatible)
    result.update(candidates=candidates,selfcases=selfcases,domains=domains,checks=checks,seconds=time.monotonic()-started)
    if result['witness'] is not None:
        result['passages']={n:pool[candidates[n][i][0]][candidates[n][i][1]:candidates[n][i][1]+lengths[n]] for n,i in result['witness'].items()}
    return result

def main():
    rng=random.Random(318001)
    # Independently-decked known-key fixture; no common-reset prefix assumption.
    template=json.loads((R/'experiments/source_prefix_tree/result.json').read_text())['calibration']['rows']
    perms=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
    calpool={'plant_'+n:text for n,text in template.items()};calraw={};initials={}
    for n,plain in template.items():
        deck=list(range(83));rng.shuffle(deck);initials[n]=deck[:];out=[]
        for ch in plain:deck=[deck[i] for i in perms[ch]];out.append(deck[0])
        calraw[n]=out
    # Explicit true-assignment predicate checks before search admission.
    for ai,a in enumerate(calraw):
        for b in list(calraw)[ai:]:
            data=np.array(list(map(ord,template[a]+template[b])),dtype=np.int64)
            rr=np.array(raw_rules(calraw,a,b),dtype=np.int64).reshape((-1,3))
            assert first_conflict(data,0,len(template[a]),rr)<0
    calibration=solve(calpool,calraw);assert calibration['status']=='RELAXATION_WITNESS'
    assert raw_rules({'A':[1,0,1,0]},'A','A')==[]
    assert [1,2,2] in raw_rules({'A':[1,0,1,2]},'A','A')
    tiny=[]
    for seed in range(32):
        rr=random.Random(318100+seed);relations={}
        for a,b in itertools.combinations('ABC',2):relations[a,b]={(x,y):bool(rr.randrange(2)) for x in range(3) for y in range(3)}
        def allowed(a,x,b,y):return relations[a,b][x,y] if a<b else relations[b,a][y,x]
        got=backtrack({n:list(range(3)) for n in 'ABC'},allowed)
        expected=any(all(allowed(a,v['ABC'.index(a)],b,v['ABC'.index(b)]) for a,b in itertools.combinations('ABC',2)) for v in itertools.product(range(3),repeat=3))
        assert (got['witness'] is not None)==expected;tiny.append(dict(seed=318100+seed,exists=expected,result=got))
    cp=R/'data/corpus.json';full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036
    sp=R/'experiments/book_source/resources/common.csv';data=sp.read_bytes();reader=csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''));header=next(reader);en=header.index('en');fields={}
    for row in reader:
        if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in fields;fields[row[0]]=row[en]
    assert len(fields)==63 and sha(sp)=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
    controlp=R/'experiments/omission_actual/inputs.json';ci=json.loads(controlp.read_text())
    assert next(x['full'] for x in ci['cases'] if x['name']=='actual')==list(full.values())
    control=dict(zip(full,next(x['full'] for x in ci['cases'] if x['name']=='control')))
    oldp=R/'experiments/book_passage_prefix/result.json';old=json.loads(oldp.read_text())
    deps=[cp,sp,controlp,oldp,P/'PLAN.md',Path(__file__),R/'experiments/book_passage_prefix/run.py',R/'experiments/source_nine_traces/run.py',R/'experiments/formulaic_word_traces/run.py',R/'experiments/source_prefix_tree/result.json',R/'experiments/source_word_traces/result.json']
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in deps},calibration=dict(pool=calpool,raw=calraw,initials=initials,result=calibration,key_sha256=hashlib.sha256(canonical([initials,perms])).hexdigest()),tiny=tiny,cases=[],terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for mode in ['letters','space','printable']:
        pool={field:normalize(text,mode) for field,text in fields.items()};pool_hash=hashlib.sha256(canonical(pool)).hexdigest();assert pool_hash==old['sources'][mode]['pool_sha256']
        for name,data in [('actual',full),('control',control)]:
            raw={n:row[1:] for n,row in data.items()};got=solve(pool,raw)
            result['cases'].append(dict(profile=mode,name=name,pool_sha256=pool_hash,result=got));save()
            print(mode,name,got['status'],'domains',{n:len(v) for n,v in got['domains'].items()},'pairs',len(got['checks']),'nodes',got['nodes'],flush=True)
    result['terminal']=True;save()
if __name__=='__main__':main()
