import sys,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'three_slot_component_assembly'
sys.path.insert(0,str(PREV))
import body
body.HERE=HERE
def main():
    rows=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    x=rows['E2']
    rng=random.Random(998)
    word=[i//2 for i in range(35)]
    rng.shuffle(word)
    chart=[0 if i>=18 else 37+i for i in range(41)]
    deck=rng.sample(range(83),83)
    plant=x[:41]+body.physical(chart,word+word[:30],deck)
    body.search(plant,41,106,'plant')
    for a,b in [(41,107),(39,110),(26,107),(3,118)]:
        body.search(x,a,b,'fit_%d_%d'%(a,b))
if __name__=='__main__':main()
