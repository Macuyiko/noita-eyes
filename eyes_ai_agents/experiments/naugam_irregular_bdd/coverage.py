"""Geometric containment coverage of the focused shape and its rotations."""
from math import comb
from model import HERE,json
def main():
    H=set(range(38))|{40,80}
    windows=[{(i+s)%83 for i in range(41)} for s in range(83)]
    rotations=[{(p+d)%83 for p in H} for d in range(83)]
    cross=[]
    for d,M in enumerate(rotations[1:],1):
        shared=H&M
        if not any(shared<=w for w in windows):
            assert len(shared)==3
            cross.append([d,sorted(shared)])
    assert {d for d,_ in cross}=={40,43}
    # For k>=4 there is no duplicate across rotations. Need both isolated slots
    # and at least one from the 38-position run to escape the width41 result.
    extra={k:83*comb(38,k-2) for k in range(4,41)}
    old=json.loads((HERE/'extension.json').read_text())['size83']['37']
    denom=sum(old.values())
    result=dict(increments=extra,overlapping_nonwindow_triples=cross,legal37=denom,
        width41_37=old['41'],all_width40_additional37=old['40'],focused_additional37=extra[37],
        maximal_shapes_at_least37={k:comb(k,83-2*k)//k for k in range(37,42)})
    (HERE/'coverage.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
