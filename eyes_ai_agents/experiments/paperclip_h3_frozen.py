"""Score H3 controls using the already-fitted N2071 circle that omitted H3."""
import json
from hashlib import sha256
from pathlib import Path
from paperclip_header_shift import CORPUS,ties

def heads(row,ranks):
    out=[]
    o=0
    for p,c in zip(row,row[1:]):
        h=(ranks[c]-o)%83-int((ranks[p]-o)%83<(ranks[c]-o)%83)
        out.append(h)
        o=(o+22+int(h==0))%83
    return out

def main():
    path=Path(__file__)
    control=path.with_name('paperclip_h3_permutations.json')
    frozen=path.with_name('paperclip_header_holdout.json')
    runs=json.loads(control.read_bytes())
    ranks=json.loads(frozen.read_bytes())['results']['H3']['model']['ranks']
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)['H3']
    left=heads(data['E4'],ranks)
    rows=[]
    for trial in runs['results']:
        raw=data['W4'].copy()
        for src,dst in zip(runs['source_order'],trial['permutation']):
            for j in runs['h3_w4_groups'][str(src)]:raw[j]=dst
        def gaps(x):return [sum(a==b for a,b in zip(x,x[k:])) for k in range(1,6)]
        assert gaps(raw)==gaps(data['W4'])
        right=heads(raw,ranks)
        hits=sum(left[i-1]==right[j-1] for (_,i),(_,j) in e)
        rows.append(dict(permutation=trial['permutation'],real=trial['real'],hits=hits,status=trial['status']))
    from collections import Counter
    truth=next(z for z in rows if z['real'])
    print('real',truth,'score distribution',Counter(z['hits'] for z in rows),'fit distribution',Counter(z['status'] for z in rows))
    files=[path,CORPUS,control,frozen]
    path.with_suffix('.json').write_text(json.dumps(dict(results=rows,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))

if __name__=='__main__':main()

