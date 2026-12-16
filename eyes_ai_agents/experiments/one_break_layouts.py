"""Layout sensitivity for one different input between differently headed copies."""
import hashlib
import json
from pathlib import Path
import numpy as np
from head_phase_layouts import layouts,make
from one_break_bank import ROOT,solve


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    config=layouts()
    result={}
    for p,n in [('E1',24),('E4',20)]:
        actual=data[p][1:n+1]
        fits=[]
        for gap in config:
            rows=np.array(make(gap))
            loose=solve(actual,rows,1)
            physical=None
            anyfit=None
            header36=None
            if loose['fit']:
                header36=solve(actual,rows,1,free_headers=[36])
                exc='E4' if p=='E4' else 'W1'
                hdr=[data[exc][0]]+[s[0] for k,s in data.items() if k!=exc]
                physical=solve(actual,rows,1,hdr)
                # Fix the mixed pair, leave every other header free to choose a bank.
                peer='W4' if p=='E4' else 'E1'
                fixed=[data[exc][0],data[peer][0]]
                anyfit=solve(actual,rows,1,fixed,[s[0] for k,s in data.items() if k not in (exc,peer)])
            fits.append(dict(gaps=gap,result=loose,all_header_fit=physical,free_header_fit=anyfit,header36=header36))
        result[p]=fits
        print(p,len(fits),sum(r['result']['fit'] is not None for r in fits),sum(bool(r['all_header_fit'] and r['all_header_fit']['fit']) for r in fits),sum(bool(r['free_header_fit'] and r['free_header_fit']['fit']) for r in fits),sum(bool(r['header36'] and r['header36']['fit']) for r in fits),flush=True)
    me=Path(__file__).resolve()
    me.with_suffix('.json').write_text(json.dumps(dict(results=result,coords='mixed ordinary/auxiliary header update; actual headers unconstrained; raw E1[1:25) and E4[1:21); retrospective',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [me,cp,me.with_name('head_phase_layouts.py'),me.with_name('one_break_bank.py')]})))
