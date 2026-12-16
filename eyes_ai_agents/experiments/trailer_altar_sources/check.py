"""N74 independent passive source/extraction/context audit; no producer import."""
import base64
import copy
import hashlib
import html
import json
import re
import struct
import zipfile
import io
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ID = '1lgedHSpcqYHQOAu8TcWW8lGggkLkf9rM_T582i0PTUI'
URLS = {'A01': f'https://docs.google.com/document/d/{ID}/export?format=txt',
        'A02': f'https://docs.google.com/document/d/{ID}/export?format=html',
        'A03': 'https://www.youtube.com/watch?v=ZBLoffoZLH8', 'A04': 'https://www.youtube.com/watch?v=mFKpfpwgTDs'}
CLASSES = ['HOSTED_COMPILATION_METADATA', 'PARTIAL_TRANSCRIPTION_NOT_COMPLETE_DECODING', 'DOCUMENT_HYPOTHESIS',
           'KEYED_ALPHABET_RECONSTRUCTION_HYPOTHESIS', 'UNAUTHENTICATED_REPORTED_CONVERSATION',
           'EXPLICITLY_QUALIFIED_SPECULATION', 'VISUAL_DOCUMENT_ASSETS_ONLY', 'SOURCE_INDEPENDENT_ALGEBRA_NOT_NOITA_KEY',
           'UPSTREAM_HOSTED_METADATA_NOT_FRAME_AUTHENTICATION']
REVIEWED_BLOCKS = [[3, 4], [47, 51, 53], [55, 77], [57, 59, 71, 73, 75, 90], [86], [118, 120]]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalized(text):
    return ' '.join(text.split())


def attrs(tag):
    return {name.lower(): html.unescape(double if double is not None and double != '' else single or '')
            for name, double, single in re.findall(r'''([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')''', tag)}


def check_body(record):
    body = (ROOT / record['path']).read_bytes()
    assert len(body) == record['bytes'] and hashlib.sha256(body).hexdigest() == record['sha256']
    return body


def literal_document(body):
    # The actually obtained export is plain HTML, not a ZIP. The unused ZIP
    # branch in the extractor is not silently claimed independently replayed.
    assert not zipfile.is_zipfile(io.BytesIO(body))
    text = body.decode('utf-8-sig')
    matches = list(re.finditer(r'<(p|h[1-6])\b[^>]*>(.*?)</\1\s*>', text, re.I | re.S))
    blocks = []
    for i, match in enumerate(matches):
        content = re.sub(r'<br\s*/?>', ' ', match[2], flags=re.I)
        content = html.unescape(re.sub(r'<[^>]*>', '', content))
        blocks.append({'index': i, 'tag': match[1].lower(), 'text': normalized(content)})
    images = []
    for i, match in enumerate(re.finditer(r'<img\b[^>]*>', text, re.I | re.S)):
        pairs = attrs(match[0])
        index = next((j for j, block in enumerate(matches) if block.start() <= match.start() < block.end()), None)
        assert index is not None
        data = re.fullmatch(r'data:image/(png|jpeg|gif|webp);base64,([A-Za-z0-9+/=\r\n]+)', pairs['src'])
        assert data is not None
        decoded = base64.b64decode(data[2], validate=True)
        assert len(decoded) <= 8 * 1024 ** 2
        h = hashlib.sha256(decoded).hexdigest()
        ext = 'jpg' if data[1] == 'jpeg' else data[1]
        path = HERE / 'assets' / f'image{i:03}.{ext}'
        assert path.read_bytes() == decoded
        pairs['src'] = f'EMBEDDED_DATA_SHA256:{h}'
        before = [b for b in blocks if b['index'] < index and b['text']][-3:]
        after = [b for b in blocks if b['index'] >= index and b['text']][:3]
        images.append({'index': i, 'block_index': index, 'attrs': pairs, 'path': path.relative_to(ROOT).as_posix(),
                       'sha256': h, 'bytes': len(decoded), 'mime': f'image/{data[1]}', 'nearby_blocks': before + after})
    assert len(images) <= 300 and sum(image['bytes'] for image in images) <= 50 * 1024 ** 2
    links = []
    for match in re.finditer(r'<a\b[^>]*>', text, re.I | re.S):
        pairs = attrs(match[0])
        if not pairs.get('href'):
            continue
        index = next((j for j, block in enumerate(matches) if block.start() <= match.start() < block.end()), None)
        assert index is not None
        url = pairs['href']
        parsed = urlparse(url)
        if parsed.netloc == 'www.google.com' and parsed.path == '/url':
            url = parse_qs(parsed.query).get('q', [url])[0]
        links.append({'index': len(links), 'block_index': index, 'url': url})
    return blocks, images, links


