"""Run without third-party packages to inspect and replay a fitted paperclip."""
import json
from pathlib import Path
F=Path(__file__)
def encrypt(header,indices,circle,turns):
    deck=list(circle);out=[header]
    for h in indices:
        visible=deck.copy()
        visible.remove(out[-1])
        out.append(visible[h])
        cut=turns[h]
        deck=deck[cut:]+deck[:cut]
    return out
def decrypt(ciphertext,circle,turns):
    deck=list(circle);indices=[]
    for prev,x in zip(ciphertext,ciphertext[1:]):
        visible=deck.copy()
        visible.remove(prev)
        h=visible.index(x);indices.append(h)
        cut=turns[h]
        deck=deck[cut:]+deck[:cut]
    return indices
if __name__=='__main__':
    data=json.loads((F.parents[1]/'data/corpus.json').read_bytes())['full']
    sample=json.loads(F.with_name('clip_example.json').read_bytes())
    key=sample['key']
    for k,row in data.items():
        indices=decrypt(row,key['circle'],key['turns'])
        assert indices==sample['inputs'][k]
        assert encrypt(row[0],indices,key['circle'],key['turns'])==row
        print(k,'round trip OK. First 12 fitted input indices',indices[:12])
