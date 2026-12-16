"""Local bounded resource inspection; never imports or executes downloaded code."""
import collections
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    ini = dict(line.split('=', 1) for line in (HERE/'model.ini').read_text().splitlines())
    alphabet = ini['Alphabet']
    assert alphabet == 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ' and int(ini['N-gram size']) == 5
    n = len(alphabet)**5
    with gzip.open(HERE/'model.gz', 'rb') as f:
        data = f.read(n+1)
        assert len(data) == n and not f.read(1)
    (HERE/'model.bin').write_bytes(data)
    toy = 0
    for letters in itertools.product(range(3), repeat=5):
        address = 0
        for x in letters: address = address*3+x
        decoded = tuple((address//3**(4-i))%3 for i in range(5))
        assert decoded == letters
        toy += 1
    corpus = (ROOT/'data/corpus.json').read_bytes()
    out = {'scope': 'resource format/integrity only; no Eyes scoring or fitting',
           'alphabet': alphabet, 'order': 5, 'layout': 'row major; last index fastest',
           'bytes': n, 'sha256': sha(data), 'histogram': [data.count(i) for i in range(256)],
           'toy_index_checks': toy, 'corpus_sha256': sha(corpus),
           'inputs': {p: sha((HERE/p).read_bytes()) for p in
                      ['model.ini','model.gz','AZdecrypt.bas','README_source.md','commit.json','tree.json','PARSER_PLAN.md','run.py','scorer.py']}}
    (HERE/'result.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({k:out[k] for k in ['bytes','sha256','toy_index_checks','scope']}))

if __name__ == '__main__': main()
