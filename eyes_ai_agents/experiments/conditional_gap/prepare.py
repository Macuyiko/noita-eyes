"""Cache only the declared public analytical source; never execute it."""
import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = 'https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/export?format=txt'


def main():
    directory = HERE / 'resources'
    directory.mkdir(exist_ok=True)
    target, receipt_path = directory / 'analytical_overview.txt', directory / 'receipt.json'
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
        assert receipt['url'] == URL
        if receipt['status'] == 'CACHED':
            assert hashlib.sha256(target.read_bytes()).hexdigest() == receipt['sha256']
        print('Existing source receipt verified; no retry or replacement.')
        return
    assert not target.exists()
    record = {'url': URL, 'attribution': 'Noita Eye Glyphs: Analytical Overview, codewarrior0',
              'retrieved_utc': datetime.now(timezone.utc).isoformat(),
              'trust_boundary': 'Public author-attributed analytical source, not game-build authentication or a solution.'}
    try:
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read()
            record.update(status='CACHED', bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                          resolved_url=response.geturl(), http_status=response.status,
                          content_type=response.headers.get('Content-Type'))
        target.write_bytes(raw)
    except (urllib.error.URLError, TimeoutError) as error:
        record.update(status='ACQUISITION_FAILURE', reason=str(error))
    receipt_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
