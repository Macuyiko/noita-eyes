from pathlib import Path
from fractions import Fraction
import collections,hashlib,importlib.util,json,random

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('joined_format_helper',P.parent/'joined_bwt_gate/run.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def score_columns(columns):
    stats=[]
    for last in columns:
        result=m.inspect(last);lengths=sorted(map(len,result['cycles']),reverse=True)
        stats.append(dict(n=len(last),lengths=lengths,deficit=len(last)-lengths[0]))
    values=[Fraction(s['deficit'],s['n']) for s in stats];best=min(values)
    return dict(columns=stats,best=[best.numerator,best.denominator],selected=[i for i,v in enumerate(values) if v==best])

def main():
    priorp=P.parent/'joined_bwt_gate/result.json';prior=json.loads(priorp.read_text())
    for plant in prior['plants']:assert score_columns([plant['last']])['best']==[0,1]
    last,_=m.forward((0,1,0,1,2));near=[0]+[x+1 for x in last]
    assert sorted(map(len,m.inspect(near)['cycles']))==[1,5]
    assert score_columns([near])['best']==[1,6]
    assert score_columns([[0,1]])['best']==[1,2]
    assert score_columns([[0,1],near,prior['plants'][0]['last']])['selected']==[2]
    cp=R/'data/corpus.json';rows=json.loads(cp.read_text())['full'];assert sum(map(len,rows.values()))==1036
    anchors=sorted({row[0] for row in rows.values()}|{66,5});counts=collections.Counter(v for row in rows.values() for v in row)
    free=[v for v in range(83) if v not in anchors];classes=collections.defaultdict(list)
    for v in free:classes[counts[v]].append(v)
    columns=[m.assemble(rows,record['order'],record['h'])[0] for record in prior['actual']]
    actual=score_columns(columns);assert actual['best']==[1,1027]
    deps=[cp,P/'PLAN.md',Path(__file__),P.parent/'joined_bwt_gate/run.py',priorp]
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in deps},anchors=anchors,
                calibration=dict(near=near,near_score=[1,6],invalid_score=[1,2]),actual=actual,ensembles={})
    for name,seedbase,groups in [('A',316000,[free]),('B',317000,[classes[k] for k in sorted(classes)])]:
        controls=[]
        for i in range(1024):
            rng=random.Random(seedbase+i);q=list(range(83))
            for group in groups:
                values=group[:];rng.shuffle(values)
                for x,y in zip(group,values):q[x]=y
            changed=[[q[v] for v in column] for column in columns]
            score=score_columns(changed);controls.append(dict(seed=seedbase+i,rename=q,result=score))
        values=[Fraction(*c['result']['best']) for c in controls];target=Fraction(*actual['best'])
        counts_rank=dict(better=sum(x<target for x in values),tie=sum(x==target for x in values),worse=sum(x>target for x in values))
        result['ensembles'][name]=dict(controls=controls,rank=counts_rank,unique_permutations=len({tuple(c['rename']) for c in controls}))
        print(name,counts_rank,'unique',result['ensembles'][name]['unique_permutations'],flush=True)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
