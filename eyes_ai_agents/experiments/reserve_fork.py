"""Necessary opening and continuation conditions for N1398 mixed headers."""
import csv
import hashlib
import itertools
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from reserve_phrase import ROOT, euler, layouts, relations, solve, witness


def compatible(rows, ciphertext, singleton):
    a, b = [i for i in range(3) if i != singleton]
    if rows[a][24] == rows[b][24]:
        return False
    forward, reverse = {}, {}
    for sibling in (a, b):
        for t, (x, y) in enumerate(zip(rows[singleton], rows[sibling])):
            if x != y:
                break
            c, d = ciphertext[singleton][t], ciphertext[sibling][t]
            if forward.setdefault(c, d) != d or reverse.setdefault(d, c) != c:
                return False
    return True


def forks(fields):
    counts = Counter(s[i:i+24] for s in fields.values() for i in range(len(s)-24))
    groups = defaultdict(list)
    for name, s in fields.items():
        for i in range(len(s)-24):
            word = s[i:i+24]
            if counts[word] >= 2:
                groups[word].append((s[i:i+49], name, i))
    return {w:v for w,v in groups.items() if len({s[24] for s,_,_ in v}) >= 2}


def timed_relations(events,n):
    graph=defaultdict(list)
    for t,a,b in events:
        graph[b].append((a,t))
        graph[a].append((b,-t))
    seen=set()
    pieces=[]
    for first in graph:
        if first in seen:
            continue
        shifts={first:0}
        todo=[first]
        while todo:
            a=todo.pop()
            for b,d in graph[a]:
                x=(shifts[a]+d)%n
                if b in shifts and shifts[b]!=x:
                    return
                if b not in shifts:
                    shifts[b]=x
                    todo.append(b)
        seen.update(shifts)
        p=[v for k,v in shifts.items() if isinstance(k,str)]
        c=[v for k,v in shifts.items() if isinstance(k,int)]
        if len(set(p))!=len(p) or len(set(c))!=len(c):
            return
        pieces.append((shifts,p,c))
    return pieces


def continuation_fit(rows, ct, shapes):
    # Known C heads advance all decks identically. Common opening cards
    # stay co-located until the first potentially different shuffle.
    prefix = rows[0][:24]
    fixed = set(ct[0][:24])
    events = [(t,a,b) for t,(a,b) in enumerate(zip(prefix,ct[0]))]
    for word, labels in zip(rows,ct):
        for t in range(24,49):
            if word[t] not in prefix:
                break
            if labels[t] in fixed:
                events.append((t,word[t],labels[t]))
    parts = timed_relations(events,43)
    return parts is not None and any(solve(parts,chart,20,23) is not None for _,_,chart in shapes)


def sibling_reads(rows,ct,single):
    a,b=[i for i in range(3) if i!=single]
    known=set(rows[0][:24])
    for t in range(24,49):
        x,y=rows[a][t],rows[b][t]
        if (x==y)!=(ct[a][t]==ct[b][t]):
            return False
        if x!=y and (x not in known or y not in known):
            break
    return True


def analyze(fields, ct, shapes):
    groups = forks(fields)
    output = {}
    for word, occurrences in groups.items():
        parts = relations(word, ct[0][:24], 43)
        if parts is None:
            continue
        for holes, cycle, chart in shapes:
            place = solve(parts, chart, 20, 23)
            if place is None:
                continue
            opening = witness(word, ct[0][:24], parts, place, cycle, 20, 23)
            # Distinct source locations may carry identical text. Reuse is allowed.
            candidates = {s:(f,i) for s,f,i in occurrences if len(s)==49}
            example = None
            extended = None
            synced = None
            for rows in itertools.product(candidates, repeat=3):
                for single in range(3):
                    if compatible(rows,ct,single):
                        example = dict(singleton=single,starts=[candidates[s] for s in rows])
                        if continuation_fit(rows,ct,shapes):
                            extended = example
                            if sibling_reads(rows,ct,single):
                                synced = example
                                break
                if synced:
                    break
            output[word] = dict(holes=holes,opening=opening,continuation=example,extended=extended,synced=synced)
            break
    return dict(synced_words=sum(v['synced'] is not None for v in output.values()),extended_words=sum(v['extended'] is not None for v in output.values()),branching_words=len(groups),placed_words=len(output),
                compatible_words=sum(v['continuation'] is not None for v in output.values()),fits=output)


if __name__ == '__main__':
    book = ROOT/'experiments/book_source/resources/common.csv'
    files = [book,ROOT/'data/corpus.json',Path(__file__),Path(__file__).with_name('reserve_phrase.py'),
             Path(__file__).with_name('rotating_reserve_opening.py')]
    with book.open(encoding='utf-8-sig',newline='') as f:
        reader = csv.reader(f)
        en = next(reader).index('en')
        sources = {'books':{r[0]:re.sub('[^a-z]','',r[en].lower()) for r in reader if r and
                            ('book' in r[0].lower() or 'tablet' in r[0].lower())}}
    for name in ['fi_letters','fi_space']:
        path = ROOT/'experiments/lumikki_rank_source'/(name+'.normalized.txt')
        files.append(path)
        sources[name] = {name:path.read_text(encoding='utf8')}
    data = json.loads(files[1].read_text())['full']
    assert sum(map(len,data.values())) == 1036
    ct = [data[n][1:50] for n in ('E1','W1','E2')]
    assert len({tuple(s[:24]) for s in ct})==1 and len({s[24] for s in ct})==3
    # Plant a fork with shared 24-cell opening, first certify the detector
    # admits two differing starts and rejects one persisting past a map conflict.
    w = 'abcdefghijklmnopqrstuvwx'
    toy = [w+'a'*25,w+'b'*25,w+'a'*24+'c']
    enc = [list(range(49)) for _ in toy]
    enc[2][24] = 72
    assert w in forks(dict(enumerate(toy))) and compatible(toy,enc,2)
    enc[2][25] = 72
    assert not compatible(toy,enc,2)
    shapes = list(layouts(20,23))
    rng = random.Random(1399)
    results = {}
    for n,fields in sources.items():
        for label,pool in [(n,fields),(n+'_control',{k:euler(v,rng) for k,v in fields.items()})]:
            results[label]=analyze(pool,ct,shapes)
            print(label,{k:v for k,v in results[label].items() if k!='fits'},flush=True)
    english_depths = {}
    for word, entries in forks(sources['books']).items():
        depths = []
        for depth in range(25,50):
            options = {s[:depth] for s,_,_ in entries if len(s)>=depth}
            if any(compatible(triple,ct,k) for triple in itertools.product(options,repeat=3) for k in range(3)):
                depths.append(depth)
        english_depths[word] = depths
    result = dict(english_compatible_lengths=english_depths,coords='E1,W1,E2 raw[1:25), continuation through raw[25:50); source offsets zero-based',
                  exposure='retrospective',control_seed=1399,results=results,
                  hashes={str(p.resolve().relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,ensure_ascii=True))
