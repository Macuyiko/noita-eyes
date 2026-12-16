"""Merge identical ciphertext histories into one physically necessary deck domain."""
import json,random
from pathlib import Path
from hashlib import sha256
from naugam_full_domains import ALL,step
from naugam_chart_common_root import matching

def trie(rows):
    children=[{}]
    for row in rows:
        node=0
        for c in row:
            if c not in children[node]:
                children[node][c]=len(children)
                children.append({})
            node=children[node][c]
    return children

def check(rows,heads,d,s,limit=20):
    tree=trie(rows)
    states=[[ALL]*83 for _ in tree]
    edges=[]
    for parent,links in enumerate(tree):
        for c,child in links.items():
            states[parent][c]&=heads
            edges.append((parent,c,child))
    for it in range(limit):
        before=sum(x.bit_count() for st in states for x in st)
        for sweep in (edges,reversed(edges)):
            for parent,c,child in sweep:
                if not step(states[parent],states[child],c,d,s):return False
        for i,kids in enumerate(tree):
            if len(kids)>1 and not matching([states[i]])[0]:return False
        if sum(x.bit_count() for st in states for x in st)==before:break
    return True

def plant(rows,symbols,d,s,rng):
    choices={};out=[];deck=rng.sample(range(83),83)
    for row in rows:
        a=deck.copy();prefix=();w=[]
        for c in row:
            used=choices.setdefault(prefix,{})
            if c not in used:used[c]=rng.choice([h for h in symbols if h not in used.values()])
            h=used[c];j=(h+d)%83;w.append(a[h]);a[h],a[j]=a[j],a[h]
            a=a[-s:]+a[:-s];prefix+=c,
        out.append(w)
    return out

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_gap_check.json',here/'naugam_full_domains.py',here/'naugam_chart_common_root.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    out=[]
    for spec in json.loads(files[1].read_bytes())['results']:
        d,s,symbols=spec['d'],spec['s'],spec['heads']
        heads=sum(1<<int(i) for i in symbols)
        for start in (0,1):
            rows=[w[start:] for w in panels.values()]
            assert check(plant(rows,symbols,d,s,random.Random(20222)),heads,d,s)
            ok=check(rows,heads,d,s)
            r=dict(d=d,s=s,chart=spec['chart'],start=start,survives=ok)
            if not ok:
                # A short sufficient prefix; bounded search does not certify minimality.
                for size in (8,16,24,40,64,96,137):
                    short=[w[:size] for w in rows]
                    if not check(short,heads,d,s):break
                r['prefix']=size
            print(r,flush=True);out.append(r)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Nine raw[start:end) panels; free plaintext, same arbitrary initial permutation, identical ciphertext prefixes deterministically share deck. 20 sweeps maximum, survivors inconclusive. Target exposed. Plants reproduce actual prefix trie.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':main()
