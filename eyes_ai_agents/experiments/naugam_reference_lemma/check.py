"""Separate one-step transport audit, using positions rather than array updates."""
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def update(p,h,d,s):
    n=len(p);out=[]
    for q in p:
      if q==h:q=(h+d)%n
      elif q==(h+d)%n:q=h
      out.append((q+s)%n)
    return out
def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    # Complete arbitrary labelled five-card decks. This checks the induction's
    # local step, not merely repeats the shared-prefix DFS.
    count=0
    for deck in itertools.permutations(range(5)):
      p=[deck.index(c)for c in range(5)]
      for x,y in itertools.combinations(range(5),2):
       q=p[:];q[x],q[y]=q[y],q[x]
       for c in set(range(5))-{x,y}:
        assert p[c]==q[c]
        for d,s in itertools.product(range(5),repeat=2):
         a=update(p,p[c],d,s);b=update(q,q[c],d,s)
         expected=a[:];expected[x],expected[y]=expected[y],expected[x]
         assert b==expected;count+=1
    # Direct failure of unguarded single-panel reference. A duplicated-nonce
    # group inherits it too, so cardinality must count distinct nonce labels.
    p=list(range(5));actual=update(p,4,2,1);reference=[(q+1)%5 for q in p]
    assert actual[1]==0<2 and reference[1]==2
    counter=dict(parameter=[5,2,1,2],key=list(range(5)),nonce_head=4,
                 nonce_label=4,partner_label=1,body_label=1,
                 panel_head=0,reference_head=2,
                 duplicate_nonce_group_also_fails=True)
    assert sum(x['paths']for x in result['finite'])==204168
    assert result['application']['source_reference_word']==[23,14,1,1,9]
    audit=dict(status='PASS',complete_five_card_one_step_transports=count,
               counterexample=counter,result_sha256=sha(HERE/'result.json'),
               checker_sha256=sha(HERE/'check.py'))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
