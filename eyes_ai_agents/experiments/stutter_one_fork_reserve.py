import hashlib,json
from stutter_one_fork import fit,ROOT
r=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
a=r['E1'][1:50];b=r['W1'][1:50];reserve=r['W4'][1:21]
out={}
for name,probe in [('raw5',[reserve[4]]),('raw9',[reserve[8]]),('all',reserve)]:
    z=fit(a,b,83,41,list(range(len(a)+1)),12,2,probe=probe,minimize_probe=True)
    moved={v for pair in z['setup'] for v in pair}
    out[name]=[z['status'],sum(v in moved for v in probe)]
# Pin every opening label to itself by equating P(x)=x (copy the model and
# add fixed positions using a wrapper around add_inverse).
from unittest.mock import patch
from ortools.sat.python import cp_model
original=cp_model.CpModel.add_inverse
def with_pins(m,p,q):
    ret=original(m,p,q)
    for x in set(reserve):m.add(p[x]==x)
    return ret
with patch.object(cp_model.CpModel,'add_inverse',with_pins):
    z=fit(a,b,83,41,list(range(len(a)+1)),15)
out['fullOpeningPinned']=z
print(out['raw5'],out['raw9'],out['all'],z['status'],len(z.get('errors',[])))
(ROOT/'experiments/stutter_one_fork_reserve.json').write_text(json.dumps(out))
