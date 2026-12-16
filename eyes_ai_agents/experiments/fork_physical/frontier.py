"""Rebuild exactly the unsettled private tape IDs from the immutable stage statuses."""
import array,gzip,hashlib,json,random
from pathlib import Path

D=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest()

def rebuild(name):
    def status(group,record,file,seed):
        g=sorted(group);random.Random(seed).shuffle(g);blob=array.array('I',g).tobytes();assert h(blob)==record.get('group_hash',record.get('group_sha'));st=gzip.decompress((D/file).read_bytes());assert len(st)==len(g) and h(st)==record['status_sha'];return dict(zip(g,st))
    masks=array.array('I');masks.frombytes(gzip.decompress((D.parent/'fork_bridge_census/candidate_masks.u32.gz').read_bytes()));assert len(masks)==82084
    def phases(f):return json.loads((D/f).read_bytes())['cases'][name]
    hist=phases('result.json')['phases']|phases('opening_result.json')['phases'];q={k:1 for k in masks}
    for label in ('prefix8','left','right','right_deep','opening','opening_deep'):
        deep=label.endswith('_deep');x=status([k for k,v in q.items() if v>=(2 if deep else 1)],hist[label],f'{name}_{label}.z',118895)
        if deep:q.update(x)
        else:q=x
    for family in ('joint','look'):
        for key,rec in phases(f'{family}.json').items():
            if '/' in key:q=status([k for k,v in q.items() if v],rec,f'{family}_{name}_{key.replace("/","_")}.z',118899)
    assert set(q.values())=={0,2};return array.array('I',sorted(k for k,v in q.items() if v)).tobytes()

if __name__=='__main__':
    b=rebuild('Eyes');assert b==rebuild('rename') and len(b)==3275*4;(D/'open_joint_masks.u32.gz').write_bytes(gzip.compress(b,mtime=0));print(len(b)//4,h(b))
