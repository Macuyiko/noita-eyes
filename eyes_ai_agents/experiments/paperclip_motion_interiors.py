"""Check which subsets of the four interior alignments need the new motion restrictions."""
import hashlib
import itertools
import json
from pathlib import Path
from paperclip_lock_steps import fit,windows,CORPUS,SHORT

def main():
    e=windows(json.loads(CORPUS.read_bytes())['full'],SHORT)
    out={}
    p=Path(__file__)
    with p.with_suffix('.log').open('w',encoding='utf8') as log:
        for size in (2,3):
            for keys in itertools.combinations(e,size):
                k='+'.join(keys)
                log.write('\nTEST '+k+'\n')
                out[k]=fit({k:e[k] for k in keys},False,log)
                print(k,out[k]['status'],flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,windows=SHORT,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('paperclip_lock_steps.py'),p.with_name('paperclip_lock.py'))}),indent=1))

if __name__=='__main__':main()
