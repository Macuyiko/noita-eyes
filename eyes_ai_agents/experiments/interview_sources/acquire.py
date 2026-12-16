"""N64 byte-preserving, bounded text acquisition; no insecure TLS fallback."""
import datetime
import hashlib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 10 * 1024 * 1024


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.chain = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        assert newurl.startswith('https://'), 'No downgrade to HTTP'
        self.chain.append({'from': req.full_url, 'to': newurl, 'status': code})
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def main():
    plan_path = HERE / sys.argv[1]
    plan = json.loads(plan_path.read_text())
    receipt_path = HERE / ('receipt_' + plan['batch'] + '.json')
    assert not receipt_path.exists()
    old = [json.loads(p.read_text()) for p in HERE.glob('receipt_*.json')]
    prior = [r for p in old for r in p['acquisitions']]
    assert len(prior) + len(plan['acquisitions']) <= 10
    assert not ({x['id'] for x in prior} & {x['id'] for x in plan['acquisitions']})
    directory = HERE / 'resources'
    directory.mkdir(exist_ok=True)
    receipt = {'schema': 'eyes-interview-source-receipt-v1', 'batch': plan['batch'],
               'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in
                          (Path(__file__), plan_path, HERE / 'PROTOCOL.md', HERE / 'discovery.json')},
               'acquisitions': []}
    for selected in plan['acquisitions']:
        url, ident = selected['url'], selected['id']
        assert url.startswith('https://')
        path = directory / (ident + '.body')
        assert not path.exists()
        entry = {'id': ident, 'url': url, 'selection': selected['selection'],
                 'retrieved_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 'status': None, 'final_url': None, 'headers': {}, 'error': None,
                 'body': None, 'body_sha256': None, 'body_bytes': 0, 'complete_body': False}
        redirects = Redirects()
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; NoitaSourceResearch/1.0)',
                                                       'Accept': 'text/html,application/json,application/xml,text/plain,*/*;q=0.1'})
        try:
            try:
                response = urllib.request.build_opener(redirects).open(request, timeout=60)
            except urllib.error.HTTPError as exc:
                response = exc
                entry['error'] = str(exc)
            with response:
                entry['status'], entry['final_url'] = response.code, response.geturl()
                entry['headers'] = dict(response.headers.items())
                content_type = response.headers.get_content_type()
                allowed = content_type.startswith('text/') or content_type in ('application/json', 'application/xml', 'application/xhtml+xml', 'application/rss+xml')
                if not allowed:
                    entry['error'] = 'UNSUPPORTED_CONTENT_TYPE:' + content_type
                elif response.headers.get('Content-Length') and int(response.headers['Content-Length']) > LIMIT:
                    entry['error'] = 'BODY_EXCEEDS_10_MIB_NOT_DOWNLOADED'
                else:
                    body = response.read(LIMIT + 1)
                    if len(body) > LIMIT:
                        entry['error'] = 'BODY_EXCEEDS_10_MIB_NOT_SAVED'
                    else:
                        path.write_bytes(body)
                        entry.update({'body': path.relative_to(ROOT).as_posix(), 'body_sha256': sha(path),
                                      'body_bytes': len(body), 'complete_body': True})
        except Exception as exc:
            entry['error'] = type(exc).__name__ + ': ' + str(exc)
        entry['redirects'] = redirects.chain
        receipt['acquisitions'].append(entry)
        receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
        print(ident, entry['status'], entry['body_bytes'], entry['error'], flush=True)


if __name__ == '__main__':
    main()
