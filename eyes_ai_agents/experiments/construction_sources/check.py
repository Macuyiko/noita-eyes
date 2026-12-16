"""Independent OFFLINE N51 receipt/quotation checks, not author-intent certification.

Does not import acquirers/normalizer, access the network or perform cipher fits.
"""
import copy
import hashlib
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = HERE / 'resources'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compact(value):
    return ' '.join(value.split())


class Content(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocked = []
        self.words = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style'}:
            self.blocked.append(tag)
        if tag == 'a':
            self.links.append(dict(attrs).get('href'))

    def handle_endtag(self, tag):
        if self.blocked and self.blocked[-1] == tag:
            self.blocked.pop()

    def handle_data(self, data):
        if not self.blocked:
            self.words.append(data.strip())


def html(value):
    parser = Content()
    parser.feed(value)
    return compact(' '.join(parser.words)), parser.links


def verify_file(path, expected, length=None):
    path = ROOT / path
    assert path.is_relative_to(ROOT)
    assert sha(path) == expected, str(path)
    if length is not None:
        assert path.stat().st_size == length


def quote_check(text, quote, context):
    text, quote, context = map(compact, (text, quote, context))
    assert quote and context and quote in text and context in text
    start = text.index(quote)
    context_start = text.index(context)
    assert abs(start - context_start) <= 1100, 'Context is not local to quote'
    return {'normalized_char_interval': [start, start + len(quote)],
            'quote': quote, 'surrounding_normalized_text': text[max(0, start - 180): start + len(quote) + 180]}


EXPECTED_CLASSES = {
    'C01': 'PRIMARY_TEXT/ARTIFACT', 'C02': 'PRIMARY_TEXT/ARTIFACT',
    'C03': 'SECONDARY_ONLY', 'C04': 'PRIMARY_LINK_ONLY',
    'C05': 'SECONDARY_ONLY', 'C06': 'SECONDARY_ONLY', 'C07': 'SECONDARY_ONLY',
    'C08': 'SECONDARY_ONLY', 'C09': 'UNKNOWN_UNAVAILABLE',
    'C10': 'PRIMARY_TEXT/ARTIFACT', 'C11': 'SECONDARY_ONLY',
}


def classification_check(claims):
    assert len(claims) == len(EXPECTED_CLASSES)
    assert {c['id']: c['classification'] for c in claims} == EXPECTED_CLASSES
    assert all(c['usable_cipher_constraint'] is False for c in claims)
    assert all(c['sources'] and c['chain'] and c['interpretation'] and c['date_context'] for c in claims)


def rejected(call):
    try:
        call()
    except AssertionError:
        return
    raise AssertionError('Negative fixture was accepted')


def main():
    first = json.loads((RES / 'receipt.json').read_text(encoding='utf-8'))
    last = json.loads((RES / 'api_receipt.json').read_text(encoding='utf-8'))
    discovery = json.loads((HERE / 'discovery.json').read_text(encoding='utf-8'))
    claims = json.loads((HERE / 'claims.json').read_text(encoding='utf-8'))
    assert sha(RES / 'receipt.json') == '41530d14d70e09547ec3fb375e5aab3eb55b996892707eb6e4eba0357362c13e'
    assert sha(RES / 'api_receipt.json') == '69a68276ee44c327862fa67adb0ed35e9e2e7e4b5675a45e5a4f3c87e21d0a47'
    assert first['protocol_sha256'] == sha(HERE / 'PROTOCOL.md')
    assert first['discovery_sha256'] == sha(HERE / 'discovery.json')
    assert first['acquirer_sha256'] == sha(HERE / 'acquire.py')
    assert last['acquirer_sha256'] == sha(HERE / 'acquire_api.py')
    assert last['prior_receipt_sha256'] == sha(RES / 'receipt.json')
    protocol = (HERE / 'PROTOCOL.md').read_text(encoding='utf-8')
    assert len(discovery['queries']) == 8
    assert [q['id'] for q in discovery['queries']] == list(range(1, 9))
    assert all('`' + q['query'] + '`' in protocol for q in discovery['queries'])
    assert first['tool_page_acquisitions'] == discovery['tool_page_acquisitions']
    assert len(first['tool_page_acquisitions']) == 1
    assert first['explicit_acquisitions_used'] == 9 and last['explicit_acquisitions_used'] == 12
    requests = first['requests'] + last['requests']
    assert [r['id'] for r in requests] == [f'A{i:02}' for i in range(2, 13)]
    records = {r['id']: r for r in requests}
    texts, bodies = {}, {}
    for r in requests:
        assert r['method'] == 'GET' and len(r['redirects']) <= 3
        assert datetime.fromisoformat(r['retrieved_utc']).tzinfo is not None
        if 'path' not in r:
            assert r['id'] == 'A09' and r['status'] is None and not r['body_complete']
            assert 'SSLCertVerificationError' in r['error']
            continue
        verify_file(r['path'], r['sha256'], r['bytes'])
        assert r['body_complete'] and r['bytes'] <= 4_000_000
        assert r['status'] == (403 if r['id'] == 'A05' else 200)
        body = (ROOT / r['path']).read_bytes().decode('utf-8-sig')
        bodies[r['id']] = body
        if r['id'] in {'A02', 'A04', 'A05', 'A07', 'A08'}:
            texts[r['id']] = html(body)[0]
        elif r['id'] in {'A03', 'A06'}:
            texts[r['id']] = compact(body)
    manifest = json.loads((RES / 'text/manifest.json').read_text(encoding='utf-8'))
    assert len(manifest['views']) == 7
    for v in manifest['views']:
        assert v['source_sha256'] == records[v['id']]['sha256']
        assert v['source_status'] == records[v['id']]['status']
        verify_file(v['path'], v['sha256'])
        assert compact((ROOT / v['path']).read_text(encoding='utf-8')) == texts[v['id']]
    # Official cross-links support affiliation, not any Discord identity/role.
    assert 'https://nollagames.com/' in html(bodies['A02'])[1]
    assert any('noitagame.com' in (url or '') for url in html(bodies['A07'])[1])
    for name in ('Petri Purho', 'Olli Harjola', 'Arvi Teikari'):
        assert name in texts['A02'] and name in texts['A07']
    assert texts['A04'] == 'Discord You need to enable JavaScript to run this app.'
    assert 'Petri did the eye symbol stuff' not in bodies['A04']
    assert records['A04']['url'] in bodies['A03']
    assert '"wgRevisionId":85553' in bodies['A08']
    question, answers, comments = [json.loads(bodies[k]) for k in ('A10', 'A11', 'A12')]
    assert all(not p['has_more'] and not p.get('backoff') and 'error_id' not in p for p in (question, answers, comments))
    assert len(question['items']) == 1
    q = question['items'][0]
    assert q['question_id'] == 119923 and q['answer_count'] == 0 and q['is_answered'] is False
    assert q['owner']['user_id'] == 83349 and q['owner']['display_name'] == 'codewarrior0'
    assert q['creation_date'] == 1677460050 and q['last_edit_date'] == 1677522711
    assert answers['items'] == [] and len(comments['items']) == 8
    bycomment = {c['comment_id']: c for c in comments['items']}
    assert all(c['post_id'] == 119923 for c in comments['items'])
    for ident, timestamp in ((347926, 1706284815), (347936, 1706349027)):
        c = bycomment[ident]
        assert c['owner']['user_id'] == 83349 and c['creation_date'] == timestamp
    assert q['content_license'] == 'CC BY-SA 4.0'
    assert all(c['content_license'] == 'CC BY-SA 4.0' for c in comments['items'])
    classifications = claims['claims']
    classification_check(classifications)
    verify_file('data/corpus.json', claims['corpus_sha256'])
    quotes = []
    for c in classifications:
        assert all(s in records for s in c['sources'])
        for evidence in c['evidence']:
            sid, selector = evidence['source'], evidence['selector']
            assert sid in c['sources']
            if selector == 'question:119923':
                text = html(q['body'])[0]
            elif selector.startswith('comment:'):
                text = html(bycomment[int(selector.split(':')[1])]['body'])[0]
            else:
                assert selector in {'html', 'text'}
                text = texts[sid]
            match = quote_check(text, evidence['quote'], evidence['context'])
            quotes.append(dict(claim_id=c['id'], source=sid, selector=selector,
                               raw_body_sha256=records[sid]['sha256'], **match))
    # These fixtures test mechanical checks only, not a classifier's historical accuracy.
    rejected(lambda: verify_file(records['A03']['path'], '0' * 64))
    rejected(lambda: quote_check(texts['A04'], 'Petri did the eye symbol stuff', 'Discord'))
    rejected(lambda: quote_check(texts['A03'], 'while Olli made the fungal shift', 'unavailable context'))
    promoted = copy.deepcopy(classifications)
    promoted[2]['classification'] = 'PRIMARY_TEXT/ARTIFACT'
    rejected(lambda: classification_check(promoted))
    altered = copy.deepcopy(classifications)
    altered[0]['usable_cipher_constraint'] = True
    rejected(lambda: classification_check(altered))
    rejected(lambda: classification_check(classifications[:-1]))
    hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in (
        HERE / 'PROTOCOL.md', HERE / 'discovery.json', HERE / 'claims.json',
        HERE / 'acquire.py', HERE / 'acquire_api.py', HERE / 'view.py', Path(__file__),
        RES / 'receipt.json', RES / 'api_receipt.json', RES / 'text/manifest.json', ROOT / 'data/corpus.json')}
    report = {
        'schema': 'eyes-construction-offline-audit-v1', 'hashes': hashes,
        'query_records_checked': 8, 'explicit_acquisitions': 12, 'cached_bodies_checked': 10,
        'original_readable_views_checked': 7, 'claims_checked': len(classifications),
        'quotation_context_checks': quotes, 'negative_fixtures_rejected': 6,
        'api_snapshot': {'question_id': 119923, 'answers': 0, 'question_comments': 8, 'has_more': False},
        'classification_counts': {k: sum(c['classification'] == k for c in classifications) for k in sorted(set(EXPECTED_CLASSES.values()))},
        'usable_cipher_constraints': 0, 'cipher_fits': 0, 'new_keys': 0,
        'status': 'PASS_OFFLINE_RECEIPTS_AND_QUOTATIONS_NOT_AUTHOR_INTENT',
        'limitations': [
            'Same-agent independent implementation, not independent human review or authenticated historical execution.',
            'Quoted intervals are normalized-text coordinates, NOT corpus coordinates or original-byte offsets.',
            'Hashes preserve retrieved bytes; HTTPS hosting/official-domain attribution is a residual trust assumption.',
            'Discovery is a manual relevant-lead record, not full search output; A01 has no archived exact response bytes.',
            'Classifications are reviewed judgments guarded against accidental changes, not historical truth established by assertions.',
            'Original Discord message unavailable; PSE403 and podcastTLSfailure preserved; no login/TLS bypass.',
        ],
    }
    output = ROOT / 'results/construction_sources_audit.json'
    serialized = json.dumps(report, indent=2, ensure_ascii=False) + '\n'
    if output.exists():
        assert output.read_text(encoding='utf-8') == serialized, 'Preserve previous audit; do not overwrite different results'
    else:
        output.write_text(serialized, encoding='utf-8')
    print('PASS N51 offline: 12 acquisitions/10 bodies/11 claims/6 negative fixtures; no authenticated cipher constraint')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
