from run import *
def main():
    key=json.loads(KEY.read_bytes());rows=json.loads(CORPUS.read_bytes())['full'];z=key['recipe']
    result=json.loads((HERE/'result.json').read_bytes())
    assert len(result['fixed'])==65
    for trio,certificates in result['squares'].items():
        a,b,c=trio.split('-')
        for cert in certificates:
            x=cert['start'];y,end1=cert['ab'];q,end2=cert['ba']
            assert end1!=end2 and {x,y,q,end1,end2}<=set(result['fixed'])
            for p,r,l,s,t in [(a,b,cert['labels'][0],x,y),(a,c,cert['labels'][1],y,end1),(a,c,cert['labels'][2],x,q),(a,b,cert['labels'][3],q,end2)]:
                assert l in rows[p] and l in rows[r]
                assert key['panels'][p]['deck'][s]==l and key['panels'][r]['deck'][t]==l
    all_rows=[list(map(int,l.split())) for l in (HERE/'all.out').read_text().splitlines()]
    assert sorted(r[0] for r in all_rows)==list(range(54452))
    assert all(ok==(j>=54448) and not stop and nodes==1 for j,ok,stop,nodes in all_rows)
    lim=json.loads((HERE/'limits.json').read_bytes())
    assert not any(r['unresolved'] for r in lim['rounds'])
    trials=json.loads((HERE/'prelude.json').read_bytes())
    assert all(r['SAT']==r['UNKNOWN']==0 and r['cases']==1764 for p,r in trials.items() if p!='plant')
    assert trials['plant']['SAT']==24
    paths=[KEY,CORPUS]+[HERE/f for f in ['run.py','result.json','distance.py','distance.json','affine.cpp','affine.py','affine.json','domains.cpp','limits.py','limits.json','prelude.py','prelude.json','all.out','recover.cpp','recover.py','max_witnesses.json','audit.py']]
    (HERE/'audit.json').write_text(json.dumps(dict(certificate=result['squares']['E2-E1-W1'][0],
             maximum_prefixes=lim['maximum'],hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
if __name__=='__main__':main()
