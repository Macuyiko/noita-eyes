"""Search other H5 entry paths for a counterexample to the N2044 repeat."""
import json,hashlib,random
from pathlib import Path
import seeded_passage_free_completion as base
from seeded_passage_pack import recover

def main():
    key=json.loads(base.SYNC.read_bytes())['witness']
    data=json.loads(base.SRC.read_bytes())['full']
    path=base.HERE/'seeded_passage_entry.json'
    codes=json.loads(path.read_bytes())['results']['free_entry_25']['passed']
    random.Random(2045).shuffle(codes)
    pr=base.rng(int(key['seed']))
    rows=[base.shuffled(83,pr) for _ in range(3)]
    def evaluate(deck):
        root=sorted(range(83),key=deck.__getitem__)
        hs={}
        cs={}
        for k,end in [('E1',50),('W1',57),('E2',62)]:
            seq=data[k][1:end]
            hs[k]=base.replay(seq,root,rows,key['classes'])
            assert base.encrypt(hs[k],root,rows,key['classes'])==seq
            cs[k]=[key['classes'][h] for h in hs[k]]
        assert hs['W1'][29:56]==hs['E2'][34:61]
        assert cs['E1'][:49]==cs['W1'][:49]
        outside={k:len(base.replay(seq[1:],root,rows,key['classes'])) for k,seq in data.items() if k not in hs}
        return dict(outside_legal_prefix_lengths=outside,pair=[hs['W1'][35],hs['W1'][41]],passage=hs['W1'][29:56],classes=cs,deck=deck)
    original=evaluate(json.loads(base.H5.read_bytes())['results']['27']['full'])
    assert original['pair']==[18,18]
    trials=[]
    for code in codes[:32]:
        raw=recover(data,key,[code],27,10000)
        witness=evaluate(raw['full']) if raw['full'] else None
        trials.append(dict(code=code,nodes=raw['nodes'],pack_caps=raw['packing_caps'],witness=witness))
        if witness and len(set(witness['pair']))==2:
            print(code,witness['pair'],len(set(witness['passage'])),flush=True)
            break
    print('trials',len(trials),'fits',sum(t['witness'] is not None for t in trials))
    files=[base.SRC,base.SYNC,base.H5,path,Path(__file__),Path(base.__file__)]+[base.HERE/(name+'.py') for name in ('seeded_passage_entry','seeded_passage_pack','shuffle_cover','pair_seed_calendar')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(trials=trials,scope='Raw header-inclusive, all data exposed. Three-panel fit only. Raw1..49 E1/W1 shared class trajectory, H5 full head ties.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

