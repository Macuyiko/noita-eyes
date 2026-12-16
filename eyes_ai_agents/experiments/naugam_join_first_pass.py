"""Join first-pass origin clauses with the archived all-pair shared-prefix projection."""
import json
import tempfile
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from concurrent.futures import ThreadPoolExecutor
from pysat.solvers import Cadical195
import numpy as np
from naugam_first_pass_origin import model, vid
import sys
here=Path(__file__).parent
sys.path.insert(0,str(here/"naugam_two_card_tree"))
import run as native

if __name__=="__main__":
    files=[here.parent/'data/corpus.json',here/'naugam_two_card_tree/actual1.json',here/'naugam_first_pass_origin.py',Path(__file__),here/'naugam_two_card_tree/project.c']
    rows=[row[1:] for row in json.loads(files[0].read_bytes())['full'].values()]
    record=json.loads(files[1].read_bytes())
    native.HERE=Path(tempfile.gettempdir())/'eyes_n2006_pair'
    lib=native.lib();tree=native.tree(rows,(83,33,8,41));m=lib.maps_new(83,33,8,41)
    pairs=list(combinations(range(83),2))
    try:
        with ThreadPoolExecutor(12) as pool:
            bits=b''.join(pool.map(lambda p:native.native(lib,tree,m,*p)[1],pairs))
    finally:lib.maps_free(m)
    assert sha256(bits).hexdigest()==record['relations_sha256']
    mats=np.unpackbits(np.frombuffer(bits,np.uint8),bitorder='little').reshape(len(pairs),-1)[:,:83*83].reshape(-1,83,83)
    base,rules=model(rows)
    ds=[np.array([i for i in range(83) if mask>>i&1]) for mask in record['single']]
    results={}
    with Cadical195(bootstrap_with=base+rules) as solver:
        for c,mask in enumerate(record['single']):
            for i in range(83):
                if not mask>>i&1:solver.add_clause([-vid(c,i)])
        for (a,b),mat in zip(pairs,mats):
            for x in ds[a]:
                bad=ds[b][(mat[x,ds[b]]==0)&(ds[b]!=x)]
                for y in bad:solver.add_clause([-vid(a,int(x)),-vid(b,int(y))])
        for card in (None,49,54,75):
            solver.conf_budget(60000)
            ok=solver.solve_limited(assumptions=[] if card is None else [vid(60,18),vid(card,68)])
            deck=None
            if ok:
                vs=set(solver.get_model());deck=[next(c for c in range(83) if vid(c,x) in vs) for x in range(83)]
                assert all(mat[deck.index(a),deck.index(b)] for (a,b),mat in zip(pairs,mats))
                assert all(any(v in vs if v>0 else -v not in vs for v in cl) for cl in rules)
            results[str(card)]=dict(status=ok,deck=deck)
            print(card,ok,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,budget=60000,coordinates="All nine raw1 bodies, previously exposed, only pair and first-pass necessary constraints.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
