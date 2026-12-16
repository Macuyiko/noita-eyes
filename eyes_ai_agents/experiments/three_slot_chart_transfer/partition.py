import json,subprocess
from run import HERE,CORPUS,CHART,one,physical
from pack import local

def main(extended=False):
    rows=json.loads(CORPUS.read_bytes())['full'];z=json.loads(CHART.read_bytes())['recipe']
    source=json.loads((HERE/'source.json').read_bytes());panels={'plant':source['ct'],**rows}
    jobs=[];tasks=[]
    for name,ct in panels.items():
        if name=='E2' or (extended and name!='W3'):continue
        for k in ([4,5,6] if extended else [4,5]):
            groups=json.loads((HERE/('packing%d.json'%k)).read_bytes())
            for seed in range(24 if extended else 4):
                fields=[len(ct),len(groups),100200+len(tasks),120000 if extended else 20000,*ct]
                for us in groups:fields.extend([len(us),*local(z,us)])
                jobs.append(' '.join(map(str,fields)));tasks.append((name,groups))
    (HERE/'partition_input').write_text('\n'.join(jobs)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/partition_input job && ls job* | xargs -P12 -I@ sh -c "/case/partition < @ > out@" && cat outjob*']
    res=subprocess.run(cmd,text=True,capture_output=True,check=True)
    records={};fits={}
    for line in res.stdout.splitlines():
        seed,energy,*pairs=map(int,line.split());name,groups=tasks[seed-100200]
        records.setdefault(name,[]).append([seed,energy])
        if energy or name in fits:continue
        ct=panels[name];word=[None]*len(ct);labels={};owner=dict(zip(pairs[::2],pairs[1::2]))
        for j,us in enumerate(groups):
            indices=[i for i,c in enumerate(ct) if owner[c]==j]
            w,m=one([ct[i] for i in indices],us,z)
            assert labels.keys().isdisjoint(m);labels.update(m)
            for i,u in zip(indices,w):word[i]=u
        labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(ct)),strict=True))
        deck=[labels[i] for i in range(83)]
        assert physical(z,word,deck)==ct
        fits[name]=dict(word=word,deck=deck,seed=seed)
    assert sum(map(len,records.values()))==len(tasks)
    print({p:min(e for _,e in q) for p,q in records.items()},flush=True)
    (HERE/('W3extended.json' if extended else 'partitions.json')).write_text(json.dumps(dict(fits=fits,records=records),indent=2))
if __name__=='__main__':main()

