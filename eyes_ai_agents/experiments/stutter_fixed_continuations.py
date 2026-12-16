"""Fixed-offset continuation audit for saved N1668 paired-source candidates."""
import csv
import hashlib
import json
from pathlib import Path
import random
import re
from orb_independent_closure import compatible

HERE = Path(__file__).resolve().parent

def run_length(words, rows):
    limit = min(map(len, words + rows))
    def passes(n):
        return compatible([w[:n] for w in words], [r[:n] for r in rows], {})
    if passes(limit):
        return limit
    lo, hi = 0, limit
    while hi-lo > 1:
        mid = (lo+hi)//2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    return lo

def main():
    source = HERE.parent/'data/corpus.json'
    loc = HERE/'book_source/resources/common.csv'
    prior = HERE/'stutter_source_closure.json'
    paths = [source, loc, prior, HERE/'orb_independent_closure.py', Path(__file__)]
    panels = json.loads(source.read_bytes())['full']
    assert sum(map(len, panels.values())) == 1036
    rows = [panels[k][25:] for k in ('E1','W1')]
    with loc.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        en = next(reader).index('en')
        english = {f'{i}/{r[0]}': r[en] for i,r in enumerate(reader,2) if len(r)>en}
    results = []
    for rec in json.loads(prior.read_bytes())['records']:
        spaces = rec['profile']=='space'
        if rec['source']=='game':
            fields = {k:re.sub('[^a-z]+' if spaces else '[^a-z]', ' ' if spaces else '', v.replace(r'\n',' ').lower()).strip() for k,v in english.items()}
        else:
            path = HERE/'english_grimm_source'/('en_'+rec['profile']+'.txt')
            paths.append(path)
            fields = {'grimm':path.read_text(encoding='utf-8').strip()}
        for p in rec['pairs']:
            a,t,b,u = p['source_positions']
            words = [fields[a][t:],fields[b][u:]]
            for rev in (0,1):
                ordered = words[::-1] if rev else words
                # Both panels and both sources must cover every evaluated position.
                limit = min(map(len,ordered + rows))
                length = run_length(ordered,rows)
                full_checks = {}
                if length == limit and t >= 24 and u >= 24:
                    full = [fields[a][t-24:],fields[b][u-24:]]
                    if rev:
                        full.reverse()
                    targets = [panels[k][1:] for k in ('E1','W1')]
                    if all(len(w)>=len(row) for w,row in zip(full,targets)):
                        full = [w[:len(row)] for w,row in zip(full,targets)]
                        for name,group in [('individual',{}),('vowel_other',{c:int(c in 'aeiou') for c in set(''.join(full))})]:
                            full_checks[name] = compatible(full,targets,group)
                results.append(dict(full_checks=full_checks,source=rec['source'],profile=rec['profile'],positions=[a,t,b,u],
                                    reverse=rev,sync25=p['orientations'][rev],limit=limit,passes=length))
    rng = random.Random(1671)
    keys = []
    for _ in range(24):
        alphabet = 'abcdef'
        moves = {a:rng.sample(range(17),17) for a in alphabet}
        roots = [rng.sample(range(17),17) for _ in range(2)]
        keys.append([moves,roots])
        words = [''.join(rng.choices(alphabet,k=74)) for _ in roots]
        cards = []
        for word,deck in zip(words,roots):
            row = []
            for a in word:
                row.append(deck[alphabet.index(a)])
                deck = [deck[j] for j in moves[a]]
            cards.append(row)
        assert run_length(words,cards)==74
    assert run_length(['abc','abc'],[[1,2,1],[5,6,7]])==2
    for panel in ('E1','W1'):
        assert panels[panel][41]==44
    assert panels['E1'][50]==72 and panels['W1'][50]==44
    result = dict(records=results,scope='Raw [25,25+limit), paired coverage only; every saved N1668 placement, previously exposed CT, no offset refits. Necessary closure only.',
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
                  plant_keys_sha256=hashlib.sha256(json.dumps(keys).encode()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
    print('orientations',len(results),'baseline, +1, +13, +25, +49:',[sum(x['passes']>=n for x in results) for n in (25,26,38,50,74)])
    print('orbs',[r['passes'] for r in results if r['source']=='game'])
    print('full panel checks', {k:sum(r['full_checks'].get(k,False) for r in results) for k in ('individual','vowel_other')}, 'eligible',sum(bool(r['full_checks']) for r in results))
    print('max',max(r['passes'] for r in results))
if __name__=='__main__':
    main()