def literal_metadata(body):
    items = []
    for match in re.finditer(r'<(meta|link)\b[^>]*>', body.decode('utf-8-sig'), re.I | re.S):
        pairs = attrs(match[0])
        kind = 'itemprop' if 'itemprop' in pairs else 'property'
        prop = pairs.get(kind)
        if prop in ('name', 'identifier', 'uploadDate', 'datePublished', 'duration', 'url', 'og:title', 'og:video:url'):
            value = pairs.get('content', pairs.get('href'))
            if value is not None:
                items.append({'tag': match[1].lower(), 'property': f'{kind}:{prop}', 'value': value})
    return items


def literal_alphabet(key):
    output = []
    for char in key + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        if char not in output:
            output.append(char)
    prefix = ''.join(output[:len(set(key))])
    alphabet = ''.join(output)
    return {'key': key, 'prefix': prefix, 'alphabet': alphabet, 'length': len(alphabet),
            'A_position': alphabet.index('A'), 'A_count': alphabet.count('A')}


def check_alphabet(record):
    assert record == literal_alphabet(record['key'])
    assert len(record['alphabet']) == 26 and sorted(record['alphabet']) == list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    assert record['A_count'] == 1


def validate_claims(claims, blocks):
    assert claims['coordinates'] == 'zero-based HTML block indices Pnnn, not cipher positions'
    assert claims['missing_A_alphabet_established'] is False and claims['Eyes_mechanism_established'] is False
    assert claims['original_frame_authenticated'] is False and claims['usable_Eyes_constraints'] == []
    assert [c['id'] for c in claims['claims']] == [f'C{i:02}' for i in range(1, 10)]
    for i, claim in enumerate(claims['claims']):
        assert claim['classification'] == CLASSES[i] and claim['finding'].strip() and claim['boundary'].strip()
        if i < 6:
            assert claim['blocks'] == REVIEWED_BLOCKS[i], 'Reviewed qualifying context may not be cropped'
            context = ' '.join(blocks[j]['text'] for j in claim['blocks'])
            assert claim['needles'] and all(needle in context for needle in claim['needles'])
    assert claims['claims'][6]['selected_images'] == [4, 5]
    assert claims['claims'][7]['literal_keys'] == ['BDMAGICK', 'BDMGICK']
    assert claims['claims'][8]['sources'] == ['A03', 'A04']


def negatives(record, claims, blocks, alphabet):
    output = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            output.append(name)
            return
        raise AssertionError(name + ' accepted')
    reject('bad_body_hash', lambda: check_body(record | {'sha256': '0' * 64}))
    bad = copy.deepcopy(claims)
    bad['claims'][0]['needles'] = ['THE EYES KEY IS THIS ALPHABET']
    reject('invented_quote', lambda: validate_claims(bad, blocks))
    cropped = copy.deepcopy(claims)
    cropped['claims'][3]['blocks'].remove(90)
    reject('cropped_qualification', lambda: validate_claims(cropped, blocks))
    promoted = copy.deepcopy(claims)
    promoted['claims'][2]['classification'] = 'AUTHENTICATED_SHUFFLE_INSTRUCTION'
    reject('hypothesis_promoted_to_observation', lambda: validate_claims(promoted, blocks))
    truncated = alphabet | {'alphabet': alphabet['alphabet'].replace('A', ''), 'length': 25, 'A_position': None, 'A_count': 0}
    reject('missing_A_key_as_missing_alphabet', lambda: check_alphabet(truncated))
    reject('document_image_as_Noita_key', lambda: validate_claims(claims | {'Eyes_mechanism_established': True, 'original_frame_authenticated': True}, blocks))
    return output


