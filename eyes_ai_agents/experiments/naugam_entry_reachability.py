"""Common-root order and directed passive-movement constraints on fitted card slots."""
import hashlib,itertools,json,random
from pathlib import Path
from four_fork_naugam_replay import HERE,complete,lanes,pack

def order(deck,cards,inv):
    return sorted(cards,key=lambda c:(inv*(deck.index(c)-deck.index(min(cards))))%83)

def check(decks,D,S,tracks,reads):
    inv=pow(D,-1,83)
    common=set(reads[0])&set(reads[1])
    untouched=common-set(tracks[0])-set(tracks[1])
    triples=[t for t in itertools.combinations(sorted(untouched),3)
             if order(decks[0],t,inv)!=order(decks[1],t,inv)]
    dt=len(tracks[1])-len(tracks[0]);w=[]
    for c in sorted(common):
        diff=(inv*(decks[1].index(c)-decks[0].index(c)-S*dt)-tracks[1].count(c)+tracks[0].count(c))%83
        w.append([c,min(diff,83-diff)])
    return dict(order_conflicts=triples,untouched=sorted(untouched),distances=w,
                min_passive_steps=sum(v for _,v in w),available=sum(map(len,tracks)))

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'four_fork_naugam_replay.json'
    obj=json.loads(source.read_bytes())['full'];w=json.loads(prior.read_bytes())['target']['witness']
    rows=[obj['E4'][68:112],obj['W4'][71:115]];reads=[row[:-1] for row in rows]
    skip=[34,35,40,41];K,D,S=w['K'],w['D'],w['S']
    def history(start):return [obj['E4'][start:68],obj['W4'][start:71]]
    base={s:check(w['decks'],D,S,history(s),reads) for s in (0,1,21)}
    blocks=[g for g in lanes(*reads,skip) if g[2]>2];fits=[]
    for seed in range(64):
        rng=random.Random(1876+seed)
        shuffled=blocks[:];rng.shuffle(shuffled)
        starts=pack(shuffled,K,D,S)
        if not isinstance(starts,list):continue
        fit=complete(rows,shuffled,starts,K,D,S,skip,rng)
        if fit:
            fits.append(dict(seed=seed,key=fit['keyhash'],checks={s:check(fit['decks'],D,S,history(s),reads) for s in (0,21)}))
    gates=[]
    for seed in range(64):
        rng=random.Random(73100+seed);root=rng.sample(range(83),83)
        physical=[];texts=[]
        for n in (47,50):
            deck=root[:];text=[]
            for _ in range(n):
                h=rng.randrange(K);text.append(deck[h]);j=(h+D)%83;deck[h],deck[j]=deck[j],deck[h]
                deck=deck[-S:]+deck[:-S]
            physical.append(deck);texts.append(text)
        result=check(physical,D,S,texts,[range(83),range(83)])
        assert not result['order_conflicts'] and result['min_passive_steps']<=result['available']
        gates.append(hashlib.sha256(bytes(root)).hexdigest())
    return dict(base=base,fits=fits,physical_gate_keys=gates,frame='E4 entry raw68 W4 entry raw71; starts raw0/1/21; only doubly observed fitted labels used',
                seeds='alternative local fits 1876..1939, physical controls 73100..73163',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'four_fork_naugam_replay.py',HERE/'four_fork_naugam_pack.py')})
if __name__=='__main__':print(json.dumps(main()))
