"""N72 offline byte/URL/context and reviewed-boundary audit, no acquisition."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
REPOS = [('CardCreator', '9a141cc', ['Source/deckviewer_app.cpp']),
         ('MemoBinTester', 'f0b8570', ['source/main.cpp']),
         ('CardBackGenerator', '02f7bf1', ['Source/procedural_triangles.cpp']),
         ('poro', '70162ac', ['source/utils/random/random.cpp', 'source/utils/random/random.h'])]
DOCS = {'DOC_PORO': ('docs/RS02_creator_code_poro.md', '82fc126ece4d0182f3a7a56ff4a271721a57db5bc04e60f090ef76f0e40ce839'),
        'DOC_OTHER': ('docs/RS02_creator_code_other.md', '15e794ea35d6d0d40559fb8b6624d634438a9302ca3211baf693254f15f6d7d9')}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def body(record):
    data = (ROOT / record['path']).read_bytes()
    assert record['bytes'] == len(data) and hashlib.sha256(data).hexdigest() == record['sha256']
    return data


def check_receipt(receipt):
    assert receipt['status'] == 'FINISHED_BOUNDED_SOURCE_ACQUISITION' and len(receipt['requests']) <= 9
    records = {r['id']: r for r in receipt['requests']}
    assert len(records) == len(receipt['requests'])
    expected, texts, metadata = [], {}, {}
    for i, (repo, ref, paths) in enumerate(REPOS, 1):
        identity = f'M{i}'
        expected.append(identity)
        r = records[identity]
        assert (r['repo'], r['ref'], r['kind'], r['commit'], r['source_path']) == (repo, ref, 'commit', None, None)
        assert r['url'] == f'https://api.github.com/repos/gummikana/{repo}/commits/{ref}'
        if r['path']:
            data = body(r)
        if r['status'] != 200:
            continue
        data = json.loads(data)
        commit = data['sha']
        assert len(commit) == 40 and all(c in '0123456789abcdef' for c in commit) and commit.startswith(ref)
        metadata[repo] = {'commit': commit, 'commit_author': data['commit']['author'], 'message': data['commit']['message']}
        for j, source_path in enumerate(paths, 1):
            identity = f'S{i}-{j}'
            expected.append(identity)
            r = records[identity]
            assert (r['repo'], r['ref'], r['kind'], r['commit'], r['source_path']) == (repo, ref, 'source', commit, source_path)
            assert r['url'] == f'https://raw.githubusercontent.com/gummikana/{repo}/{commit}/{source_path}'
            if r['path']:
                data = body(r)
            if r['status'] == 200:
                assert r['error'] is None and r['final_url'] == r['url']
                texts[identity] = data.decode('utf-8-sig').splitlines()
    assert list(records) == expected and len(expected) == 9
    for key, (path, expected_hash) in DOCS.items():
        assert sha(ROOT / path) == expected_hash
        texts[key] = (ROOT / path).read_text(encoding='utf-8-sig').splitlines()
    return records, texts, metadata


def validate_claims(claims, texts):
    assert claims['usable_Noita_constraints'] == [] and claims['Eyes_creator_authenticated'] is False
    assert claims['inherited_cipher_premises'] == []
    assert claims['source_line_coordinates'] == 'one-based inclusive source-line intervals, not ciphertext positions'
    assert [claim['id'] for claim in claims['claims']] == [f'C{i:02}' for i in range(1, 7)]
    matches = 0
    for i, claim in enumerate(claims['claims']):
        assert claim['classification'] == ('REVIEW_BOUNDARY_ONLY' if i == 5 else 'VERIFIED_SOURCE_ONLY')
        assert claim['finding'].strip() and claim['boundary'].strip() and claim['contexts']
        for context in claim['contexts']:
            assert context['source'] in texts
            lines = texts[context['source']]
            first, last = context['first_line'], context['last_line']
            assert 1 <= first <= last <= len(lines)
            joined = '\n'.join(lines[first - 1:last])
            assert context['needles'] and all(needle in joined for needle in context['needles'])
            matches += len(context['needles'])
    return matches


def negatives(claims, texts, records):
    names = []
    def reject(name, function):
        try:
            function()
        except AssertionError:
            names.append(name)
            return
        raise AssertionError(name + ' accepted')
    reject('bad_body_hash', lambda: body(records['S1-1'] | {'sha256': '0' * 64}))
    changed = copy.deepcopy(claims)
    changed['claims'][0]['contexts'][0]['source'] = 'UNACQUIRED_SOURCE'
    reject('bad_source_id', lambda: validate_claims(changed, texts))
    changed_quote = copy.deepcopy(claims)
    changed_quote['claims'][0]['contexts'][0]['needles'] = ['THE EYES USE THIS CIPHER']
    reject('invented_quote', lambda: validate_claims(changed_quote, texts))
    reject('invented_cipher_constraint', lambda: validate_claims(claims | {'usable_Noita_constraints': ['Park-Miller Eyes key']}, texts))
    reject('unsupported_creator_authentication', lambda: validate_claims(claims | {'Eyes_creator_authenticated': True}, texts))
    reject('inherited_cipher_premise', lambda: validate_claims(claims | {'inherited_cipher_premises': ['all position schedules excluded']}, texts))
    return names


def main():
    path = ROOT / 'results/rs02_code_sources.json'
    result = json.loads(path.read_text())
    for name, h in result['hashes'].items():
        assert sha(ROOT / name) == h
    receipt = json.loads((ROOT / 'results/rs02_code_sources_receipt.json').read_text())
    records, texts, metadata = check_receipt(receipt)
    claims = json.loads((HERE / 'claims.json').read_text())
    matches = validate_claims(claims, texts)
    assert result['commit_metadata'] == metadata and len(result['sources']) == 5
    for entry in result['sources']:
        data = body(records[entry['id']])
        assert entry['git_blob_sha1'] == hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        assert entry['source_line_count'] == len(texts[entry['id']])
    assert result['usable_Noita_constraints'] == result['cipher_fits'] == result['corpus_cells_analyzed'] == 0
    output = ROOT / 'results/rs02_code_sources_audit.json'
    assert not output.exists()
    output.write_text(json.dumps({'status': 'PASS_BOUNDED_SOURCE_CONTEXT_AND_NONPROMOTION_AUDIT_NOT_CIPHER_EVIDENCE',
                                 'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'requests': len(records),
                                 'source_files': 5, 'claims': 6, 'literal_context_needles': matches,
                                 'negative_fixtures': negatives(claims, texts, records),
                                 'scope': 'Cached bytes, commit URLs, literal source contexts and reviewed nonpromotion boundaries. Not independent git-tree/creator authentication, full repository history, compiler behavior or Eyes cipher/meaning.'}, indent=2) + '\n')
    print('PASS N72 offline source audit', sha(output), flush=True)


if __name__ == '__main__':
    main()
