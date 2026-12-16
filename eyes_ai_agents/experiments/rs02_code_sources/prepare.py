"""N72 source binding/report preparation, no source execution or corpus analysis."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    path = ROOT / 'results/rs02_code_sources.json'
    assert not path.exists()
    receipt = json.loads((ROOT / 'results/rs02_code_sources_receipt.json').read_text())
    sources, metadata = [], {}
    for r in receipt['requests']:
        assert r['status'] == 200 and r['error'] is None
        data = (ROOT / r['path']).read_bytes()
        assert len(data) == r['bytes'] and hashlib.sha256(data).hexdigest() == r['sha256']
        if r['kind'] == 'commit':
            item = json.loads(data)
            metadata[r['repo']] = {'commit': item['sha'], 'commit_author': item['commit']['author'], 'message': item['commit']['message']}
        else:
            sources.append({'id': r['id'], 'git_blob_sha1': hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest(),
                            'source_line_count': len(data.decode('utf-8-sig').splitlines())})
    files = [HERE / name for name in ('PROTOCOL.md', 'acquire.ps1', 'claims.json', 'prepare.py', 'check.py')]
    files += [ROOT / name for name in ('docs/RS02_creator_code_poro.md', 'docs/RS02_creator_code_other.md', 'results/rs02_code_sources_receipt.json')]
    files += [ROOT / r['path'] for r in receipt['requests']]
    result = {'status': 'FINISHED_PRIMARY_CODE_CONTEXT_REVIEW_AUDIT_PENDING',
              'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in files}, 'commit_metadata': metadata, 'sources': sources,
              'usable_Noita_constraints': 0, 'cipher_fits': 0, 'corpus_cells_analyzed': 0,
              'unavailable_local_paths': [r'E:\Noita Efforts\Claude lab\sources\gummikana\CardCreator\Source\deckviewer_app.cpp',
                                          r'E:\Noita Efforts\Claude lab\sources\gummikana\MemoBinTester\source\main.cpp',
                                          r'E:\Noita Efforts\Claude lab\sources\gummikana\CardBackGenerator\Source\procedural_triangles.cpp'],
              'local_path_error': 'File not found; preserved, not restored. Public commit-URL acquisition is a separate explicit source resolution.',
              'source_semantics': 'No remote source executed or imported. HTTPS hosting identity only, not full git-tree/Eyes creator authentication.'}
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('N72 source index', sha(path))
    for repo, item in metadata.items():
        print(repo, item['commit'], item['commit_author'])
    print('body_bytes', sum(r['bytes'] for r in receipt['requests']))


if __name__ == '__main__':
    main()
