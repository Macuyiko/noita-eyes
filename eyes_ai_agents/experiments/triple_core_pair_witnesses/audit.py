import gzip
import hashlib
import itertools
import json
from pathlib import Path
import regenerate

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PAIRS={'01':[0,1],'13':[1,3],'03':[0,3]}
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
        assert all(m[x]==y for x,y in pairs);maps.append(m)
    return maps


def decode(values,last):
    signed=set(values);masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)];chart=[]
    for x in range(84):
        chosen=[t for t in range(84) if 1+x*84+t in signed];assert len(chosen)==1;chart.append(masks[chosen[0]])
    assert chart[0]==7 and len(set(chart))==84;actions=[]
    for j in range(3):
        p=[]
        for a in range(9):
            chosen=[b for b in range(9) if 1+84*84+84*9+j*81+a*9+b in signed];assert len(chosen)==1;p.append(chosen[0])
        assert sorted(p)==list(range(9));actions.append(p)
    assert sorted(last)==list(range(9));actions.append(last);return chart,actions


def verify_maps(chart,actions,maps,selected):
    for i in selected:
        for x,y in maps[i].items():assert sum(1<<actions[i][c] for c in range(9) if chart[x]>>c&1)==chart[y]


def main():
    result=json.loads((HERE/'result.json').read_text());assert result['complete']
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    olddir=ROOT/'experiments/incremental_triple_words'
    assert sha(HERE/'encoding.py')==sha(olddir/'encoding.py') and sha(HERE/'regenerate.py')==sha(olddir/'regenerate.py')
    prioraudit=json.loads((olddir/'audit.json').read_text());assert prioraudit['status']=='PASS' and prioraudit['tiny_context_switches']==1280
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036;maps=transport(corpus)
    assert maps==[{int(k):v for k,v in m.items()} for m in result['maps']]
    old=json.loads((olddir/'result.json').read_text());known=json.loads((ROOT/'experiments/triple_action_cnf/supplied.json').read_text())
    calibration=json.loads((HERE/'calibration.json').read_text());sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    for j,p in enumerate(known):
        sourcemaps=transport(sources[j]['panels']);top,clauses,counters,selectors=regenerate.build(9,sourcemaps,p['actions'][-1])
        for mask in range(16):
            values=regenerate.assignment(top,counters,selectors,p['chart'],p['actions'],9,-1)
            for i,s in enumerate(selectors):values[s-1]=s if mask>>i&1 else -s
            signed=set(values);assert all(any(lit in signed for lit in c) for c in clauses)
            assert hashlib.sha256(json.dumps(values).encode()).hexdigest()==calibration[j]['all_selector_assignment_sha256'][mask]
    inherited=json.loads((HERE/'inherited03.json').read_text());path=ROOT/inherited['model_path'];assert sha(path)==inherited['model_sha256']
    chart,actions=decode(json.loads(path.read_text()),inherited['last']);verify_maps(chart,actions,maps,PAIRS['03'])
    (HERE/'pair03.witness.json').write_text(json.dumps({'pair':[0,3],'chart':chart,'actions':actions,'source':inherited},indent=2)+'\n')
    witnesses={'03':1,'01':0,'13':0}
    for r in result['terminal'].values():
        assert r['last']==result['cases'][r['index']]
        if r['status']!='SAT':continue
        pair=r['pair'];prefix=f"pair{pair}_case{r['index']:03}";path=HERE/f'{prefix}.model.json';assert sha(path)==r['model_sha256']
        values=json.loads(path.read_text());signed=set(values);top,clauses,_,selectors=regenerate.build(9,maps,r['last']);raw=regenerate.dimacs(top,clauses)
        assert hashlib.sha256(raw).hexdigest()==r['cnf_sha256'] and gzip.open(HERE/f'{prefix}.cnf.gz','rb').read()==raw
        assert len(values)==top and {abs(v) for v in values}==set(range(1,top+1))
        assert r['assumptions']==[s if i in PAIRS[pair] else -s for i,s in enumerate(selectors)]
        assert all(a in signed for a in r['assumptions']) and all(any(lit in signed for lit in c) for c in clauses)
        chart,actions=decode(values,r['last']);verify_maps(chart,actions,maps,PAIRS[pair]);witnesses[pair]+=1
        (HERE/f'{prefix}.witness.json').write_text(json.dumps({'pair':PAIRS[pair],'chart':chart,'actions':actions,'model_sha256':r['model_sha256']},indent=2)+'\n')
    assert all((result['groups'][pair]=='SAT_GEOMETRY')==(witnesses[pair]>0) for pair in ('01','13'))
    corepath=ROOT/'experiments/triple_three_word_core/audit.json';core=json.loads(corepath.read_text())
    certified=core['status']=='PASS' and core['actual_verdict']=='CERTIFIED_THREE_WORD_GEOMETRY_EXCLUSION' and core['word_indices']==[0,1,3]
    allpairs=all(witnesses.values())
    out={'status':'PASS','proper_pair_geometry_witnesses':witnesses,'source_selector_calibrations':32,
         'core_words':[0,1,3],'core_certified':certified,'core_proven_inclusion_minimal':bool(certified and allpairs),
         'not_a_global_minimum_claim':True,'not_a_physical_key':True,'result_sha256':sha(HERE/'result.json'),
         'auditor_sha256':sha(Path(__file__)),'core_audit_sha256':sha(corepath),'independent_regenerator_sha256':sha(HERE/'regenerate.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()
