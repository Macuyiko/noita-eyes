"""Recheck only the needed N04 target certificate, never overwrite old audits."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.exact_affine.check import determinant_audit, extract, WINDOWS


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    output = ROOT / 'results/prime_degree_group_dependency.json'
    assert not output.exists(), 'Run the fixed deterministic certificate recheck only once'
    source = ROOT / 'results/exact_affine_pruned.json'
    old_audit = ROOT / 'results/exact_affine_pruned_audit.json'
    assert sha(source) == 'c41fcf18c6ef7d5c40b1ad1c32d0d57064d4ba5905b8509469eb033348f8338a'
    assert sha(old_audit) == '65f18caea5e0cbbf6bff71504cc813256c271e05a6bf6c62a9ef37586e109b2c'
    report = json.loads(source.read_text())
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    prior = json.loads(old_audit.read_text())
    assert prior['imported_checker_sha256'] == sha(ROOT / 'experiments/exact_affine/check.py')
    assert prior['checker_sha256'] == sha(ROOT / 'experiments/exact_affine_pruned/check.py')
    assert prior['gate_passed'] and prior['dense_replayed'] == 8 and prior['sparse_replayed'] == 16
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert sum(map(len, corpus.values())) == 1036
    result = determinant_audit(extract(corpus))
    expected = prior['dataset_audits']['real']
    assert {k: v for k, v in result.items() if k != 'seconds'} == {k: v for k, v in expected.items() if k != 'seconds'}
    assert result['status'] == 'EXCLUSION_VERIFIED' and result['slope_triples_examined'] == 82 ** 3
    receipt = {'schema': 'eyes-prime-group-N04-dependency-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
               'windows': [list(w) for w in WINDOWS], 'result': result,
               'scope': 'Deterministic Cramer/DFS proof recheck of N04 target only; zero key fitting. Original artifacts unchanged.',
               'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in
                          (source, old_audit, corpus_path, ROOT / 'experiments/exact_affine/check.py',
                           ROOT / 'experiments/exact_affine_pruned/check.py', Path(__file__))}}
    output.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    assert sha(old_audit) == '65f18caea5e0cbbf6bff71504cc813256c271e05a6bf6c62a9ef37586e109b2c'
    print('N04 target proof recheck:', result)
    print('Dependency SHA256:', sha(output))


if __name__ == '__main__':
    main()
