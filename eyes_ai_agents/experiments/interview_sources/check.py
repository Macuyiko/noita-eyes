"""N64 independent offline source/quote/context/scope audit; no HTTP or acquirer import."""
import copy
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QUERIES = [
    'Eggplant Into the Depths Noita Part 5 Petri Olli transcript',
    'Noita developer AMA eye messages Petri Purho original answers',
    'Noita Petri Purho Olli Harjola interview secrets eye puzzle transcript',
    'Noita eye puzzle developer original statement interview 2026',
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize(raw):
    text = raw.decode('utf-8', errors='replace')
    text = re.sub(r'<!--.*?-->', ' ', text, flags=re.S)
    text = re.sub(r'<(script|style|noscript)\b[^>]*>.*?</\1\s*>', ' ', text, flags=re.S | re.I)
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', text)).split())


def quote_context(text, quote):
    assert quote and quote in text
    begin = text.index(quote)
    lo, hi = max(0, begin - 160), min(len(text), begin + len(quote) + 160)
    context = text[lo:hi]
    assert quote in context
    return {'quote': quote, 'quote_interval': [begin, begin + len(quote)],
            'context_interval': [lo, hi], 'context_sha256': hashlib.sha256(context.encode()).hexdigest()}


def check_context(text, quote, context):
    assert quote and quote in context and context in text


def admission(source, claim):
    if claim['usable_constraint']:
        assert source['available'] and source['primary']
        assert claim['speaker'] in source['speakers']
        assert claim['subject'] == 'eyes' and 'eyes' in source['subjects']
        assert claim['medium'] in ('published_developer_text', 'published_transcript')
        assert claim['medium'] == source['medium']
        assert claim['interpretation'] == 'stated_constraint_not_exclusion'
    if claim.get('interpretation') == 'cipher_exclusion':
        assert source['mechanical_proof']


def independence(groups, claimed):
    assert claimed == len(set(groups))


def tests():
    accepted = quote_context('prefix A stated test passage. suffix', 'A stated test passage.')
    assert accepted['quote_interval'] == [7, 29]
    source = {'available': True, 'primary': True, 'speakers': ['Test developer'],
              'subjects': ['eyes'], 'medium': 'published_developer_text', 'mechanical_proof': False}
    claim = {'usable_constraint': True, 'speaker': 'Test developer', 'subject': 'eyes',
             'medium': 'published_developer_text', 'interpretation': 'stated_constraint_not_exclusion'}
    admission(source, claim)
    negatives = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            negatives.append(name)
            return
        raise AssertionError(name + ' accepted')
    def wrong_hash():
        assert hashlib.sha256(b'original').hexdigest() == hashlib.sha256(b'changed').hexdigest()
    reject('wrong_hash', wrong_hash)
    reject('invented_quote', lambda: quote_context('available text', 'invented developer hint'))
    reject('missing_context', lambda: check_context('the original quote and context', 'quote', 'another quote context'))
    reject('speaker_confusion', lambda: admission(source, claim | {'speaker': 'Interview host'}))
    reject('subject_confusion', lambda: admission(source, claim | {'subject': 'general_game_design'}))
    reject('duplicated_independence', lambda: independence(['episode', 'episode', 'episode'], 3))
    reject('description_as_dialogue', lambda: admission(source | {'medium': 'description'}, claim))
    reject('unknown_as_exclusion', lambda: admission(source | {'available': False},
           claim | {'usable_constraint': False, 'interpretation': 'cipher_exclusion'}))
    return negatives


def main():
    negatives = tests()
    discovery = json.loads((HERE / 'discovery.json').read_text())
    assert [x['id'] for x in discovery['queries']] == [1, 2, 3, 4]
    assert [x['query'] for x in discovery['queries']] == QUERIES
    receipt_paths = sorted(HERE.glob('receipt_*.json'))
    assert [p.name for p in receipt_paths] == ['receipt_1.json', 'receipt_2.json', 'receipt_3.json', 'receipt_4.json']
    entries, hashes = [], {}
    for path in receipt_paths:
        receipt = json.loads(path.read_text())
        assert receipt['schema'] == 'eyes-interview-source-receipt-v1'
        for name, h in receipt['hashes'].items():
            assert sha(ROOT / name) == h
            hashes[name] = h
        entries.extend(receipt['acquisitions'])
        hashes[path.relative_to(ROOT).as_posix()] = sha(path)
    assert [x['id'] for x in entries] == [f'A{i:02}' for i in range(1, 11)]
    raw, normalized = {}, {}
    for item in entries:
        assert item['url'].startswith('https://')
        for redir in item['redirects']:
            assert redir['from'].startswith('https://') and redir['to'].startswith('https://')
        if item['body']:
            path = ROOT / item['body']
            assert sha(path) == item['body_sha256'] and path.stat().st_size == item['body_bytes'] <= 10 * 1024 * 1024
            assert item['complete_body']
            raw[item['id']] = path.read_bytes()
            normalized[item['id']] = normalize(raw[item['id']])
        else:
            assert item['id'] == 'A01' and item['status'] is None and not item['complete_body']
            assert 'CERTIFICATE_VERIFY_FAILED' in item['error'] and item['body_bytes'] == 0
    by_id = {x['id']: x for x in entries}
    assert by_id['A01']['url'] == by_id['A06']['url']
    assert all(by_id[x]['status'] == 200 for x in ('A02', 'A03', 'A04', 'A06', 'A07', 'A08', 'A09'))
    assert by_id['A05']['status'] == by_id['A10']['status'] == 403
    assert 'document.forms[0]' in raw['A02'].decode() and normalized['A02'] == 'Reddit'
    assert '<div id="root"></div>' in raw['A08'].decode() and normalized['A08'] == 'Libsyn Podcast Player'
    assert b'NoitaSourceResearch' in (HERE / 'acquire_windows.ps1').read_bytes()
    # Default trust is a different valid implementation, not an insecure fallback.
    assert b'ServerCertificateCustomValidationCallback' not in (HERE / 'acquire_windows.ps1').read_bytes()
    assert b'_create_unverified_context' not in (HERE / 'acquire.py').read_bytes()
    assert 'http://feeds.libsyn.com/130245/rss' in raw['A06'].decode()
    assert by_id['A07']['url'] == 'https://feeds.libsyn.com/130245/rss'
    assert by_id['A08']['url'] in raw['A06'].decode()
    feed = ET.fromstring(raw['A07'])
    items = [x for x in feed.findall('./channel/item') if x.findtext('title') == 'Into the Depths: Noita - Part 5']
    assert len(items) == 1
    episode = items[0]
    ns = {'i': 'http://www.itunes.com/dtds/podcast-1.0.dtd', 'l': 'https://rss.libsyn.com/ns.xml'}
    assert episode.findtext('link') == by_id['A06']['url']
    assert episode.findtext('l:item-id', namespaces=ns) == '14623841'
    assert episode.findtext('i:duration', namespaces=ns) == '02:01:21'
    assert episode.findtext('pubDate') == 'Fri, 29 May 2020 22:22:09 +0000'
    assert all('transcript' not in tag.tag.lower() for tag in episode.iter())
    assert 'transcript' not in ET.tostring(episode, encoding='unicode').lower()
    description = normalize(episode.findtext('description').encode())
    assert 'Petri Purho and Olli Harjola' in description
    assert 'We discuss the influence of magic on its design' in normalized['A06']
    assert 'Hi, I\'m Petri Purho.' in normalized['A03']
    assert 'Nolla programmer Petri Purho' in normalized['A04']
    claims_path = HERE / 'claims.json'
    claims = json.loads(claims_path.read_text())
    assert claims['status'] == 'NO_USABLE_EYES_CONSTRAINT_ADMITTED'
    assert claims['cipher_fits'] == claims['language_fits'] == claims['corpus_cells_evaluated'] == 0
    expected = ['UNKNOWN_UNAVAILABLE', 'UNKNOWN_UNAVAILABLE', 'ORIGINAL_ATTRIBUTED_DESIGN_INTERVIEW',
                'ORIGINAL_ATTRIBUTED_DESIGN_INTERVIEW', 'UNKNOWN_UNAVAILABLE', 'PRIMARY_EPISODE_METADATA_ONLY',
                'PRIMARY_EPISODE_METADATA_ONLY', 'PLAYER_SHELL_DIALOGUE_UNKNOWN', 'SECONDARY_CITATION_INDEX', 'UNKNOWN_UNAVAILABLE']
    assert [x['id'] for x in claims['claims']] == [f'C{i:02}' for i in range(1, 11)]
    assert [x['classification'] for x in claims['claims']] == expected
    assert [x['source'] for x in claims['claims']] == [f'A{i:02}' for i in range(1, 11)]
    quotations = []
    for claim in claims['claims']:
        assert claim['usable_constraint'] is False
        for quote in claim['quotes']:
            text = normalized[claim['source']]
            quotations.append({'claim': claim['id'], 'source': claim['source'], **quote_context(text, quote)})
    groups = claims['source_groups']
    assert set(groups) == set(by_id)
    assert {groups[x] for x in ('A01', 'A06', 'A07', 'A08')} == {'eggplant_episode'}
    independence(list(groups.values()), 7)
    lead = claims['uninspected_next_lead']
    assert lead['source'] == 'A09' and lead['url'] in raw['A09'].decode()
    assert lead['status'] == 'PRIMARY_LINK_ONLY_CONTENT_AND_ATTRIBUTION_UNINSPECTED'
    assert '/r/Games/comments/d7cqjz/' in raw['A09'].decode()
    assert by_id['A10']['url'] == 'https://www.reddit.com/r/Games/comments/d7cqjz.json?limit=500&raw_json=1'
    corpus = ROOT / 'data/corpus.json'
    assert sha(corpus) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    for name in ('claims.json', 'check.py', 'views.py', 'views.json', 'views_2.json', 'views_3.json', 'views_4.json'):
        path = HERE / name
        hashes[path.relative_to(ROOT).as_posix()] = sha(path)
    hashes['data/corpus.json'] = sha(corpus)
    # Legacy failure is preserved, not relabelled by the new Windows success.
    legacy = ROOT / 'experiments/construction_sources/resources/receipt.json'
    old = json.loads(legacy.read_text())
    original = next(x for x in old['requests'] if x['id'] == 'A09')
    assert original['status'] is None and 'CERTIFICATE_VERIFY_FAILED' in original['error']
    hashes[legacy.relative_to(ROOT).as_posix()] = sha(legacy)
    result = {'status': 'PASS_SOURCE_CONTEXT_AND_PROVENANCE_BOUNDARY_AUDIT_NOT_SOLUTION',
              'hashes': hashes, 'queries': 4, 'explicit_acquisitions': 10, 'saved_bodies': 9,
              'saved_bytes': sum(x['body_bytes'] for x in entries), 'usable_eyes_constraints': 0,
              'independently_confirmed_eyes_constraints': 0, 'source_chain_groups_not_confirmations': 7,
              'quotation_checks': quotations, 'negative_fixtures': negatives,
              'scope': 'Byte/hash/quote/metadata/source-chain and reviewed classification guards. No audio/dialogue verification, automated author authentication, exhaustive transcript search, cipher fit or exclusion.'}
    output = ROOT / 'results/interview_sources_audit.json'
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N64 offline source audit', sha(output), 'quotations', len(quotations))


if __name__ == '__main__':
    main()
