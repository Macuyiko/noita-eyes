"""For a three-copy common word all three pairwise motion traces must exist."""
import hashlib
import itertools
import json
from pathlib import Path
from paperclip_lock_steps import fit,CORPUS

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    sites={'Wa':('W1',32),'Ea':('E2',37),'Wb':('W1',62),'Eb':('E2',72)}
    rows={k:data[a][i:i+25] for k,(a,i) in sites.items()}
    path=Path(__file__);out={}
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        for triple in itertools.combinations(sites,3):
            pairs={a+'_'+b:list(zip(rows[a],rows[b])) for a,b in itertools.combinations(triple,2)}
            name='+'.join(triple)
            log.write('\nTEST '+name+'\n')
            out[name]=fit(pairs,False,log)
            print(name,out[name]['status'],flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,sites=sites,length=25,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('paperclip_lock_steps.py'))}),indent=1))

if __name__=='__main__':main()
