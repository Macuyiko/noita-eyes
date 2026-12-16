from check import *
def main():
    rng=random.Random(104301);chart=rng.sample(range(83),83)
    p=packet(83,2,6);acts=[[(i+1)%83 for i in range(83)],p,[(p[(i+17)%83]+29)%83 for i in range(83)]]
    edges=[tuple(map(int,l.split())) for l in (HERE/'edges1.in').read_text().splitlines()]
    positive=[(op,x,chart.index(acts[op][chart[x]])) for op,x,y in edges if op<3]
    (HERE/'edges2.in').write_text('\n'.join(' '.join(map(str,r)) for r in positive))
    (HERE/'plant.json').write_text(json.dumps(dict(chart=chart,left=17,right=29)))
if __name__=='__main__':main()
