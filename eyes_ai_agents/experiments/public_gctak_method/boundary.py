"""Own tiny counterexample; no downloaded source is executed/imported."""
import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def replay(key,plain):
    deck=list(range(3));states=[deck[:]];walk=[deck[0]]
    for op in plain:deck=[deck[i] for i in key[op]];states.append(deck[:]);walk.append(deck[0])
    return states,walk
def main():
    # Written explicitly before any computation, not searched against Eyes.
    key=[[1,0,2],[2,1,0]];plain=[0,1,0,1]
    states,walk=replay(key,plain);visible_key=[[1,2,0]];visible_plain=[0]*4
    _,visible_walk=replay(visible_key,visible_plain)
    assert walk==visible_walk==[0,1,2,0,1]
    assert states[0]==[0,1,2] and states[3]==[0,2,1]
    assert plain[0]!=plain[3] and walk[:2]==walk[3:5]==[0,1]
    allstates={tuple(range(3))};todo=[tuple(range(3))]
    while todo:
        state=todo.pop()
        for perm in key:
            new=tuple(state[i] for i in perm)
            if new not in allstates:allstates.add(new);todo.append(new)
    assert len(allstates)==6
    for d in allstates:
        assert len({d[p[0]] for p in key})==2
        for p in key:
            after=tuple(d[i] for i in p);assert after[0]!=d[0]
    cp=ROOT/'data/corpus.json';corpus=json.loads(cp.read_text());assert sum(map(len,corpus['full'].values()))==1036
    r={'key':key,'key_sha256':digest(key),'plaintext':plain,'states':states,'visible_walk':walk,
       'alternative_key':visible_key,'alternative_plaintext':visible_plain,'alternative_walk':visible_walk,
       'reachable_hidden_states':[list(s) for s in sorted(allstates)],'corpus_sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),
       'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'scope':'Own3-card finite demonstration of visible-transition ambiguity in hidden-state ordinary GAK, not a Noita model, new decoder or replication of the external C5 practice vector.'}
    (P/'boundary.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
