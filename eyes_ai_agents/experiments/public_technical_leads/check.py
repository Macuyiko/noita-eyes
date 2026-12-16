"""N59 offline receipts, source quotes and reviewed classification audit."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EXPECTED = {
    'C01': 'ADMITTED_AUTHORED_MECHANISM', 'C02': 'REPORTED_FIXED_PROPOSAL_NEGATIVE',
    'C03': 'UNSUPPORTED_INFERENCE_NOT_BLOCKER', 'C04': 'UNSUPPORTED_GENERAL_CLOCK_EXCLUSION',
    'C05': 'SOURCE_STATUS_ONLY_NO_SOLUTION', 'C06': 'NOT_CONSTRUCTION_AUTHENTICATION',
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate(claims, discovery, receipts):
    expected_queries = ['Noita eyes puzzle cipher solution 2026', 'Noita eye cipher cryptanalysis github algorithm',
                        '"Noita" "eyes" "cipher" "transposition"', '"Noita" "eyes" "cipher" "Markov"']
    assert discovery['queries_executed'] == expected_queries and claims['search_calls'] == 4
    sources = {}
    for receipt in receipts:
        for path, expected in receipt['hashes'].items():
            assert sha(ROOT / path) == expected
        for item in receipt['acquisitions']:
            assert item['id'] not in sources and item['requested_url'].startswith('https://')
            assert item['status'] == 200 and item.get('error') is None
            path = ROOT / item['body']
            content = path.read_bytes()
            assert sha(path) == item['sha256'] and len(content) == item['bytes']
            sources[item['id']] = content.decode('utf-8-sig')
    assert set(sources) == {f'A{i:02d}' for i in range(1, 9)}
    assert claims['explicit_acquisitions'] == 8 and claims['target_fits'] == 0
    assert len(claims['claims']) == len(EXPECTED)
    quoted = []
    for claim in claims['claims']:
        assert claim['classification'] == EXPECTED[claim['id']]
        for source in claim['sources']:
            assert source in sources
        for quote in claim['quotes']:
            assert quote['source'] in claim['sources']
            start = sources[quote['source']].find(quote['text'])
            assert start >= 0
            quoted.append({'claim': claim['id'], 'source': quote['source'],
                           'source_character_interval': [start, start + len(quote['text'])]})
    assert claims['admitted_new_technical_leads'] == 1
    assert sum(c['classification'] == 'ADMITTED_AUTHORED_MECHANISM' for c in claims['claims']) == 1
    assert sources['A06'].count('local cip =') == 1
    assert 'require"automaton""abcdefghijklm opqrstuvxyz"' in sources['A06']
    assert 'if (index - 1) % 3 == 1 then' in sources['A06']
    return quoted


def main():
    discovery = json.loads((HERE / 'discovery.json').read_text())
    claims = json.loads((HERE / 'claims.json').read_text())
    paths = sorted(HERE.glob('receipt_*.json'))
    assert len(paths) == 2
    receipts = [json.loads(p.read_text()) for p in paths]
    quotes = validate(claims, discovery, receipts)
    negatives = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            negatives.append(name)
            return
        raise AssertionError(name + ' was accepted')
    bad_receipts = copy.deepcopy(receipts)
    bad_receipts[0]['acquisitions'][0]['sha256'] = '0' * 64
    reject('wrong_hash', lambda: validate(claims, discovery, bad_receipts))
    bad = copy.deepcopy(claims)
    bad['claims'][0]['quotes'][0]['text'] = 'THIS PUBLIC FILE PROVES A COMPLETE NOITA PLAINTEXT'
    reject('absent_quote', lambda: validate(bad, discovery, receipts))
    bad_receipts = copy.deepcopy(receipts)
    bad_receipts[1]['acquisitions'][0]['id'] = 'A01'
    reject('duplicate_source_chain', lambda: validate(claims, discovery, bad_receipts))
    bad = copy.deepcopy(claims)
    bad['claims'][0]['classification'] = 'RECOVERED_HISTORICAL_SOLUTION'
    reject('mechanism_as_solution', lambda: validate(bad, discovery, receipts))
    bad = copy.deepcopy(claims)
    bad['target_fits'] = 1
    reject('unauthorized_target_fit', lambda: validate(bad, discovery, receipts))
    corpus = ROOT / 'data/corpus.json'
    assert sha(corpus) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    files = [HERE / 'PROTOCOL.md', HERE / 'acquire.py', HERE / 'discovery.json', HERE / 'followup.json', HERE / 'claims.json', Path(__file__), corpus] + paths
    audit = {'status': 'PASS_OFFLINE_SOURCE_SCOPE_AUDIT', 'search_calls': 4, 'acquisitions': 8,
             'body_count': 8, 'claims': len(EXPECTED), 'quotation_checks': quotes,
             'admitted_technical_leads': 1, 'negative_fixtures': negatives, 'target_fits': 0,
             'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in files},
             'scope': 'Receipt/hash/quoted context/reviewed classifications only; not remote truth, historical construction, independence of copied sources or a solution.'}
    output = ROOT / 'results/public_technical_leads_audit.json'
    assert not output.exists()
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N59 offline audit:', len(quotes), 'quotes;5negative fixtures;', sha(output))


if __name__ == '__main__':
    main()
