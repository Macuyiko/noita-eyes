from pathlib import Path
from collections import defaultdict,Counter
import json,random,hashlib,itertools,math
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def setup(rows,keep_iso):
    fixed=[[i==0 for i in range(len(row))] for row in rows]
    triples=defaultdict(list)
    for i,row in enumerate(rows):
        for t in range(len(row)-2):triples[tuple(row[t:t+3])].append((i,t))
    for entries in triples.values():
        if len(entries)>1:
            for i,t in entries:fixed[i][t:t+3]=[True]*3
    if keep_iso:
        for i,t,l in [(2,39,32),(2,74,32),(6,68,34),(7,71,34),(1,29,28),(2,34,28)]:
            fixed[i][t:t+l]=[True]*l
    chunks=defaultdict(list)
    for i,row in enumerate(rows):
        t=0
        while t<len(row):
            if fixed[i][t]:t+=1;continue
            end=t
            while end<len(row) and not fixed[i][end]:end+=1
            # Keep each short block intact. A one-cell fixed separator decouples
            # boundary checks for the next block.
            while t<end:
                z=min(t+4,end);chunks[z-t].append((i,t,z))
                t=z
                if t<end:fixed[i][t]=True;t+=1
    return fixed,chunks
def main():
    d=json.loads((ROOT/'data/corpus.json').read_text());rows=[d['full'][n] for n in d['names']]
    for k in [False,True]:
        fixed,chunks=setup(rows,k)
        print(k,{s:len(v) for s,v in chunks.items()},[(c,sum(not fixed[i][t] for i,row in enumerate(rows) for t,x in enumerate(row) if x==c)) for c in [0,27]])
if __name__=='__main__':main()
