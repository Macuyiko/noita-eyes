"""N65 independent paragraph/block/source-scope audit, no network/acquirer import."""
import hashlib
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
URL = 'https://docs.google.com/document/d/e/2PACX-1vTtEtWbrGG70sAl42Q89ypuqpbi6xBCYfXzvX2ZQ8ZZ-PZN-3wCAgJizJDY8CyDu5gaaXTkeVZgsMOd/pub'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def extract(raw):
    text = raw.decode('utf-8')
    text = re.sub(r'<(script|style|noscript)\b[^>]*>.*?</\1\s*>', '', text, flags=re.I | re.S)
    output = []
    for match in re.finditer(r'<(p|h1|h2|h3|li)\b[^>]*>(.*?)</\1\s*>', text, re.I | re.S):
        content = ' '.join(html.unescape(re.sub(r'<[^>]*>', '', match[2])).split())
        if content:
            output.append(content)
    return output


def role_guard(block, role, speaker, excerpt, required_qualifiers=(), promote_to_authenticated=False):
    assert role == 'answer' and speaker == block['answer_speaker']
    assert excerpt in block['answer']
    assert all(q in excerpt for q in required_qualifiers)
    if promote_to_authenticated:
        assert block['independently_authenticated']


def negatives():
    assert extract(b'<p>A <i>title</i>.</p><p>Next &amp; last</p>') == ['A title.', 'Next & last']
    block = {'answer_speaker': 'Test speaker', 'answer': 'I think the world is large. It can be explored.', 'independently_authenticated': False}
    role_guard(block, 'answer', 'Test speaker', block['answer'], ('I think',))
    output = []
    def reject(name, run):
        try:
            run()
        except AssertionError:
            output.append(name)
            return
        raise AssertionError(name + ' passed')
    reject('invented_quote', lambda: role_guard(block, 'answer', 'Test speaker', 'invented construction hint'))
    reject('question_as_answer', lambda: role_guard(block, 'question', 'Test speaker', block['answer']))
    reject('wrong_speaker', lambda: role_guard(block, 'answer', 'Other speaker', block['answer']))
    reject('lost_qualifier', lambda: role_guard(block, 'answer', 'Test speaker', 'It can be explored.', ('I think',)))
    def missing_hash():
        assert 'source_sha256' in {}
    reject('missing_source_hash', missing_hash)
    reject('unattributed_as_author_truth', lambda: role_guard(block, 'answer', 'Test speaker', block['answer'], promote_to_authenticated=True))
    return output


