from pathlib import Path
import hashlib,importlib.util,json,time

P=Path(__file__).resolve().parent;R=P.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    hp=R/'experiments/source_nine_traces/run.py'
    spec=importlib.util.spec_from_file_location('nine_source_helper',hp)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    old=json.loads((R/'experiments/source_nine_traces/result.json').read_text())['calibration']
    source=json.loads((R/'experiments/source_prefix_tree/result.json').read_text())['calibration']['source']
    positive=m.search(source,old['raw'],[old['p']],old['qprefixes'])
    assert not positive['limited'] and any(x['starts']==old['truth'] for x in positive['survivors'])
    assert m.raw_rules({'A':[1,0,1,0]},'A','A')==[]
    bad=m.raw_rules({'A':[1,0,1,2]},'A','A');assert [1,2,2] in bad
    assert 'aaaa'[1:3]=='aaaa'[2:4]
    priorp=P.parent/'result.json';prior=json.loads(priorp.read_text())
    assert prior['terminal'] and prior['sources']['holmes']['status']=='COMPLETE'
    triples=prior['sources']['holmes']['result']['survivors'];assert len(triples)==12
    qp=R/'experiments/formulaic_source/result.json';qprior=json.loads(qp.read_text())
    qprefixes=[x['prefix'] for x in qprior['sources']['holmes']['result']['q_complete']];assert len(qprefixes)==41
    textp=R/'experiments/formulaic_source/holmes.normalized.txt';text=textp.read_text()
    cp=R/'data/corpus.json';full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036
    raw={n:row[1:] for n,row in full.items()}
    paths=[P/'PLAN.md',Path(__file__),hp,priorp,qp,textp,cp,R/'experiments/source_nine_traces/result.json',R/'experiments/source_prefix_tree/result.json']
    hashes={str(p.relative_to(R)):sha(p) for p in paths}
    started=time.monotonic();actual=m.search(text,raw,triples,qprefixes)
    result=dict(hashes=hashes,calibration=positive,actual=actual,seconds=time.monotonic()-started)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('cases',len(actual['cases']),'checks',len(actual['checks']),'nodes',actual['nodes'],
          'survivors',len(actual['survivors']),'limited',actual['limited'],flush=True)
if __name__=='__main__':main()
