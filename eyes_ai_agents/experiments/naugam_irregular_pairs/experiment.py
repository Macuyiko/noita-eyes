from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/'experiments/naugam_irregular_openings'
sys.path.insert(0,str(OLD))
from run import shapes,plant,perfect
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source():
    data=json.loads((ROOT/'data/corpus.json').read_text())
    actual=[data['full'][k] for k in data['names']]
    s=json.loads((OLD/'plant.json').read_text())
    sig=tuple(s['plant_shape'])
    rows,key,q=plant(dict(shapes())[sig],list(map(len,actual)))
    assert hashlib.sha256(bytes(key)).hexdigest()==s['key_sha256']
    return [('actual',actual,None),('plant',rows,(sig,q,key))]
def prepare():
    for name,rows,_ in source():
        with (HERE/(name+'.in')).open('w') as f:
            for row in rows:print(len(row),*row,file=f)
            for _,h in shapes():print(*(p for p in range(83) if h>>p&1),file=f)
def read_cases(name):
    with (HERE/(name+'.bin')).open('rb') as f:
        for sig,H in shapes():
            heads=[h for h in range(83) if H>>h&1]
            raw=f.read(83*40*11);assert len(raw)==83*40*11
            for j,q in enumerate(heads):
                yield sig,H,q,[int.from_bytes(raw[(c*40+j)*11:(c*40+j+1)*11],'little') for c in range(83)]
        assert not f.read(1)
def collect():
    out={}
    for name,rows,truth in source():
        prior=json.loads((OLD/(name+'.json')).read_text())
        before={tuple(s['shape']):set(s['surviving_second']) for s in prior['results']}
        assert prior['rows_sha256']==hashlib.sha256(bytes(sum(rows,[]))).hexdigest()
        results={};checked=0;added=[];missed=0
        for sig,H,q,domains in read_cases(name):
            if truth and (sig,q)==truth[:2]:
                assert all(domains[c]>>r&1 for r,c in enumerate(truth[2]));checked+=1
            survived=perfect(domains)
            if survived and q not in before[sig]:missed+=1
            if not survived and q in before[sig]:added.append([sig,q,[c for c,d in enumerate(domains) if not d]])
            if survived and q in before[sig]:results.setdefault(sig,[]).append(q)
        assert checked==int(truth is not None)
        out[name]=dict(shapes=len(results),surviving=sum(map(len,results.values())),new_exclusions=added,prior_only=missed,
                       input_sha256=sha(HERE/(name+'.in')),domains_sha256=sha(HERE/(name+'.bin')),plant_validated=bool(checked))
        print(name,len(results),out[name]['surviving'],len(added),missed)
    (HERE/'result.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:collect()
