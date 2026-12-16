from experiment import *
from collections import Counter
def main():
    o=json.loads((HERE/'opening.json').read_text())
    assert o['forced_by_return']==o['singleton'] and len(o['singleton'])==62
    impact=json.loads((HERE/'impact.json').read_text())['actual']
    assert impact['previous_root_edges']-impact['new_root_edges']==226628
    # Verify cancellation using literal swaps on identity-labelled decks.
    count=0
    for sig,q in o['singleton']:
        H=dict(shapes())[tuple(sig)];slot=(q-8)%83
        for h in range(83):
            if not H>>h&1 or h in (slot,(slot+33)%83) or (h+33)%83==slot:continue
            deck=list(range(83))
            for i,v in enumerate([h,q,(q+8)%83]):
                if i==1:start=deck[:];assert deck[v]==slot
                if i==2:assert deck[v]==(slot+33)%83
                j=(v+33)%83;deck[v],deck[j]=deck[j],deck[v];deck=deck[-8:]+deck[:-8]
            assert deck==start[-16:]+start[:-16];count+=1
    audit=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),control_key_sha256=json.loads((OLD/'plant.json').read_text())['key_sha256'],
        checked_cancellations=count,hashes={n:sha(HERE/n) for n in ['pairs.cpp','experiment.py','opening.py','impact.py','check.py','result.json','impact.json','opening.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2))
    sys.path.insert(0,str(ROOT/'experiments/suffix_ring_tempering'))
    from register import register
    register('N1017',['N1018','Coupled card pairs across irregular read sets and forced opening cancellation','OBSERVED','247 shapes, 9787 previously viable q survive; 226628 root assignments removed. In 62 cases the first return of 66 forces the swaps at raw1 and raw2 to undo each other in all nine panels. Plant true deck preserved. AuditSHA256='+sha(HERE/'audit.json'),'experiments/naugam_irregular_pairs/RESULTS.md','Use the forced full-deck relation before raw3 if revisiting these branches. No global rule or plaintext established.'],HERE,'audit.json')
if __name__=='__main__':main()
