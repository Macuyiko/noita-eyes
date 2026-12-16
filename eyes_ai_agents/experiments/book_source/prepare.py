"""Cache pinned localization data only; no foreign code is executed."""
import csv
import hashlib
import io
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = '7b6eca945caa3f2fad7f759142cdd44033d80e5b'
BLOB = '538ab36fc2304fd1f9040406acff17c40f30b062'
URL = 'https://raw.githubusercontent.com/vexx32/noita-data/' + COMMIT + '/translations/common.csv'


def main():
    directory = HERE / 'resources'
    directory.mkdir(exist_ok=True)
    target, receipt_path = directory / 'common.csv', directory / 'receipt.json'
    if receipt_path.exists():
        record = json.loads(receipt_path.read_text())
        assert record['url'] == URL
        assert hashlib.sha256(target.read_bytes()).hexdigest() == record['sha256']
    else:
        assert not target.exists(), 'unregistered source will not be overwritten'
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read()
            record = {'url': URL, 'resolved_url': response.geturl(), 'http_status': response.status,
                'content_type': response.headers.get('Content-Type'), 'bytes': len(raw),
                'sha256': hashlib.sha256(raw).hexdigest(), 'commit': COMMIT,
                'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                'attribution': 'vexx32/noita-data hosted extraction of Noita localization data; Nolla Games game text',
                'trust_boundary': 'Not authenticated against an owned executable/build; no redistribution license established.'}
        assert len(raw) == 1391047
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        assert blob == BLOB
        record['git_blob_sha1'] = blob
        target.write_bytes(raw)
        receipt_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    rows = csv.reader(io.StringIO(target.read_text(encoding='utf-8-sig'), newline=''))
    header = next(rows)
    keys = [row[0] for row in rows if row and ('book' in row[0].lower() or 'tablet' in row[0].lower())]
    print('Pinned source verified:', record['sha256'])
    print('CSV header:', header)
    print('Candidate key count:', len(keys))
    print('Candidate keys:', keys)


if __name__ == '__main__':
    main()
