from data import HERE,ROOT,clock,spec,load_corpus
import json,hashlib
def audit(key,words,phases,shuffle):
    inverse=[shuffle.index(i) for i in range(81)];rows=[]
    for w,p in zip(words,phases,strict=True):
        state=key.copy();out=[]
        for t,h in enumerate(w):
            out.append(state[h]);j=81+clock[(p+t)%6];state[h],state[j]=state[j],state[h]
            state[:81]=[state[u] for u in inverse]
        rows.append(out)
    return rows
def main():
    plant=json.loads((HERE/'plant.json').read_text())
    synthetic=audit(plant['key'],plant['words'],plant['phase'],plant['shuffle'])
    def parse(tag):
        rows=[list(map(int,line.split())) for line in (HERE/(tag+'.in')).read_text().splitlines()]
        assert all(len(row)-1==row[0] for row in rows)
        return [row[1:] for row in rows]
    assert synthetic==parse('plant')
    for a,i,b,j,n in spec:assert plant['words'][a][i+1:i+n]==plant['words'][b][j+1:j+n]
    assert all(int(line.split()[1])==1 for line in (HERE/'plant.out').read_text().splitlines())
    corpus=list(load_corpus().values());assert corpus==parse('eyes')
    keys=json.loads((HERE/'keys.json').read_text());summary={}
    for name,key in keys.items():
        begin,m=map(int,name.split('/'));rows=[r[begin:] for r in corpus]
        assert audit(key['active']+key['holds'],key['words'],key['phase'],key['perm'])==rows
        a,i,b,j,n=spec[m]
        failures=[k for k in range(1,n) if key['words'][a][i+k-begin]!=key['words'][b][j+k-begin]]
        assert failures==key['failures'] and len(failures)==[1,0,5][m]
        summary[name]=hashlib.sha256(bytes(key['active']+key['holds']+key['phase']+key['perm'])).hexdigest()
    fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.inc','.json','.out','.in') and p.name not in ('result.json','registration.json')]
    fs.extend([ROOT/'data/corpus.json',HERE.parent/'two_spare_clock/check.cpp',HERE.parent/'stationary_spare_width/ties.py'])
    (HERE/'result.json').write_text(json.dumps(dict(key_hashes=summary,plant_key_sha256=hashlib.sha256(bytes(plant['key']+plant['shuffle']+plant['phase'])).hexdigest(),coordinates='zero-based header-inclusive half-open',input_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs}),indent=2))
if __name__=='__main__':main()
