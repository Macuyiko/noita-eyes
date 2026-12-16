"""Retrospective leave-one-cell-out projection of two uninterrupted paperclip passages."""
import hashlib
import json
from pathlib import Path
from paperclip_lock import CORPUS, WINDOWS, check, fit, windows

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    truth=data['W1'][95]
    data['W1'][95]=None
    pairs=windows(data,{k:WINDOWS[k] for k in ('W1S','H6')})
    left,blank=pairs['W1S'].pop()
    assert blank is None and all(None not in e for es in pairs.values() for e in es)
    active={v for es in pairs.values() for e in es for v in e}|{left}
    free=sorted(set(range(83))-active)
    repeated={x:y for x,y in pairs['W1S']}
    simple=[y for y in range(83) if (repeated[left]==y if left in repeated else y not in repeated.values())]
    cases={}
    physical_allowed=[]
    def extend(y):
        return dict(pairs,W1S=pairs['W1S']+[(left,y)])
    with Path(__file__).with_suffix('.log').open('w',encoding='utf8') as log:
        for y in sorted(active)+free[:1]:
            log.write('\nTEST '+str(y)+'\n')
            w=fit(extend(y),log)
            cases[y]=w
            if 'ranks' in w:
                physical_allowed.append(y)
                if y in free:
                    for alt in free[1:]:
                        r=w['ranks'].copy()
                        r[alt],r[y]=r[y],r[alt]
                        check(extend(alt),r,w['centers'])
                        physical_allowed.append(alt)
            if y%10==0:print(y,w['status'],flush=True)
    unknown=[y for y in range(83) if cases[y if y in active else free[0]]['status']=='UNKNOWN']
    files=[CORPUS,Path(__file__),Path(__file__).with_name('paperclip_lock.py'),Path(__file__).with_name('paperclip_three_distances.py')]
    out=dict(target='W1[95], zero-based header-inclusive',observed=truth,prior_exposure=True,free_labels=free,
             pattern_only=simple,lock_only=sorted(physical_allowed),intersection=sorted(set(simple)&set(physical_allowed)),
             unknown=unknown,cases=cases,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
    print({k:len(out[k]) for k in ('pattern_only','lock_only','intersection','unknown')},flush=True)
if __name__=='__main__':main()
