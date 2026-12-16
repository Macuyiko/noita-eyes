import itertools,json,random
from pathlib import Path
import run,check
HERE=Path(__file__).resolve().parent
def main():
    rng=random.Random(332000);records=[]
    for i in range(32):
        key=[rng.randrange(1,6) for _ in range(2)];support=sorted(rng.sample(range(5),rng.randrange(1,6)))
        plain=[[rng.choice(support) for _ in range(8)] for _ in range(3)]
        raw=[check.decode(p,key,5,True) for p in plain]
        if i%2:raw[0][3]=rng.randrange(5)
        exact=[list(k) for k in itertools.product(range(1,6),repeat=2) if all(all(c in support for c in check.decode(row,k,5)) for row in raw)]
        actual=run.search(raw,5,2,support,1000000,30.)
        independent=check.independent_search(raw,5,2,support)
        assert actual['status']=='COMPLETE' and actual['keys']==exact==independent['keys']
        assert actual['counts']==independent['counts']
        records.append({'raw':raw,'support':support,'keys':exact,'counts':actual['counts']})
    assert run.search([[1,2,3]],5,2,list(range(5)),1,30.)['status']=='UNKNOWN_TRIAL_LIMIT'
    assert not run.search([[1,2,3]],5,2,[],1000,30.)['keys']
    report={'status':'PASS','producer_sha256':run.sha(HERE/'run.py'),'checker_sha256':check.sha(HERE/'check.py'),'tiny_cases':records}
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print('preflight PASS 32 tiny exhaustive cases')
if __name__=='__main__':main()
