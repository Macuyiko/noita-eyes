from late_common import *
V=Path(__file__)
def main():
    late=[('W1',i) for i in [*range(59,69),*range(89,99)]]
    result=[]
    for start in [0,1]:
        pairs=[(u,(k,i)) for u in late for k in R for i in range(start,28)]
        passed=[p for p in pairs if preliminary(p,start)]
        print(start,len(pairs),len(passed),passed[:5])
        result.append([start,len(pairs),passed])
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (P,V,C,V.with_name('late_common.py'),V.with_name('late_full.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 and E2 [start,end)',results=result)))
if __name__=='__main__':main()