def main():
    receipt_path = HERE / 'receipt.json'
    receipt = json.loads(receipt_path.read_text())
    for name, h in receipt['hashes'].items():
        assert sha(ROOT / name) == h
    assert receipt['schema'] == 'eyes-arvi-qa-receipt-v1'
    assert receipt['explicit_acquisitions'] == len(receipt['acquisitions']) == 1 <= 2
    acquisition = receipt['acquisitions'][0]
    assert acquisition['id'] == 'A01' and acquisition['url'] == URL
    assert acquisition['status'] == 200 and acquisition['error'] is None
    assert acquisition['complete_body'] and acquisition['final_url'].startswith('https://')
    for redirect in acquisition['redirects']:
        assert redirect['from'].startswith('https://') and redirect['to'].startswith('https://')
    source = ROOT / acquisition['body']
    assert sha(source) == acquisition['body_sha256'] == '192dfe121d2b8a2919a0fca8f534728a0d47d63d5b0dd991b88d249d383a32ea'
    assert source.stat().st_size == acquisition['body_bytes'] == 208809 <= 10 * 1024 * 1024
    paragraphs = extract(source.read_bytes())
    view_path = HERE / 'view.json'
    view = json.loads(view_path.read_text(encoding='utf-8'))
    assert view['source_sha256'] == sha(source)
    assert [x['index'] for x in view['paragraphs']] == list(range(len(paragraphs)))
    assert [x['text'] for x in view['paragraphs']] == paragraphs and len(paragraphs) == 213
    assert '30 April 2021' in paragraphs[0] and 'Noita Summit Discord' in paragraphs[0]
    assert 'Interview lightly edited for clarity.' in paragraphs[-1] and 'Pies32 et al' in paragraphs[-1]
    blocks = []
    for i in range(42):
        start = 2 + 5 * i
        asker, question, speaker, answer, separator = paragraphs[start:start + 5]
        assert speaker == 'Arvi' and set(separator) == {'-'}
        blocks.append({'index': i, 'question_speaker': asker, 'question': question,
                       'answer_speaker': speaker, 'answer': answer, 'independently_authenticated': False,
                       'paragraph_interval': [start, start + 4]})
    claims_path = HERE / 'claims.json'
    claims = json.loads(claims_path.read_text())
    assert claims['source_sha256'] == sha(source)
    assert claims['status'] == 'NO_USABLE_EYES_CONSTRAINT_IDENTIFIED'
    assert claims['usable_cipher_constraints'] == claims['authenticated_raw_developer_messages'] == 0
    assert claims['cipher_fits'] == claims['language_fits'] == claims['corpus_cells_evaluated'] == 0
    assert claims['unused_acquisition_budget'] == 1
    expected = [([0], 'HOSTED_DATE_DISCREPANCY'), ([212], 'SECONDARY_EDITED_COMPILATION'),
                ([32, 33, 34, 35], 'FUTURE_HINTS_QUESTION_NOT_CONSTRUCTION_ANSWER'),
                ([57, 58, 59, 60], 'PERSONAL_PUZZLE_INTEREST_NOT_CIPHER'),
                ([52, 53, 54, 55], 'GENERAL_WORLD_SURPRISE_NOT_EYES_AUTHORSHIP'),
                ([172, 173, 174, 175], 'QUALIFIED_SUBSTANCE_REACTIONS_NOT_CIPHER'),
                ([112, 113, 114, 115], 'NO_EYES_PASSAGE_IDENTIFIED_IN_INSPECTED_DOCUMENT')]
    assert [x['id'] for x in claims['claims']] == [f'C{i:02}' for i in range(1, 8)]
    assert [(x['paragraphs'], x['classification']) for x in claims['claims']] == expected
    paragraph_starts = []
    offset = 0
    for paragraph in paragraphs:
        paragraph_starts.append(offset)
        offset += len(paragraph) + 1
    contexts, quoted_words = [], 0
    for claim in claims['claims']:
        selected = '\n'.join(paragraphs[i] for i in claim['paragraphs'])
        if len(claim['paragraphs']) == 4:
            block = next(b for b in blocks if b['paragraph_interval'][0] == claim['paragraphs'][0])
            role_guard(block, 'answer', 'Arvi', block['answer'])
        quotes = []
        for quote in claim['quotes']:
            assert quote in selected
            pindex = next(i for i in claim['paragraphs'] if quote in paragraphs[i])
            begin = paragraph_starts[pindex] + paragraphs[pindex].index(quote)
            quotes.append({'quote': quote, 'paragraph': pindex, 'interval': [begin, begin + len(quote)]})
            quoted_words += len(quote.split())
        contexts.append({'claim': claim['id'], 'paragraphs': claim['paragraphs'],
                         'context_sha256': hashlib.sha256(selected.encode()).hexdigest(), 'quotes': quotes})
    assert quoted_words <= 25
    # These two actual qualifiers belong to unrelated game-design/materials answers.
    assert 'I think Petri' in paragraphs[55]
    assert 'not aware' in paragraphs[175]
    assert 'Almost all' in paragraphs[175] and 'materials.xml' in paragraphs[175]
    prior_claims = ROOT / 'experiments/interview_sources/claims.json'
    prior_index = ROOT / 'experiments/interview_sources/resources/A09.body'
    previous = json.loads(prior_claims.read_text())['uninspected_next_lead']
    assert previous['url'] == URL and previous['index_date'] == '2021-03-30'
    assert URL in prior_index.read_text(encoding='utf-8')
    assert claims['date_boundary'] == {'wiki_index_date': '2021-03-30', 'document_reported_date': '2021-04-30', 'actual_event_date_authenticated': False}
    assert claims['linked_audio']['url'] in paragraphs[0]
    assert claims['linked_audio']['status'] == 'UNINSPECTED_LINK_ONLY_NO_AUDIO_OR_TRANSCRIPT_ACQUIRED'
    corpus = ROOT / 'data/corpus.json'
    assert sha(corpus) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    bound = [HERE / name for name in ('PROTOCOL.md', 'acquire.py', 'receipt.json', 'source.body', 'view.py', 'view.json', 'claims.json', 'check.py')]
    bound += [prior_claims, prior_index, corpus]
    output = ROOT / 'results/arvi_qa_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_EDITED_QA_CONTEXT_AND_SCOPE_AUDIT_NOT_AUTHENTICATED_DEVELOPER_HINT',
             'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in bound},
             'queries': 0, 'explicit_acquisitions': 1, 'unused_acquisition_budget': 1,
             'source_bytes': 208809, 'paragraphs': 213, 'attributed_qa_blocks': 42,
             'reviewed_claims': contexts, 'negative_fixtures': negatives(),
             'usable_eyes_constraints': 0, 'authenticated_original_messages': 0,
             'scope': 'Independent regex versus HTMLParser paragraph reconstruction and reviewed context/role/qualifier/hash boundaries. No account/author authentication, audio inspection, automated semantic proof of absent hints, cipher fits or exclusion.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N65 edited-Q&A offline audit', sha(output))


if __name__ == '__main__':
    main()