def main():
    result_path = ROOT / 'results/trailer_altar_sources.json'
    r = json.loads(result_path.read_text())
    assert r['status'] == 'FINISHED_BOUNDED_ALTAR_CONTEXT_REVIEW_AUDIT_PENDING'
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    initial = json.loads((ROOT / 'results/trailer_altar_sources_receipt.json').read_text())
    followup = json.loads((ROOT / 'results/trailer_altar_sources_followup_receipt.json').read_text())
    records = initial['requests'] + followup['requests']
    assert [record['id'] for record in records] == ['A01', 'A02', 'A03', 'A04']
    bodies = {}
    for record in records:
        assert record['url'] == URLS[record['id']] and record['status'] == 200 and record['error'] is None
        assert urlparse(record['final_url']).scheme == 'https'
        bodies[record['id']] = check_body(record)
    assert r['requests'] == len(records) == 4 and r['body_bytes'] == sum(map(len, bodies.values()))
    extraction = json.loads((ROOT / 'results/trailer_altar_sources_extraction.json').read_text())
    blocks, images, links = literal_document(bodies['A02'])
    assert extraction['blocks'] == blocks and extraction['images'] == images and extraction['links'] == links
    assert extraction['mode'] == 'plain_HTML' and extraction['zip_members'] == []
    assert extraction['html_source_sha256'] == hashlib.sha256(bodies['A02']).hexdigest()
    assert r['html_blocks'] == len(blocks) == 129 and r['nonempty_blocks'] == sum(bool(b['text']) for b in blocks)
    assert r['embedded_images'] == len(images) == 17 and r['visually_inspected_images'] == [4, 5]
    # All nonempty HTML blocks must also occur sequentially in the independent TXT export.
    text = normalized(bodies['A01'].decode('utf-8-sig'))
    at = 0
    for block in blocks:
        if block['text']:
            position = text.find(block['text'], at)
            assert position >= 0, f"TXT/HTML source mismatch at block{block['index']}"
            at = position + len(block['text'])
    by_block = {}
    for image in images:
        by_block.setdefault(image['block_index'], []).append(image['index'])
    readable = []
    for block in blocks:
        if block['index'] in by_block:
            readable.append('IMAGES ' + ','.join(map(str, by_block[block['index']])))
        if block['text']:
            readable.append(f"P{block['index']:03}: {block['text']}")
    assert (ROOT / extraction['readable_path']).read_text(encoding='utf-8') == '\n'.join(readable) + '\n'
    assert sha(ROOT / extraction['readable_path']) == extraction['readable_sha256']
    selection = json.loads((HERE / 'selection.json').read_text())
    assert selection['selected_image_indices'] == [4, 5]
    assert sorted(selection['selected_image_indices'] + selection['uninspected_image_indices']) == list(range(17))
    for item in selection['contexts']:
        assert images[item['image_index']]['block_index'] > item['before_block']
        assert images[item['image_index']]['block_index'] < item['after_block']
        for side in ('before', 'after'):
            source = blocks[item[f'{side}_block']]['text']
            if f'{side}_text' in item:
                assert source == item[f'{side}_text']
            else:
                assert source.startswith(item[f'{side}_text_prefix'])
    dimensions = []
    for i in (4, 5):
        data = (ROOT / images[i]['path']).read_bytes()
        assert data.startswith(b'\x89PNG\r\n\x1a\n')
        dimensions.append({'image_index': i, 'width_height': list(struct.unpack('>II', data[16:24])), 'sha256': sha(ROOT / images[i]['path'])})
    assert [link['url'] for link in links if link['url'].startswith('https://')] == [URLS['A03'], URLS['A04']]
    metadata = [{'id': identity, 'url': URLS[identity], 'items': literal_metadata(bodies[identity])} for identity in ('A03', 'A04')]
    assert r['upstream_metadata'] == metadata
    assert [item['key'] for item in r['keyed_alphabet_checks']] == ['BDMAGICK', 'BDMGICK']
    for item in r['keyed_alphabet_checks']:
        check_alphabet(item)
    claims = json.loads((HERE / 'claims.json').read_text())
    validate_claims(claims, blocks)
    failure = json.loads((HERE / 'extraction_failure.json').read_text())
    assert failure['exit_code'] == 1 and failure['error_type'] == 'UnicodeEncodeError'
    resolution = r['reporting_resolution']
    assert resolution['original_extractor_exit'] == 1 and resolution['original_failure_preserved'] is True
    assert resolution['separate_readonly_command_exit'] == 0 and '-X utf8' in resolution['separate_readonly_command']
    assert r['cipher_cells_analyzed'] == r['language_key_seed_fits'] == 0 and r['usable_Eyes_constraints'] == []
    assert r['original_frame_authenticated'] is r['missing_A_alphabet_established'] is r['video_downloaded_or_played'] is False
    output = ROOT / 'results/trailer_altar_sources_audit.json'
    assert not output.exists()
    report = {'status': 'PASS_SAVED_EXTRACTION_AND_BOUNDED_CONTEXT_AUDIT_NOT_SHUFFLE_OR_MISSING_A_EVIDENCE',
              'result_sha256': sha(result_path), 'checker_sha256': sha(__file__), 'requests': 4, 'body_bytes': r['body_bytes'],
              'HTML_blocks': len(blocks), 'nonempty_blocks': r['nonempty_blocks'], 'embedded_images_verified': len(images),
              'visually_inspected': dimensions, 'claims': 9, 'keyed_alphabet_checks': r['keyed_alphabet_checks'],
              'negative_fixtures': negatives(records[0], claims, blocks, r['keyed_alphabet_checks'][1]),
              'original_extractor_exit': 1, 'resolution': 'Independent saved-data audit and separately successful read-only UTF8 reporter; original failure unchanged',
              'scope': 'TXT/HTML blocks, passive embedded assets, contexts and metadata plus literal A-Z arithmetic. Not glyph-to-Latin proof, creator/video-frame authentication, Eyes mechanism/meaning, or independent human review.'}
    output.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS N74 independent saved-extraction/context audit', sha(output), flush=True)


if __name__ == '__main__':
    main()
