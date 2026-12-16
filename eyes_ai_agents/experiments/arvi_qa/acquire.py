"""N65 exact published Q&A source only; no adaptive requests or unsafe TLS."""
import datetime
import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
URL = 'https://docs.google.com/document/d/e/2PACX-1vTtEtWbrGG70sAl42Q89ypuqpbi6xBCYfXzvX2ZQ8ZZ-PZN-3wCAgJizJDY8CyDu5gaaXTkeVZgsMOd/pub'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.chain = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        assert newurl.startswith('https://')
        self.chain.append({'from': req.full_url, 'to': newurl, 'status': code})
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def main():
    receipt_path, body_path = HERE / 'receipt.json', HERE / 'source.body'
    assert not receipt_path.exists() and not body_path.exists()
    index = ROOT / 'experiments/interview_sources/resources/A09.body'
    assert URL in index.read_text(encoding='utf-8')
    entry = {'id': 'A01', 'url': URL, 'retrieved_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'status': None, 'final_url': None, 'headers': {}, 'error': None, 'body': None,
             'body_sha256': None, 'body_bytes': 0, 'complete_body': False}
    redirects = Redirects()
    try:
        request = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (compatible; NoitaSourceResearch/1.0)'})
        try:
            response = urllib.request.build_opener(redirects).open(request, timeout=60)
        except urllib.error.HTTPError as error:
            response = error
            entry['error'] = str(error)
        with response:
            entry.update({'status': response.code, 'final_url': response.geturl(), 'headers': dict(response.headers.items())})
            content_type = response.headers.get_content_type()
            assert content_type.startswith('text/') or content_type in ('application/json', 'application/xml', 'application/xhtml+xml')
            size = response.headers.get('Content-Length')
            assert not size or int(size) <= 10 * 1024 * 1024
            body = response.read(10 * 1024 * 1024 + 1)
            assert len(body) <= 10 * 1024 * 1024
            body_path.write_bytes(body)
            entry.update({'body': body_path.relative_to(ROOT).as_posix(), 'body_sha256': sha(body_path),
                          'body_bytes': len(body), 'complete_body': True})
    except Exception as error:
        entry['error'] = type(error).__name__ + ': ' + str(error)
    entry['redirects'] = redirects.chain
    receipt = {'schema': 'eyes-arvi-qa-receipt-v1', 'explicit_acquisitions': 1,
               'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in (Path(__file__), HERE / 'PROTOCOL.md', index)},
               'acquisitions': [entry]}
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print('N65 A01', entry['status'], entry['body_bytes'], entry['error'], flush=True)


if __name__ == '__main__':
    main()
