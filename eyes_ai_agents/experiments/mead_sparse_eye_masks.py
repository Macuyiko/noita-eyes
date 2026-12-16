"""Leave one ciphertext eye unknown with all 118 proposed input letters fixed."""
from pathlib import Path
import hashlib
import json
import numpy as np
from allomorph_transcribing import passes

here=Path(__file__).resolve().parent
source=here/"mead_class_screen.md"
corpus=here.parent/"data/corpus.json"
graph=here/"mead_partial_action.json"
text=source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
chars=sorted(set(text))
eyes=np.array(json.loads(corpus.read_bytes())["full"]["E4"][1:119])

def masks(txt,row,groups):
    p=np.array([chars.index(c) for c in txt])
    results={}
    for group in groups:
        g=np.array([int(c in group) for c in txt])
        if not passes(p,row,g,83):continue
        domains=[]
        trial=row.copy()
        for i,actual in enumerate(row):
            domain=[]
            for label in range(83):
                trial[i]=label
                if passes(p,trial,g,83):domain.append(label)
            assert actual in domain
            domains.append(domain)
            trial[i]=actual
        results[group]=domains
    return results

results={"target":masks(text,eyes,["an","en"]),
         "rotate17":masks(text[17:]+text[:17],eyes,["an","en"])}
physical=json.loads(graph.read_bytes())
for group,domains in results["target"].items():
    assert domains[-1]==physical[group]["last_domain"]
results["scope"]="E4 raw[1,119), retrospective leave-one-eye-out, exact crib and preselected groupings exposed to every site. Closure domains. Rotate17 fixed groupings, enumerate all 83 labels per admitted grouping."
results["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,graph,Path(__file__),here/"allomorph_transcribing.py")}
Path(__file__).with_suffix(".json").write_text(json.dumps(results))
for name in ("target","rotate17"):
    if results[name]:
        sizes=[len(set().union(*cells)) for cells in zip(*results[name].values())]
        print(name, list(results[name]), "forced", [i+1 for i,n in enumerate(sizes) if n==1],"open",sizes.count(83),"min",min(sizes))
