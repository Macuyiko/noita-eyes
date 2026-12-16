"""Cache pinned GAP source as data, never execute/install foreign code."""
import datetime
import hashlib
import json
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = 'd156c77517883c8fc4f58d5e8f601a4bc9de8844'
FILES = ('data/gps1.g', 'lib/cohorts.grp', 'lib/primitiv.gi', 'lib/primitiv.gd',
         'lib/primitiv.grp', 'doc/prim.xml', 'LICENSE', 'README.md', 'PackageInfo.g')


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Noita-evidence-audit/1.0'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read(), response.geturl()


def main():
    folder = HERE / 'resources'
    folder.mkdir(exist_ok=True)
    output = folder / 'receipt.json'
    assert not output.exists(), 'Preserve original source acquisition receipt'
    report = {'schema': 'eyes-prime-group-source-receipt-v1', 'commit': COMMIT,
              'retrieved_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'trust_boundary': 'External mathematical classification source, not independent proof of completeness or Noita authorship.',
              'files': {}, 'status': 'ACQUIRING'}
    try:
        url = f'https://api.github.com/repos/gap-packages/primgrp/git/trees/{COMMIT}?recursive=1'
        tree_bytes, tree_url = fetch(url)
        tree = json.loads(tree_bytes)
        assert tree['truncated'] is False
        paths = {entry['path']: entry for entry in tree['tree'] if entry['type'] == 'blob'}
        report['tree'] = {'url': tree_url, 'sha256': hashlib.sha256(tree_bytes).hexdigest(), 'tree_sha': tree['sha']}
        (folder / 'tree.json').write_bytes(tree_bytes)
        for path in FILES:
            url = f'https://raw.githubusercontent.com/gap-packages/primgrp/{COMMIT}/{path}'
            raw, resolved = fetch(url)
            blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            assert blob == paths[path]['sha'] and len(raw) == paths[path]['size']
            name = path.replace('/', '__')
            destination = folder / name
            assert not destination.exists(), path
            destination.write_bytes(raw)
            report['files'][path] = {'cache': name, 'url': resolved, 'bytes': len(raw),
                                     'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha1': blob}
        report['status'] = 'CACHED'
    except Exception as error:
        report['status'] = 'UNKNOWN_SOURCE_ACQUISITION'
        report['error'] = f'{type(error).__name__}: {error}'
        raise
    finally:
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Cached', len(report['files']), 'pinned source files; foreign code NOT executed')


if __name__ == '__main__':
    main()
