import gzip
import hashlib
import itertools
import json
from pathlib import Path
import regenerate
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def transport(rows):
    histories={}
    for name,row in rows.items():
        board=[-1]+list(range(83));blank=0;path=[]
        for c in row:
            target=board.index(c);path.append((blank,target));board[blank],board[target]=board[target],board[blank];blank=target
        histories[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(histories[a][s+k],histories[b][t+k])];m=dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m);maps.append(m)
    return maps


def induced(chart,p,n):return {x:chart.index(sum(1<<p[c] for c in range(n) if mask>>c&1)) for x,mask in enumerate(chart)}


def semantic(case,context):
    n=case['n'];masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)];maps=[{int(k):v for k,v in m.items()} for m in case['maps']]
    charts=[case['chart']] if 'chart' in case else ([7]+list(tail) for tail in itertools.permutations(masks[1:]))
    for chart in charts:
        full=induced(chart,case['last'],n)
        if context!=1 and any(full[x]!=y for x,y in maps[1].items()):continue
        if context==0 or any(all(induced(chart,p,n)[x]==y for x,y in maps[0].items()) for p in itertools.permutations(range(n))):return True
    return False


def check_sat(name,record,entry,maps,top,clauses,selectors):
    path=HERE/entry['model_path'];assert sha(path)==entry['model_sha256'];values=json.loads(path.read_text());signed=set(values)
    assert len(values)==top and {abs(v) for v in values}==set(range(1,top+1))
    assert all(any(lit in signed for lit in c) for c in clauses) and all(a in signed for a in entry['assumptions'])
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)];chart=[]
    for x in range(84):
        chosen=[t for t in range(84) if 1+x*84+t in signed];assert len(chosen)==1;chart.append(masks[chosen[0]])
    assert chart[0]==7 and len(set(chart))==84;actions=[]
    for j in range(3):
        p=[]
        for a in range(9):
            chosen=[b for b in range(9) if 1+84*84+84*9+j*81+a*9+b in signed];assert len(chosen)==1;p.append(chosen[0])
        assert sorted(p)==list(range(9));actions.append(p)
    actions.append(record['last']);context=entry['context']
    for j,(m,p) in enumerate(zip(maps,actions)):
        if j==context:continue
        full=induced(chart,p,9);assert all(full[x]==y for x,y in m.items())
    out={'name':name,'case':record['index'],'context':context,'chart':chart,'actions':actions,'model_path':entry['model_path']}
    (HERE/(entry['model_path']+'.witness.json')).write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    r=json.loads((HERE/'result.json').read_text());assert r['complete'] and not r['requires_certificate_investigation']
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h
    tiny=json.loads((ROOT/'experiments/triple_action_cnf/tiny.json').read_text());calibration=json.loads((HERE/'calibration.json').read_text());assert len(tiny)==len(calibration)==320
    contexts=0
    for j,(case,record) in enumerate(zip(tiny,calibration)):
        assert record['fixture']==j;maps=[{int(k):v for k,v in m.items()} for m in case['maps']]
        _,clauses,_,selectors=regenerate.build(case['n'],maps,case['last'],case.get('chart'))
        with Solver(name='m22',bootstrap_with=clauses) as solver:
            for item in record['verdicts']:
                context=item['context'];truth=semantic(case,context);assert truth==item['expected']==item['status']
                assert solver.solve(assumptions=[s if i!=context else -s for i,s in enumerate(selectors)])==truth;contexts+=1
            assert solver.solve(assumptions=[-s for s in selectors])
    old=json.loads((ROOT/'experiments/triple_action_cnf/result.json').read_text());known=json.loads((ROOT/'experiments/triple_action_cnf/supplied.json').read_text());positives=json.loads((HERE/'supplied.json').read_text())
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    for j,s in enumerate(sources):
        maps=transport(s['panels']);p=known[j];top,clauses,counters,selectors=regenerate.build(9,maps,p['actions'][-1])
        assert hashlib.sha256(regenerate.dimacs(top,clauses)).hexdigest()==positives[j]['cnf_sha256']
        for item in positives[j]['checks']:
            values=regenerate.assignment(top,counters,selectors,p['chart'],p['actions'],9,item['context']);signed=set(values)
            assert all(any(lit in signed for lit in c) for c in clauses)
            assert hashlib.sha256(json.dumps(values).encode()).hexdigest()==item['assignment_sha256']
    phases=[];witnesses=[];corecounts={}
    for j,phase in enumerate(r['phases']):
        name=['actual','source_0','source_1'][j];assert phase['name']==name;maps=transport(corpus if j==0 else sources[j-1]['panels'])
        assert maps==[{int(k):v for k,v in m.items()} for m in phase['maps']] and phase['cases']==old['phases'][j]['cases']
        native={};fullsat=False;allsats=[]
        for record in phase['trace']:
            if not record['attempts']:continue
            assert record['last']==phase['cases'][record['index']]
            top,clauses,_,selectors=regenerate.build(9,maps,record['last']);raw=regenerate.dimacs(top,clauses)
            assert hashlib.sha256(raw).hexdigest()==record['cnf_sha256'] and gzip.open(HERE/f"{name}_case{record['index']:03}.cnf.gz",'rb').read()==raw
            assert selectors==record['selectors'];previous=None
            for entry in record['attempts']:
                context=entry['context'];assert entry['assumptions']==[s if i!=context else -s for i,s in enumerate(selectors)]
                if previous is not None:assert entry['stats_before']==previous
                previous=entry['stats_after']
                if entry['status'] in ('SAT','UNSAT'):native[record['index'],context]=entry['status']
                if entry['status']=='SAT':
                    witness=check_sat(name,record,entry,maps,top,clauses,selectors);witnesses.append(witness);allsats.append(context)
                    fullsat|=context==-1
                elif entry['status']=='UNSAT':
                    core=entry['assumption_core'];assert core is not None and set(core)<=set(entry['assumptions'])
                    if name=='actual':
                        key=','.join(str(selectors.index(abs(x)))+('+' if x>0 else '-') for x in sorted(core,key=abs));corecounts[key]=corecounts.get(key,0)+1
        groups={}
        for context in range(4):
            values=[(case,status) for (case,c),status in native.items() if c==context]
            if fullsat or context in allsats:groups[str(context)]='SAT_GEOMETRY'
            elif context==3 and any(status=='UNSAT' for _,status in values):groups[str(context)]='NATIVE_UNSAT_UNCERTIFIED'
            elif len(values)==len(phase['cases']) and all(status=='UNSAT' for _,status in values):groups[str(context)]='NATIVE_UNSAT_UNCERTIFIED'
            else:groups[str(context)]='UNKNOWN_BUDGET'
        assert groups==phase['groups']
        if 3 in allsats:assert not any(status=='UNSAT' for (case,c),status in native.items() if c==3)
        if name=='actual':assert not fullsat
        phases.append({'name':name,'groups':groups,'seconds':phase['seconds']})
    out={'status':'PASS','tiny_context_switches':contexts,'supplied_full_source_contexts':10,'sat_witnesses':len(witnesses),'phases':phases,
         'actual_native_core_histogram':corecounts,'actual_full_four_word_conflict_proven_inclusion_minimal':all(v=='SAT_GEOMETRY' for v in phases[0]['groups'].values()),
         'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),'independent_regenerator_sha256':sha(HERE/'regenerate.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()
