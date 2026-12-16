"""Check local recovery from full long cycles of corrupted ranks."""
import json
import random

import numpy as np
from numba import set_num_threads

from run import HERE,sha,setup,cells,steepest,evaluate


def main():
    set_num_threads(12)
    frozen=(HERE/"result.json").read_bytes()
    source=json.loads(frozen)
    tested={}
    for j,(name,fixture) in enumerate(source["fixtures"].items()):
        rows,text=fixture["rows"],fixture["text"]
        truth=source["results"][name]["truth"]
        records,alphabet,events,incidence=setup(rows,text)
        reserve=cells(rows[7:],text[7:])
        created=[]
        for count in (32,48):
            for try_index in range(4):
                seed=114590+1000*j+count*10+try_index
                order=random.Random(seed).sample(range(2,83),count)
                q=truth.copy()
                for a,b in zip(order,order[1:]+order[:1],strict=True):
                    q[a]=truth[b]
                created.append((seed,order,q))
        ranked,traces=steepest(events,incidence,len(alphabet),
                              np.array([q for _,_,q in created],dtype=np.int16))
        output=[]
        for (seed,order,initial),q,trace in zip(created,ranked,traces,strict=True):
            metrics=evaluate(records,reserve,q.tolist(),truth)
            output.append(dict(seed=seed,order=order,initial=initial,initial_score=int(trace[0,2]),
                               steps=[r.tolist() for r in trace[1:] if r[2]],**metrics))
        tested[name]=output
        for n in (32,48):
            choice=[x for x in output if len(x["order"])==n]
            print(name,n,[(a["equal_ranks"],a["reserve"]) for a in choice],flush=True)
    result=dict(original_sha256=sha(frozen),code_sha256=sha((HERE/"cycles.py").read_bytes()),cases=tested)
    (HERE/"cycles.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
