"""N74 offline metadata and conventional-alphabet index; no source requests."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        prop = attrs.get('itemprop')
        kind = 'itemprop'
        if prop is None:
            prop = attrs.get('property')
            kind = 'property'
        if prop in ('name', 'identifier', 'uploadDate', 'datePublished', 'duration', 'url', 'og:title', 'og:video:url'):
            value = attrs.get('content', attrs.get('href'))
            if value is not None:
                self.items.append({'tag': tag, 'property': f'{kind}:{prop}', 'value': value})


def alphabet(key):
    prefix = ''.join(dict.fromkeys(key))
    alphabet = prefix + ''.join(c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in prefix)
    return {'key': key, 'prefix': prefix, 'alphabet': alphabet, 'length': len(alphabet),
            'A_position': alphabet.index('A'), 'A_count': alphabet.count('A')}


def main():
    path = ROOT / 'results/trailer_altar_sources.json'
    assert not path.exists()
    extraction_path = ROOT / 'results/trailer_altar_sources_extraction.json'
    extraction = json.loads(extraction_path.read_text())
    initial_path = ROOT / 'results/trailer_altar_sources_receipt.json'
    follow_path = ROOT / 'results/trailer_altar_sources_followup_receipt.json'
    initial = json.loads(initial_path.read_text())
    follow = json.loads(follow_path.read_text())
    requests = initial['requests'] + follow['requests']
    assert len(requests) == 4
    metadata = []
    for r in requests:
        assert r['status'] == 200 and r['error'] is None
        body = ROOT / r['path']
        assert sha(body) == r['sha256'] and body.stat().st_size == r['bytes']
        if r['id'] in ('A03', 'A04'):
            parser = Metadata()
            parser.feed(body.read_text(encoding='utf-8-sig'))
            metadata.append({'id': r['id'], 'url': r['url'], 'items': parser.items})
    names = ('PROTOCOL.md', 'FOLLOWUP.md', 'acquire.ps1', 'followup.ps1', 'prepare.py', 'inspect.py', 'finish.py',
             'check.py', 'claims.json', 'selection.json', 'extraction_failure.json', 'document_blocks.txt')
    files = [HERE / name for name in names]
    files += [initial_path, follow_path, extraction_path]
    files += [ROOT / r['path'] for r in requests]
    files += [ROOT / image['path'] for image in extraction['images'] if image['path']]
    result = {'status': 'FINISHED_BOUNDED_ALTAR_CONTEXT_REVIEW_AUDIT_PENDING',
              'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in files},
              'requests': 4, 'body_bytes': sum(r['bytes'] for r in requests), 'html_blocks': len(extraction['blocks']),
              'nonempty_blocks': sum(bool(b['text']) for b in extraction['blocks']), 'embedded_images': len(extraction['images']),
              'visually_inspected_images': [4, 5], 'upstream_metadata': metadata,
              'keyed_alphabet_checks': [alphabet(key) for key in ('BDMAGICK', 'BDMGICK')],
              'reporting_resolution': {'original_extractor_exit': 1, 'original_failure_preserved': True,
                                       'separate_readonly_command': 'uv run --no-project python -X utf8 -B experiments/trailer_altar_sources/inspect.py',
                                       'separate_readonly_command_exit': 0, 'saved_extraction_independent_audit_required': True},
              'cipher_cells_analyzed': 0, 'language_key_seed_fits': 0, 'usable_Eyes_constraints': [],
              'original_frame_authenticated': False, 'missing_A_alphabet_established': False, 'video_downloaded_or_played': False}
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('N74 index', sha(path))
    print(json.dumps(metadata, ensure_ascii=True, indent=2))
    print(json.dumps(result['keyed_alphabet_checks'], indent=2))
    print('bytes', result['body_bytes'], 'blocks', result['html_blocks'], 'nonempty', result['nonempty_blocks'])


if __name__ == '__main__':
    main()
