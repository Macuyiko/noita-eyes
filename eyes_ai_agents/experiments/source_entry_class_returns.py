"""Necessary binary shuffle-class constraints on all four mandatory source passages."""
import csv
from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import random
from pysat.solvers import Solver
from source_entry_pair_returns import ROOT,evaluate,normalize,literal


def possible(words,rows,pair_count=None):
    # The first and last read heads and the intervening row sequence determine
    # a return bit in every entry deck. First update already fixed by first letter.
    alphabet=sorted(set(''.join(words)))
    ids={c:i+1 for i,c in enumerate(alphabet)}
    diff={};clauses=[[-1]]
    def add_conflict(x,y):
        pairs={tuple(sorted((a,b))) for a,b in zip(x,y) if a!=b}
        if not pairs:return False
        options=[]
        for a,b in sorted(pairs):
            if (a,b) not in diff:
                v=len(ids)+len(diff)+1
                diff[a,b]=v
                u,w=ids[a],ids[b]
                clauses.extend(([-v,u,w],[-v,-u,-w],[v,-u,w],[v,u,-w]))
            options.append(diff[a,b])
        clauses.append(options)
        return True
    keyed=defaultdict(lambda:[set(),set()])
    for word,row in zip(words,rows):
        for i,x in enumerate(word):
            for j in range(i+1,min(len(word),i+13)):
                keyed[x,word[j],j-i][row[i]==row[j]].add(word[i+1:j])
    for fail,hit in keyed.values():
        for x in fail:
            for y in hit:
                if not add_conflict(x,y):return False
    # Each selected within-triplet pair has the same body-entry deck.
    for i in range(0,len(words) if pair_count is None else 2*pair_count,2):
        a,b=words[i:i+2];u,v=rows[i:i+2]
        for j in range(min(len(a),len(b))):
            if (a[j]==b[j])!=(u[j]==v[j]):
                if not add_conflict(a[:j],b[:j]):return False
                break
    with Solver(name='glucose4',bootstrap_with=clauses) as s:return s.solve()

def main():
    source=ROOT/'data/corpus.json';r=json.loads(source.read_text())['full']
    group=[('E1','W1','E2'),('E4','W4','E5')]
    source_rows=[[r[n][1:] for n in g] for g in group]
    book=ROOT/'experiments/book_source/resources/common.csv'
    with book.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for col,lang in enumerate(langs,1):
        for mode,normal in [('letters',lambda x:normalize(x,False)),('spaces',lambda x:normalize(x,True)),('literal',literal)]:
            pool=[normal(v[col]) for v in fields if len(v)>col]
            results=[]
            for texts in (pool,[v[::-1] for v in pool]):
                hits=[]
                pair_counts=[]
                for ct,fork in zip(source_rows,(24,20)):
                    trials=evaluate(texts,ct,fork,True)
                    live=[]
                    for pair in trials:
                        words=[w for _,w in pair];rows=[ct[i] for i,_ in pair]
                        if possible(words,rows):live.append((words,rows))
                    hits.append(live);pair_counts.append((len(trials),len(live)))
                matches=0
                for (u,a),(v,b) in itertools.product(*hits):
                    matches+=possible(u+v,a+b)
                results.append(dict(pairs=pair_counts,joint=matches))
            out[lang+'/'+mode]=results
    rng=random.Random(19231);keys=[]
    for rep in range(24):
        alphabet='abcdefgh';flags=[rng.randrange(2) for _ in alphabet]
        moves=[rng.sample(range(83),83) for _ in range(2)]
        roots=[rng.sample(range(83),83) for _ in range(2)]
        words=[];cts=[]
        for g in range(2):
            prefix=rng.choices(alphabet,k=(24,20)[g])
            for i in range(2):
                w=''.join(prefix+[alphabet[i]]+rng.choices(alphabet,k=96))
                d=roots[g][:];ct=[]
                for c in w:
                    h=alphabet.index(c);ct.append(d[h]);d=[d[x] for x in moves[flags[h]]]
                words.append(w);cts.append(ct)
        assert possible(words,cts)
        keys.append(hashlib.sha256(bytes(flags+sum(moves,[])+sum(roots,[]))).hexdigest())
    print([(side,[(k,v[side]['joint']) for k,v in out.items() if v[side]['joint']]) for side in (0,1)])
    print([(side,sum(v[side]['pairs'][0][0]*v[side]['pairs'][1][0] for v in out.values())) for side in (0,1)])
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,plants=keys,coordinates='raw1:end, header selected at raw0, same framing and source pools as source_entry_pair_returns. Endpoint gaps 1..12, both known-state pairs; arbitrary grouping. Tests are necessary.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,book,path.with_name('source_entry_pair_returns.py'),path.with_name('stutter_opening_sources.py'))})))
if __name__=='__main__':main()

