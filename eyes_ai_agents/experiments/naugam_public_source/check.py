"""Check snapshot integrity without importing or running upstream programs."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMIT = '22e3e18b24a3cca8ed100610876123708da727ea'
SOURCES = {'fast.py': 'fast.py', 'bdd.py': 'bdd.py',
           'new_metrics/cipher.py': 'new_metrics_cipher.py'}
tree = json.loads((HERE / 'tree.json').read_text(encoding='utf-8'))
assert tree['sha'] == COMMIT and not tree.get('truncated')
entries = {entry['path']: entry for entry in tree['tree']}
checked = {}
for remote, local in SOURCES.items():
    raw = (HERE / local).read_bytes()
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    assert blob == entries[remote]['sha']
    parsed = ast.parse(raw)
    checked[remote] = {
        'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob': blob,
        'lines': len(raw.splitlines()),
        'imports': [ast.unparse(n) for n in ast.walk(parsed)
                    if isinstance(n, (ast.Import, ast.ImportFrom))],
    }

# Explicit structural checks for the source-scope distinction in RESULTS.md.
fast = (HERE / 'fast.py').read_text(encoding='utf-8')
bdd = (HERE / 'bdd.py').read_text(encoding='utf-8')
metrics = (HERE / 'new_metrics_cipher.py').read_text(encoding='utf-8')
for anchor in ('a1', 'a2', 'a3'):
    assert f'swap_rows(buf{anchor[-1]}, s, {anchor})' in fast
assert 'deck1 = init_identity_deck()' in fast
assert 'deck2 = init_identity_deck()' in fast
assert 'template: Deck = [{i: self.TRUE} for i in range(N_SLOTS)]' in bdd
for anchor in ('A1', 'A2', 'A3'):
    assert f'to_swap[self.{anchor}], to_swap[s]' in bdd
assert "import dd.cudd as cudd_module" in bdd
assert 'deck  = list(range(DECK_SIZE))' in metrics
assert 'pivot_action_fn(deck, sel_idx, pivot_idx)' in metrics
assert 'deck = deck[r:] + deck[:r]' in metrics
corpus = ROOT / 'data/corpus.json'
assert hashlib.sha256(corpus.read_bytes()).hexdigest() == (
    '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276')
report = {
    'status': 'PASS', 'commit': COMMIT,
    'tree_sha256': hashlib.sha256((HERE / 'tree.json').read_bytes()).hexdigest(),
    'published_blob_paths': sorted(p for p, e in entries.items() if e['type'] == 'blob'),
    'checked_sources': checked,
    'scope': 'Three files inspected; remaining files inventoried only. No upstream execution or target fit.',
}
(HERE / 'audit.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print('PASS: three pinned source blobs verified; source structure checked; corpus unchanged.')
