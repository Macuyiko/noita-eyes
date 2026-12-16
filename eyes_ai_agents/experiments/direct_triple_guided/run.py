"""Fresh-source gate for a frozen native guided chart-swap heuristic."""
import concurrent.futures,ctypes as C,hashlib,importlib.util,itertools,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
TRIPLES=list(itertools.combinations(range(9),3));MASKS=[sum(1<<x for x in t)for t in TRIPLES]
class Dataset(C.Structure):
    _fields_=[('panels',C.c_int),('lens',C.c_int*9),('cells',C.c_int),('ct',C.c_int*1036),('ties',C.c_int),('a',C.c_int*256),('b',C.c_int*256),('cap',C.c_int),('flog',C.c_double*1037)]
class Score(C.Structure):
    _fields_=[('energy',C.c_double)]+[(n,C.c_int)for n in ['tail','hamming','support','illegal']]+[('hist',C.c_int*512),('heads',C.c_int*1036),('states',(C.c_uint8*9)*1036),('violated',C.c_int*256),('nviol',C.c_int),('top',C.c_uint8*512),('topheads',C.c_int*83),('ntop',C.c_int),('outside',C.c_int*1036),('nout',C.c_int)]
class Result(C.Structure):
    _fields_=[('key',C.c_int*84),('energy',C.c_double),('initial_energy',C.c_double)]+[(n,C.c_int)for n in ['tail','hamming','support','illegal','valid','timed_out']]+[(n,C.c_uint64)for n in ['proposals','accepted','first_valid','seed','elapsed_ms']]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def library():
    lib=C.CDLL(str(HERE/'search.dll'));lib.score.argtypes=[C.POINTER(Dataset),C.POINTER(C.c_int),C.POINTER(Score)];lib.score.restype=None
    lib.search.argtypes=[C.POINTER(Dataset),C.c_uint64,C.c_uint64,C.c_int,C.POINTER(Result)];lib.search.restype=None;lib.now_ms.restype=C.c_uint64
    return lib
def dataset(rows,ties):
    d=Dataset();d.panels=len(rows);d.cap=41;offsets={};flat=[]
    for p,(n,row)in enumerate(rows.items()):d.lens[p]=len(row);offsets[n]=len(flat);flat.extend(row)
    d.cells=len(flat);assert d.cells<=1036
    for i,c in enumerate(flat):d.ct[i]=c
    d.ties=len(ties);assert d.ties<=256
    for t,(a,i,b,j,label)in enumerate(ties):d.a[t]=offsets[a]+i;d.b[t]=offsets[b]+j
    for i in range(1,1037):d.flog[i]=i*math.log(i)
    return d
def literal_score(rows,ties,key,cap=41):
    heads=[];states=[];indices={};hist=[0]*512
    for name,row in rows.items():
        deck=list(range(9))
        for i,c in enumerate(row):
            states.append(deck.copy());indices[name,i]=len(heads)
            chosen=[j for j in range(9)if key[c]>>deck[j]&1];h=sum(1<<j for j in chosen);assert h.bit_count()==3
            heads.append(h);hist[h]+=1;deck=[deck[j]for j in chosen]+[deck[j]for j in range(9)if j not in chosen]
    hamming=sum((heads[indices[a,i]]^heads[indices[b,j]]).bit_count()for a,i,b,j,label in ties)
    top=sorted([m for m in MASKS[1:]if hist[m]],key=lambda m:(-hist[m],TRIPLES[MASKS.index(m)]))[:cap]
    tail=len(heads)-sum(hist[m]for m in top);illegal=hist[7];support=sum(hist[m]>0 for m in MASKS[1:])
    flog=lambda x:x*math.log(x)if x else 0
    energy=8*hamming+2*tail+flog(len(heads))-sum(flog(f)for f in hist)+64*illegal
    return dict(energy=energy,tail=tail,hamming=hamming,support=support,illegal=illegal,heads=heads,states=states,hist=hist,topheads=top)
def native_score(lib,d,key):
    score=Score();lib.score(C.byref(d),(C.c_int*84)(*key),C.byref(score));return score
