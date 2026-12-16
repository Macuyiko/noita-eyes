import hashlib,json
from pathlib import Path
import numpy as np
from crib_seed_unknown_classes import rows_for
from guarded_decoder_cut_audit import audit

def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    layouts=here/'guarded_card_hall.json';h=json.loads(layouts.read_bytes())['results']
    tables=[here/'guarded_decoder_cuts.json',here/'guarded_decoder_branch32.json']
    stats=[]
    for f in tables:
        for seed,records in json.loads(f.read_bytes())['results'].items():
            base=rows_for(int(seed))[0];moves=[base,[(x+1)%16 if x<16 else x for x in base]]
            tags=h[seed]['fit']['tags']
            for row in records:
                if not row['witness']:continue
                slots=row['witness']['slots'];root=np.argsort(slots).tolist()
                assert sorted(slots)==list(range(83)) and tags.count(0)==46
                for j,k in enumerate(tags):
                    if k:assert tags[moves[k-1].index(j)]==0
                pts={}
                for name,ct in rows.items():
                    deck=root.copy();out=[]
                    for c in ct:
                        head=deck.index(c);k=tags[head]
                        if not k:break
                        out.append(head);deck=[deck[x] for x in moves[k-1]]
                    pts[name]=out
                assert [len(v) for v in pts.values()]==row['witness']['stops']
                stats.append(dict(seed=seed,depth=row['depth'],header_classes=[tags[v[0]] for v in pts.values()],
                    stops=[len(v) for v in pts.values()],key_sha256=hashlib.sha256(bytes(root+tags)).hexdigest()))
    tiny=audit()
    files=[Path(__file__),corpus,layouts,*tables,here/'guarded_decoder_cut_audit.py',here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_decoder_replay.json').write_text(json.dumps(dict(keys=stats,tiny=tiny,coordinates='raw0 full all-nine replay',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()
