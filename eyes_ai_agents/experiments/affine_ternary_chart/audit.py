"""Independent arithmetic/source/witness/phase audit; no producer or ORTools import."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
spec=importlib.util.spec_from_file_location('independent_n676',ROOT/'experiments/affine_joint_chart/audit.py')
X=importlib.util.module_from_spec(spec);spec.loader.exec_module(X)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))

def arithmetic_check():
    plus,mul,minus=X.arithmetic(9);scalar=0;dot=0;determinants=0
    for a,b in itertools.product(range(9),repeat=2):
        ar,ai=a%3,a//3;br,bi=b%3,b//3
        assert ((ar*br-ai*bi)%3)+3*((ar*bi+ai*br)%3)==mul(a,b)
        scalar+=1
    # Validate the actual signed polynomial formulas and carry range, not only
    # abstract field identities. Production ternary products are integer 0..4.
    for a,x,b,y,t in itertools.product(range(9),repeat=5):
        ar,ai=a%3,a//3;xr,xi=x%3,x//3;br,bi=b%3,b//3;yr,yi=y%3,y//3
        real=ar*xr-ai*xi+br*yr-bi*yi+t%3
        imag=ar*xi+ai*xr+br*yi+bi*yr+t//3
        value=plus(plus(mul(a,x),mul(b,y)),t)
        assert (real%3)+3*(imag%3)==value
        assert (real-value%3)%3==0 and (imag-value//3)%3==0
        assert -10<=(real-value%3)//3<=10 and -10<=(imag-value//3)//3<=10
        dot+=1
    for a,b,c,d in itertools.product(range(9),repeat=4):
        ar,ai=a%3,a//3;br,bi=b%3,b//3;cr,ci=c%3,c//3;dr,di=d%3,d//3
        real=ar*dr-ai*di-br*cr+bi*ci;imag=ar*di+ai*dr-br*ci-bi*cr
        value=minus(mul(a,d),mul(b,c))
        assert (real%3)+3*(imag%3)==value
        assert bool(real%3+imag%3)==bool(value)
        assert -10<=(real-value%3)//3<=10 and -10<=(imag-value//3)//3<=10
        determinants+=1
    return dict(scalar_products=scalar,affine_scalar_sums=dot,determinants=determinants)

def result_check(direct,q,result,name):
    assert result['input_sha256']==X.digest(direct)
    assert (result['field'],result['seed'],result['hints'])==(q,681,0)
    assert result['workers']==(16 if q==9 else 1)
    assert result['branching']=='PARTIAL_FIXED_SEARCH'
    active=sorted({x for m in direct for pair in m.items() for x in pair})
    gauge,components=X.structure(direct,q*q+2);fixed={x for x,y in direct[3].items() if x==y}
    pairs=[list(pair) for pair in itertools.combinations(range(q*q+2),2) if len(fixed-set(pair))<=q and all((x in pair)==(y in pair) for m in direct for x,y in m.items())]
    profile=result['profile']
    assert (profile['active'],profile['gauge'],profile['component_sizes'],profile['exceptional_pairs'])==(active,list(gauge),sorted(map(len,components),reverse=True),pairs)
    log=(HERE/(name+'.log')).read_text(encoding='utf-8');assert sha(HERE/(name+'.log'))==result['log_sha256']
    assert 'search_branching: PARTIAL_FIXED_SEARCH' in log
    assert f'num_workers: {result["workers"]}' in log and 'random_seed: 681' in log
    phase=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',log)
    assert result['search_start_seconds']==(float(phase[1]) if phase else None)
    if phase:assert int(phase[2])==result['workers']
    presolved=re.search(r'Presolved satisfaction model.*?#Variables:\s*([0-9\x27]+)',log,re.S)
    assert result['presolved_variables']==(int(presolved[1].replace("'",'')) if presolved else None)
    for field in ['branches','conflicts']:
        matches=re.findall(r'(?m)^'+field+r':\s*([0-9]+)',log)
        assert matches and int(matches[-1])==result[field]
    assert re.findall(r'(?m)^status:\s*(\w+)',log)[-1]==result['status']
    if 'chart' in result:
        chart=result['chart'];matrices=result['matrices'];swaps=result['swaps']
        X.replay(direct,q,chart,matrices,swaps)
        assert X.digest([chart,matrices,swaps])==result['witness_sha256']
        assert [chart[i] for i in gauge]==[0,q,1]
        extras=sorted(i for i,value in enumerate(chart) if value>=q*q)
        assert extras==result['extras'] and extras in pairs
        assert [chart[x] for x in extras]==[q*q,q*q+1]
        expected=[chart[i] if i in active else None for i in range(q*q+2)]
        for tag,label in enumerate(extras):
            if expected[label] is None:expected[label]=q*q+tag
        rest=sorted(set(range(q*q))-{p for p in expected if p is not None})
        for label,value in zip([i for i,p in enumerate(expected) if p is None],rest):expected[label]=value
        assert expected==chart
        a,b,c,d,t,u=matrices[3]
        assert (a,c,t,u,swaps[3])==(1,0,0,0,0)
        assert (d,b) in (X.field_gauges() if q==9 else {(1,1),(1,2)})
    else:assert result['status'] not in ['OPTIMAL','FEASIBLE']

def main():
    receipt=read('result.json')
    for name,digest in receipt['hashes'].items():assert sha(ROOT/name)==digest,name
    numerical=arithmetic_check();tiny=read('preflight.json');assert len(tiny)==8;total=0
    for i,c in enumerate(tiny):
        assert c['source']['seed']==681100+i
        direct=X.source_check(c['source']);count=X.chart_oracle(direct)
        assert count==c['valid_gauge_charts'] and c['enumerated_charts']==720
        result_check(direct,3,c['result'],f'tiny{i}')
        assert ('chart' in c['result'])==bool(count) and c['result']['status']!='UNKNOWN';total+=720
    source=read('source.json');assert source['seed']==681000
    direct=X.source_check(source);normal=X.normalized(source,direct)
    assert normal==read('normalized_source.json')
    pinned=read('pinned.json');result_check(direct,9,pinned,'source_pinned')
    assert pinned['fixed_chart_sha256']==X.digest(normal) and pinned['budget']==10
    # Only active coordinates are pinned; unused labels are deterministically filled.
    if 'chart' in pinned:assert all(pinned['chart'][i]==normal[i] for i in pinned['profile']['active'])
    blind=read('source_fit.json') if 'chart' in pinned else None
    if blind is not None:
        result_check(direct,9,blind,'source');assert blind['fixed_chart_sha256'] is None and blind['budget']==600
    gate=blind is not None and 'chart' in blind
    assert receipt['source_gate']==gate and receipt['target_admitted']==gate
    target=None
    if gate:
        target=read('target.json');rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
        assert sum(map(len,rows.values()))==1036
        actual=[]
        for a,u,b,v,length in X.WINDOWS:
            pairs=list(zip(rows[a][u+1:u+length],rows[b][v+1:v+length]));op=dict(pairs)
            assert all(op[x]==y for x,y in pairs) and len(op)==len(set(op.values()));actual.append(op)
        result_check(actual,9,target,'target');assert target['fixed_chart_sha256'] is None and target['budget']==600
    else:assert not (HERE/'target.json').exists() and not (HERE/'target.log').exists()
    result=dict(status='PASS',tiny_oracle_charts=total,arithmetic=numerical,source_gate=gate,target_admitted=target is not None,
                blind_source_status=blind['status'] if blind else None,target_status=target['status'] if target else None,
                result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'),helper_sha256=sha(Path(X.__file__)))
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
