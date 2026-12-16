"""Independent literal permutation actions and source-bound certificates."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';P=list(itertools.permutations(range(6)))[:120];INDEX={p:i for i,p in enumerate(P)}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N98|'+s).encode()).digest()[:8],'big')
def compose(a,b):return tuple(a[j] for j in b)
def inv(p):return tuple(p.index(i) for i in range(6))
def ctype(p):
    unused=set(range(6));lengths=[]
    while unused:
        x=min(unused);cycle=set()
        while x not in cycle:cycle.add(x);x=p[x]
        unused-=cycle;lengths.append(len(cycle))
    return sorted(lengths)
cosets=sorted({tuple(sorted((i,INDEX[compose(P[80],p)]))) for i,p in enumerate(P)})
class_of={v:i for i,c in enumerate(cosets) for v in c}

def audit_rows(rows,result):
    words={'R':[],'L':[]}
    for row in rows:
        words['R'].append([INDEX[compose(inv(P[a]),P[b])] for a,b in zip(row,row[1:])])
        words['L'].append([INDEX[compose(P[b],inv(P[a]))] for a,b in zip(row,row[1:])])
    for law in ['R','L']:
        r=result[law];prefix=set();full=set();first={}
        for i,(row,seq) in enumerate(zip(rows,words[law])):
            for t,v in enumerate(seq,1):
                full.add(v)
                if t<len(row)-10:
                    prefix.add(v)
                    if t>=2 and v not in first:first[v]=dict(panel=i,previous=t-1,current=t,operator=v)
        assert r['operator_streams']==words[law] and r['prefix_support']==sorted(prefix) and r['internal_prefix_support']==sorted(first) and r['full_support']==sorted(full)
        assert r['first31_internal']==list(first.values())[:31]
        assert len({v['operator'] for v in r['first31_internal']})==len(r['first31_internal'])
        for witness in r['first31_internal']:
            i,t=witness['panel'],witness['current'];assert t==witness['previous']+1 and 2<=t<len(rows[i])-10 and words[law][i][t-1]==witness['operator']
        assert r['frozen_suffix_membership']==sum(v in prefix for row,q in zip(rows,words[law]) for t,v in enumerate(q,1) if t>=len(row)-10) and r['suffix_total']==90
    mismatches=[]
    for i,row in enumerate(rows):
        for t in range(2,len(row)-10):
            a,b=ctype(P[row[t-1]]),ctype(P[row[t]])
            if a!=b:mismatches.append(dict(panel=i,previous=t-1,current=t,before=row[t-1],after=row[t],before_type=a,after_type=b));break
    assert mismatches==result['C_cycle_changes']
    quotient=[[class_of[v] for v in row] for row in words['R']]
    assert quotient==result['H2_right_coset_streams'] and result['H2_full_support']==sorted({v for row in quotient for v in row})
    assert result['H2_prefix_support']==sorted({v for row,q in zip(rows,quotient) for t,v in enumerate(q,1) if t<len(row)-10})

def main():
    r=read(OUT/'report.json');pre=read(OUT/'preflight.json')
    for f,h in r['hashes'].items():assert sha(HERE/f)==h
    assert sha(OUT/'preflight.json')==r['preflight_sha256'] and pre['status']=='PASS' and pre['S3_inverse_pairs']==pre['S3_conjugates']==36
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data=read(corpus)['full'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];rows=[data[n] for n in names]
    assert sum(map(len,rows))==r['full_cells']==1036 and (r['body_cells'],r['prefix_body_cells'],r['prefix_internal_pairs'],r['suffix_cells'])==(1027,937,928,90)
    assert r['cosets']==[list(v) for v in cosets] and len(cosets)==60;assert rows[1][0]==80 and compose(P[80],P[80])==P[0]
    assert len(pre['plants'])==12;plant_cells=0
    for plant in pre['plants']:
        law=plant['law'];rng=random.Random(seed(f"{law}|{plant['index']}"));operators=sorted(rng.sample(range(120),26));assert operators==plant['operators'] and digest(operators)==plant['key_sha256']
        for source,actual,truth in zip(rows,plant['rows'],plant['operator_ids']):
            word=[rng.choice(operators) for _ in source[1:]];assert word==truth;state=P[source[0]];expected=[source[0]]
            for v in word:
                op=P[v];state=compose(state,op) if law=='R' else compose(op,state) if law=='L' else compose(inv(op),compose(state,op));expected.append(INDEX[state])
            assert expected==actual;plant_cells+=len(word)
        audit_rows(plant['rows'],plant['result'])
        if law!='C':assert plant['result'][law]['prefix_support']==operators and plant['result'][law]['operator_streams']==plant['operator_ids'] and plant['result'][law]['frozen_suffix_membership']==90
        else:assert not plant['result']['C_cycle_changes']
    audit_rows(rows,r['actual']);fixed={row[0] for row in rows}|{66,5};controls=[]
    for c in r['controls']:
        rng=random.Random(seed(f"control|{c['index']}"));movable=sorted(set(range(83))-fixed);target=list(movable);rng.shuffle(target);mapping=list(range(83))
        for a,b in zip(movable,target):mapping[a]=b
        assert mapping==c['mapping'] and sorted(mapping)==list(range(83)) and all(mapping[v]==v for v in fixed)
        assert c['rows']==[[mapping[v] for v in row] for row in rows];audit_rows(c['rows'],c['result'])
        controls.append(dict(index=c['index'],R_internal=len(c['result']['R']['internal_prefix_support']),L_internal=len(c['result']['L']['internal_prefix_support']),C_changes=len(c['result']['C_cycle_changes']),H2_support=len(c['result']['H2_full_support'])))
    assert len(controls)==16 and r['source_exposed_prediction'] and not r['language_fit'] and not r['solution_claim']
    for damage in ['operator','type','coset']:
        bad=copy.deepcopy(r['actual'])
        if damage=='operator':bad['R']['first31_internal'][0]['operator']=0
        elif damage=='type':bad['C_cycle_changes'][0]['after_type']=bad['C_cycle_changes'][0]['before_type']
        else:bad['H2_right_coset_streams'][0][0]=60
        try:audit_rows(rows,bad)
        except AssertionError:pass
        else:raise AssertionError('damaged real artifact accepted')
    audit=dict(status='PASS',checker_sha256=sha(__file__),report_sha256=sha(OUT/'report.json'),planted_body_cells=plant_cells,known_positive_streams=12,controls=controls,
        actual_R_internal=len(r['actual']['R']['internal_prefix_support']),actual_L_internal=len(r['actual']['L']['internal_prefix_support']),actual_C_changes=len(r['actual']['C_cycle_changes']),
        H2_full_support=len(r['actual']['H2_full_support']),damaged_artifacts_rejected=3,
        scope='Exact exclusions only rank-as-state one-step fixed<=30operator multiplication, or conjugation-preserved cycle type. H2quotient is representation only, not plaintext. Source-exposed/retrospective; same-agent independent implementation.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
