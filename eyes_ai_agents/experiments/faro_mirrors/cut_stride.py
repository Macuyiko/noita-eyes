"""Minimum origin-zero width for cyclic panel cuts from one stride."""
import json
import random
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from clock_width import ROOT, primitive_words, schedule_costs, width
from panel_cuts import replay
from local_width import sha


def fit(panels,headers):
    results={}
    for w in primitive_words(8):
        matrices=schedule_costs(panels,w,82)
        for label,ranks in [('index',list(range(9))),('header',headers)]:
            best=results.get(label,{}).get('width',83)
            for stride in range(82):
                cuts=[(r-ranks[0])*stride%82 for r in ranks]
                cost=np.maximum.reduce([np.roll(m,-d,axis=1) for m,d in zip(matrices,cuts)])
                if max(cost.min(axis=0).max(),cost.min(axis=1).max())>=best:
                    continue
                val=width(cost)
                if val>=best:
                    continue
                slots=list(map(int,maximum_bipartite_matching(csr_matrix(cost<=val),perm_type='column')))
                replay(panels,w,(cuts,slots),val,82)
                best=val
                results[label]=dict(width=val,word=''.join(map(str,w)),stride=stride,cuts=cuts,
                                    master_slots_in_label_order=slots)
    return results


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    data=json.loads(path.read_text())['full']
    panels=[row[1:] for row in data.values()]
    headers=[row[0] for row in data.values()]
    rng=random.Random(1366)
    labels=[x for x in range(83) if x!=66]
    control=[]
    for row in panels:
        mapping=dict(zip(labels,rng.sample(labels,len(labels))))
        mapping[66]=66
        control.append([mapping[x] for x in row])
    result=dict(actual=fit(panels,headers),control=fit(control,headers),headers=headers,
                corpus_sha256=sha(path),code_sha256=sha(Path(__file__)),coords='raw2:end with raw1 top',
                dependencies={f:sha(Path(__file__).with_name(f)) for f in ['clock_width.py','panel_cuts.py','local_width.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
    print({s:{k:(v['width'],v['stride'],v['word']) for k,v in result[s].items()} for s in ('actual','control')})
