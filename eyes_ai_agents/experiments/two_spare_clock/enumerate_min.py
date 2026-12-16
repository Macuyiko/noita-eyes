from construct import bits_from_cuts
from period import bounds
from inputs import load_corpus,HERE
def clocks(lim):
    P=len(lim)
    def paths(chain):
        x=chain[-1]
        if len(chain)%2==0 and chain[0]+P-x<=lim[x]:yield bits_from_cuts(chain,P)
        for y in range(x+1,min(P,x+lim[x]+1)):yield from paths(chain+[y])
    for first in range(P):yield from paths([first])
if __name__=='__main__':
    for begin in (0,1):
        rows=[r[begin:] for r in load_corpus().values()]
        data=list(clocks(bounds(rows,28)))
        (HERE/f'min{begin}.list').write_text('\n'.join(str(sum(b<<i for i,b in enumerate(w))) for w in data))
        print(begin,len(data))
