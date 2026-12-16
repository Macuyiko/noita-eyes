"""Direct fixed two-character source chunks; standard library, one pass."""
import csv
import hashlib
import html
import io
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parent
R = P.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def chunks(text, spaces):
    s = unicodedata.normalize('NFC', html.unescape(text)).lower()
    for old, new in [(r'\n', '\n'), (r'\r', '\r'), (r'\t', '\t')]:
        s = s.replace(old, new)
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub('[^a-z]+', ' ' if spaces else '', s).strip()
    return [s[i:i+2] for i in range(0, len(s), 2)]

def match(c, pieces, h):
    stop = 2*len(c)//3
    mapping = {}
    first = {}
    for i in range(h, stop):
        v, piece = c[i], pieces[i-h]
        if v in mapping and mapping[v] != piece:
            return dict(status='PREFIX_CONFLICT', position=i, earlier=first[v],
                        old_chunk=mapping[v], new_chunk=piece)
        mapping[v] = piece
        first.setdefault(v, i)
    frozen = dict(mapping)
    unknown = sum(c[i] not in frozen for i in range(stop, len(c)))
    for i in range(stop, len(c)):
        if c[i] in frozen and frozen[c[i]] != pieces[i-h]:
            return dict(status='SUFFIX_CONFLICT', position=i,
                        earlier=first[c[i]], old_chunk=frozen[c[i]],
                        new_chunk=pieces[i-h])
    for i in range(stop, len(c)):
        v, piece = c[i], pieces[i-h]
        if v in mapping and mapping[v] != piece:
            return dict(status='UNSEEN_SYMBOL_SUFFIX_CONFLICT', position=i,
                        earlier=first[v], old_chunk=mapping[v], new_chunk=piece)
        mapping[v] = piece
        first.setdefault(v, i)
    return dict(status='COMPATIBLE', unknown_suffix_cells=unknown)

assert chunks('AB ab a', False) == ['ab', 'ab', 'a']
assert chunks('A, B!', True) == ['a ', 'b']
assert match([1, 2, 3, 1, 2], ['ab', 'cd', 'ab', 'ab', 'cd'], 0)['status']=='COMPATIBLE'
assert match([1, 2, 3], ['ab', 'ab', 'c'], 0)['status']=='COMPATIBLE'
assert match([1, 2, 1], ['ab', 'cd', 'ef'], 0)['status']=='SUFFIX_CONFLICT'
source = R/'experiments/book_source/resources/common.csv'
receipt = json.loads((source.parent/'receipt.json').read_text())
assert sha(source) == receipt['sha256']
rows = list(csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'), newline='')))
assert rows.pop(0)[1].strip().lower() == 'en'
fields = [(row[0], row[1]) for row in rows if row and
          ('book' in row[0].lower() or 'tablet' in row[0].lower())]
assert len(fields)==63
corpus = json.loads((R/'data/corpus.json').read_text())
assert sum(map(len, corpus['full'].values()))==1036
records=[]
for spaces in [False, True]:
    for h in [0, 1]:
        for name in corpus['names']:
            c = corpus['full'][name]
            for key, text in fields:
                pieces = chunks(text, spaces)
                if len(pieces) != len(c)-h:
                    outcome = dict(status='LENGTH_MISMATCH', chunks=len(pieces))
                    control = outcome.copy()
                else:
                    outcome = match(c, pieces, h)
                    control = match([(19*x+7)%83 for x in c], pieces, h)
                assert outcome == control
                records.append(dict(panel=name, field=key, spaces=spaces, h=h, **outcome))
out=dict(corpus_sha256=sha(R/'data/corpus.json'), source_sha256=sha(source),
    code_sha256=sha(Path(__file__)), plan_sha256=sha(P/'PLAN.md'), key='none recovered',
    coordinates='zero-based header-inclusive; source chunk index=fullpos-h',
    full_corpus_symbols=1036, relabel_control_identical=True, preexposed=True,
    outcomes=records)
(P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(counts=Counter(x['status'] for x in records),
    eligible=[x for x in records if x['status']!='LENGTH_MISMATCH']),indent=2))
