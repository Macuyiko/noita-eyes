import hashlib,json
from pathlib import Path
from three_cycle_fixed_classes import ROOT,trial

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_text())['full']
    path=Path(__file__);first=path.with_name('three_cycle_fixed_classes.json')
    old=json.loads(first.read_text());out=[]
    for case,tests in zip(old['cases'],old['tests']):
        width=min(int(k) for k,v in tests.items() if v['status']=='False')
        names=list(rows)
        visits=[]
        for name in list(names):
            others=[n for n in names if n!=name]
            verdict=trial([rows[n][:width] for n in others],case,12000)['status']
            visits.append((name,verdict))
            if verdict=='False':names=others
        relaxed=trial([rows[n][:width] for n in names],case,30000,False)
        all_relaxed=trial([r[:width] for r in rows.values()],case,100000,False)
        out.append(dict(width=width,subset=names,relaxed=relaxed,all_relaxed=all_relaxed,visits=visits))
        print(width,names,relaxed['status'],flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,frame='raw[0,width) for named panels; greedy deletion, capped calls retained conservatively.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,first,source,path.with_name('three_cycle_fixed_classes.py'))})))
if __name__=='__main__':main()

