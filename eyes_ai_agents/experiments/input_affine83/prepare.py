from pathlib import Path
import random,sys,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus,NAMES
def encrypt(words,key):
    alpha,beta,gamma,delta=key
    result=[]
    for w in words:
        a,b=1,0
        row=[]
        for p in w:
            row.append((a*p+b)%83)
            a,b=a*(alpha*p+beta)%83,(a*(gamma*p+delta)+b)%83
            assert a
        result.append(row)
    return result
def write(name,rows):
    (HERE/(name+'.in')).write_text('\n'.join(' '.join(map(str,[len(row),*row])) for row in rows))
def main():
    rows=load_corpus()
    chart=list(map(int,(ROOT/'experiments/open_semilinear/window_15_24.83').read_text().splitlines()[4].split()))
    write('eyes',[[chart[x] for x in rows[n]] for n in NAMES])
    rng=random.Random(1030)
    for name,key in [('plant',[5,7,13,21]),('constant',[0,3,8,19])]:
        read=rng.sample([p for p in range(83) if (key[0]*p+key[1])%83],37)
        words=[[rng.choice(read) for x in rows[n]] for n in NAMES]
        assert set(words[0]+words[1])==set(read)
        write(name,encrypt(words,key))
        (HERE/(name+'.json')).write_text(json.dumps(dict(key=key,read=read,words=words)))
if __name__=='__main__':main()