def validate(lib,sources,base):
    rng=random.Random(823999);datasets=[];records=[]
    for src in sources:
        rows={n:r[:src['cuts'][n]]for n,r in src['rows'].items()};ties=base.training_ties(rows,src['external']);datasets.append((rows,ties,dataset(rows,ties)))
    for case in range(256):
        index=case%2;rows,ties,d=datasets[index]
        key=[sum(1<<a for a in t)for t in sources[index]['key']]if case<2 else rng.sample(MASKS,84)
        expected=literal_score(rows,ties,key);actual=native_score(lib,d,key)
        assert abs(expected['energy']-actual.energy)<1e-8
        for k in ['tail','hamming','support','illegal']:assert expected[k]==getattr(actual,k)
        assert expected['heads']==list(actual.heads)[:d.cells];assert expected['states']==[list(r)for r in actual.states[:d.cells]]
        assert expected['hist']==list(actual.hist);assert expected['topheads']==list(actual.topheads)[:actual.ntop]
        records.append(dict(case=case,source=index,key=key,key_sha256=digest(key),energy=actual.energy,tail=actual.tail,hamming=actual.hamming,support=actual.support,illegal=actual.illegal,heads_sha256=digest(expected['heads']),states_sha256=digest(expected['states'])))
    (HERE/'validation.json').write_text(json.dumps(records,indent=2)+'\n');print('NATIVE EVALUATOR PASS 256 charts',flush=True)
def fit(name,rows,external,seedbase,base,lib):
    ties=base.training_ties(rows,external);d=dataset(rows,ties);deadline=lib.now_ms()+60000;start=time.monotonic();restarts={}
    def run(index):
        result=Result();lib.search(C.byref(d),seedbase+index,deadline,200000,C.byref(result))
        record={n:getattr(result,n)for n,_ in Result._fields_ if n!='key'};record['key_masks']=list(result.key);record['restart']=index
        return record
    with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
        tasks={pool.submit(run,i):i for i in range(8)}
        while tasks:
            done,_=concurrent.futures.wait(tasks,timeout=20,return_when=concurrent.futures.FIRST_COMPLETED)
            if not done:print(name,'still searching',len(tasks),'restarts',round(time.monotonic()-start,1),'s',flush=True)
            for task in done:
                rec=task.result();tasks.pop(task);restarts[rec['restart']]=rec;print(name,rec['restart'],'valid',rec['valid'],'E',round(rec['energy'],3),'ties',rec['hamming'],'heads',rec['support'],'proposals',rec['proposals'],flush=True)
    ordered=[restarts[i]for i in range(8)];valid=[r for r in ordered if r['valid']];selected=valid[0]if valid else None
    report=dict(name=name,cells=d.cells,ties=len(ties),workers=8,deadline_seconds=60,max_proposals=200000,seedbase=seedbase,restarts=ordered,selected_restart=selected['restart']if selected else None,seconds=time.monotonic()-start,training_sha256=digest(rows),ties_sha256=digest(ties))
    if selected:
        key=[TRIPLES[MASKS.index(m)]for m in selected['key_masks']];decoded={n:base.P.decrypt(r,key)[0]for n,r in rows.items()}
        report['call']=dict(pinned=False,key=key,decoded=decoded)
    (HERE/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n');return report
def main():
    start=time.monotonic();base=module('word_ties',ROOT/'experiments/direct_triple_word_ties/run.py');full=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
    sources=[base.source(full,823000+i,not bool(i))for i in range(2)];(HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    lib=library();validate(lib,sources,base);fits=[];gate=True
    for i,src in enumerate(sources):
        train={n:r[:src['cuts'][n]]for n,r in src['rows'].items()};rec=fit('source'+str(i),train,src['external'],823100+100*i,base,lib)
        recovery=base.base.recovery(src,dict(calls=[rec['call']]))if 'call'in rec else dict(passed=False,reason='no valid training key')
        fits.append(dict(fit=rec,recovery=recovery));print('SOURCE GATE',i,recovery['passed'],flush=True)
        if not recovery['passed']:gate=False;break
    actual={}
    if gate:
        for i,external in enumerate([True,False]):
            rows={n:r[int(external):]for n,r in full.items()};train={n:r[:4*len(r)//5]for n,r in rows.items()};actual[str(int(external))]=fit('actual'+str(int(external)),train,external,823300+100*i,base,lib)
    dependencies=[ROOT/'data/corpus.json',ROOT/'experiments/direct_triple_word_ties/run.py',ROOT/'experiments/direct_triple_unknown/run.py',ROOT/'experiments/direct_triple_charts/prototype.py']
    paths=dependencies+[HERE/n for n in ['PLAN.md','run.py','search.c','search.dll','sources.json','validation.json']]
    result=dict(gate=gate,sources=fits,actual=actual,seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths},compiler='zig 0.16.0; zig cc -O3 -shared -o search.dll search.c',coordinates='zero-based/header-inclusive/half-open raw policy; training rows are encrypted payload coordinates')
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE gate',gate,round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
