import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
SOURCE=ROOT/'experiments/pivot_unknown_chart/source.json'
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def decode(rows,key):
    out=[]
    for row in rows:
        cards=list(range(13));ops=[]
        for eye in row:
            value=key[eye]
            if value>=78:
                ops.append(66+value-78)
            else:
                a,b=PAIRS[value];i,j=sorted((cards.index(a),cards.index(b)))
                assert i>0
                ops.append(HEADS.index((i,j)));cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        out.append(ops)
    return out


def main():
    src=json.loads(SOURCE.read_bytes());assert src['seed']==650000
    edges=[HEADS[c] for c in src['palette'] if c<66];pred=[0]*12
    for a,b in edges:
        pred[b-1]|=1<<(a-1)
    dp=[0]*4096;dp[0]=1
    for mask in range(4096):
        for v in range(12):
            if not mask&(1<<v) and not pred[v]&~mask:
                dp[mask|(1<<v)]+=dp[mask]
    records=[];capped=False
    def visit(mask,order):
        nonlocal capped
        if len(records)>=1000000:
            capped=True;return
        if mask==4095:
            sigma=[0]*13
            for new,old in enumerate(order,1):
                sigma[old]=new
            assert sorted(sigma)==list(range(13)) and all(sigma[a]<sigma[b] for a,b in edges)
            chart=[]
            for value in src['canonical_chart']:
                if value>=78:
                    chart.append(value)
                else:
                    a,b=PAIRS[value];chart.append(PAIRS.index(tuple(sorted((sigma[a],sigma[b])))))
            code_map=[HEADS.index(tuple(sorted((sigma[a],sigma[b])))) for a,b in HEADS]+list(range(66,71))
            assert sorted(code_map)==list(range(71))
            decoded=decode(src['rows'],chart)
            renamed=[[code_map[c] for c in row] for row in src['canonical_inputs']]
            assert decoded==renamed and len({c for row in decoded for c in row})<=37
            records.append(dict(sigma=sigma,chart=chart,code_map=code_map,
                                chart_sha256=digest(chart),decoded_sha256=digest(decoded)))
            return
        for v in range(12):
            if not mask&(1<<v) and not pred[v]&~mask:
                visit(mask|(1<<v),order+[v+1])
    visit(0,[])
    assert capped or len(records)==dp[-1]
    assert len({r['chart_sha256'] for r in records})==len(records)
    files=[SOURCE,HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             source_seed=650000,edges=edges,dp_count=dp[-1],records=records,capped=capped,
             observed_cells=1036,raw_chart_cap=128,
             cap_smaller_than_constructed_gauge_orbit=len(records)>128,
             scope='One order-compatible position-renaming gauge orbit only; not all compatible keys or actual Eyes')
    (HERE/'result.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')
    print('DP',dp[-1],'distinct constructed charts',len(records),'cell replays',len(records)*1036,'cap128 insufficient',len(records)>128)


if __name__=='__main__':
    main()
