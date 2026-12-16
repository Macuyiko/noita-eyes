"""Final three N51 acquisitions: official public Stack Exchange API, no retries."""
import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESOURCES = HERE / 'resources'
REQUESTS = [
    ('A10', 'question', 'https://api.stackexchange.com/2.3/questions/119923?site=puzzling&filter=withbody'),
    ('A11', 'answers', 'https://api.stackexchange.com/2.3/questions/119923/answers?site=puzzling&filter=withbody&pagesize=100'),
    ('A12', 'comments', 'https://api.stackexchange.com/2.3/questions/119923/comments?site=puzzling&filter=withbody&pagesize=100'),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    output = RESOURCES / 'api_receipt.json'
    assert not output.exists(), 'No automatic retries/overwriting'
    prior = json.loads((RESOURCES / 'receipt.json').read_text())
    assert prior['explicit_acquisitions_used'] == 9
    receipt = {
        'schema': 'eyes-construction-api-acquisition-v1',
        'prior_receipt_sha256': sha(RESOURCES / 'receipt.json'),
        'acquirer_sha256': sha(__file__), 'requests': [],
        'selection_reason': 'Official public API for the already selected PSE question, answers and question comments; not an original developer source or access-control bypass.',
        'budget_max_explicit_acquisitions': 12,
    }
    for ident, label, url in REQUESTS:
        item = {'id': ident, 'label': label, 'url': url, 'method': 'GET',
                'retrieved_utc': datetime.now(timezone.utc).isoformat(), 'redirects': []}

        class Redirects(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                item['redirects'].append({'from': req.full_url, 'to': newurl, 'status': code})
                if len(item['redirects']) > 3:
                    raise urllib.error.URLError('Redirect limit exceeded')
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        data = None
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Noita-source-audit/1.0', 'Accept-Encoding': 'identity'})
            with urllib.request.build_opener(Redirects()).open(req, timeout=35) as response:
                data = response.read(4_000_001)
                item.update(status=response.status, final_url=response.url, headers=dict(response.headers.items()))
        except urllib.error.HTTPError as exc:
            data = exc.read(4_000_001)
            item.update(status=exc.code, final_url=exc.url, headers=dict(exc.headers.items()), error=str(exc))
        except Exception as exc:
            item.update(status=None, error=repr(exc))
        item['body_complete'] = data is not None and len(data) <= 4_000_000
        if data is not None:
            path = RESOURCES / f'{ident}_{label}.bin'
            assert not path.exists()
            path.write_bytes(data)
            item.update(path=path.relative_to(ROOT).as_posix(), bytes=len(data), sha256=sha(path))
        receipt['requests'].append(item)
        receipt['explicit_acquisitions_used'] = 9 + len(receipt['requests'])
        output.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
        print(ident, item['status'], item.get('bytes'), item.get('error', ''), flush=True)
        if data is not None and item['status'] == 200:
            parsed = json.loads(data)
            if parsed.get('backoff'):
                print('API backoff requested; stop without retries or further acquisitions')
                break
    print('Receipt SHA256:', sha(output))


if __name__ == '__main__':
    main()
