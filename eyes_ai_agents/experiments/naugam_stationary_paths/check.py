import json,hashlib,subprocess
from run import HERE,ROOT,base,IMAGE
records=json.loads((HERE/'groups.json').read_text())
data=json.loads((ROOT/'data/corpus.json').read_text())['full']
subprocess.run(base+['g++',IMAGE,'-std=c++17','-O3','reverse.cpp','-o','reverse'],check=True)
for mode in ('ordinary','external'):
    rows=[r[int(mode=='external'):] for r in data.values()]
    text='83 9\n'+''.join(' '.join(map(str,[len(r)]+r))+'\n' for r in rows)
    proc=subprocess.run(base+['/out/reverse',IMAGE],input=text,text=True,capture_output=True,check=True,timeout=150)
    got={tuple(map(int,l.split())) for l in proc.stdout.splitlines()}
    assert got=={tuple(sorted(g)) for g in records['groups'][mode]}
    pack=json.loads((HERE/'packing.json').read_text())[mode]
    for name,cert in pack['supports'].items():
        x,y=map(int,name.split(','))
        w=cert['weights'];den=cert['denom']
        assert min(w)>=0 and sum(w)//den==cert['bound']
        for g in got:
            assert sum(w[c] for c in g)>=den*([x,y][len(g)-3])
    print(mode,'all subsets and integer inequalities verified',flush=True)
files=['paths.cpp','reverse.cpp','run.py','groups.json','packing.py','packing.json','check.py']
(HERE/'audit.json').write_text(json.dumps({f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files},indent=2))
