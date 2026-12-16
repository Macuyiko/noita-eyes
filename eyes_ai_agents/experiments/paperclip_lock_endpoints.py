"""Endpoint sensitivity for the joint W1S/H6 lock exclusion."""
import hashlib
import json
from pathlib import Path
from paperclip_lock import CORPUS, WINDOWS, fit, windows

def main():
    source={k:WINDOWS[k] for k in ('W1S','H6')}
    data=json.loads(CORPUS.read_bytes())['full']
    out={}
    files=[CORPUS,Path(__file__),Path(__file__).with_name('paperclip_lock.py')]
    with Path(__file__).with_suffix('.log').open('w',encoding='utf8') as log:
        for k in source:
            for endpoint in ('first','last'):
                specs=dict(source)
                a,s,b,t,n=source[k]
                delta=int(endpoint=='first')
                specs[k]=(a,s+delta,b,t+delta,n-1)
                name=k+'_'+endpoint
                log.write('\nTEST '+name+'\n')
                result=fit(windows(data,specs),log)
                out[name]=dict(windows=specs,result=result)
                print(name,result['status'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))

if __name__=='__main__':main()
