"""Whole-field word-unit hypothesis; no language optimizer or foreign imports."""
import csv
import hashlib
import html
import io
import json
import re
import unicodedata
from pathlib import Path

P = Path(__file__).resolve().parent
R = P.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def tokens(text, apostrophe):
    s = unicodedata.normalize('NFC', html.unescape(text)).lower()
    for old, new in [(r'\n', '\n'), (r'\r', '\r'), (r'\t', '\t')]:
        s = s.replace(old, new)
    s = re.sub(r'<[^>]*>', '', s).replace('\u2019', "'")
    return re.findall(r"[a-z]+(?:'[a-z]+)*" if apostrophe else r'[a-z]+', s)

def fit(c, words, h, stop):
    mapping = {}
    for i in range(h, stop):
        word = words[i-h]
        if c[i] in mapping and mapping[c[i]] != word:
            return dict(status='PREFIX_CONFLICT', position=i,
                        earlier_word=mapping[c[i]], new_word=word)
        mapping[c[i]] = word
    # Mapping frozen: no new suffix assignments or fitting.
    unknown = 0
    for i in range(stop, len(c)):
        if c[i] not in mapping:
            unknown += 1
        elif mapping[c[i]] != words[i-h]:
            return dict(status='SUFFIX_CONFLICT', position=i,
                        earlier_word=mapping[c[i]], new_word=words[i-h])
    # Separately check full compatibility; unknown words are not predictions.
    complete = dict(mapping)
    for i in range(stop, len(c)):
        word = words[i-h]
        if c[i] in complete and complete[c[i]] != word:
            return dict(status='UNSEEN_SYMBOL_SUFFIX_CONFLICT', position=i)
        complete[c[i]] = word
    return dict(status='COMPATIBLE', unknown_suffix_cells=unknown,
                fitted_symbols=len(mapping))

assert tokens("Don't don’t <b>bird</b>\\nEGG", True) == ["don't", "don't", 'bird', 'egg']
assert tokens("don't", False) == ['don', 't']
assert fit([1, 2, 3, 1, 2], ['egg', 'bird', 'egg', 'egg', 'bird'], 0, 3) == dict(
    status='COMPATIBLE', unknown_suffix_cells=0, fitted_symbols=3)
assert fit([1, 2, 3, 1, 2], ['egg', 'bird', 'egg', 'sun', 'bird'], 0, 3)['status'] == 'SUFFIX_CONFLICT'
source = R/'experiments/book_source/resources/common.csv'
receipt = json.loads((source.parent/'receipt.json').read_text())
assert sha(source) == receipt['sha256']
rows = list(csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'), newline='')))
header = rows.pop(0)
assert header[1].strip().lower() == 'en'
fields = [(row[0], row[1]) for row in rows if row and
          ('book' in row[0].lower() or 'tablet' in row[0].lower())]
assert len(fields) == 63
corpus = json.loads((R/'data/corpus.json').read_text())
full = corpus['full']
assert sum(map(len, full.values())) == 1036
records = []
counts = {}
for apostrophe in [False, True]:
    counts[str(apostrophe)] = {key: len(tokens(text, apostrophe)) for key, text in fields}
    for h in [0, 1]:
        for name in corpus['names']:
            c = full[name]
            for key, text in fields:
                words = tokens(text, apostrophe)
                if len(words) != len(c)-h:
                    outcome = dict(status='LENGTH_MISMATCH', words=len(words))
                    control = outcome.copy()
                else:
                    stop = 2*len(c)//3
                    outcome = fit(c, words, h, stop)
                    control = fit([(17*x+9)%83 for x in c], words, h, stop)
                assert outcome == control
                records.append(dict(panel=name, field=key, apostrophe=apostrophe,
                                    h=h, **outcome))
out = dict(corpus_sha256=sha(R/'data/corpus.json'), source_sha256=sha(source),
           code_sha256=sha(Path(__file__)), plan_sha256=sha(P/'PLAN.md'),
           coordinates='zero-based, header-inclusive, half-open; word index=fullpos-h',
           key='no surviving key claimed; all fixed-map constraints in outcomes',
           budget=len(records), field_word_counts=counts, outcomes=records,
           relabel_control_identical=True, source_and_target_previously_exposed=True)
(P/'result.json').write_text(json.dumps(out, indent=2)+'\n')
from collections import Counter
print(json.dumps(dict(outcomes=Counter(x['status'] for x in records),
    eligible=[x for x in records if x['status']!='LENGTH_MISMATCH']), indent=2))
