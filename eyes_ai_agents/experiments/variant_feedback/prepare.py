"""Cache a public teaching reference, not foreign code or Noita plaintext."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = 'https://nob.cs.ucdavis.edu/classes/ecs153-2019-04/handouts/vigenere-tableau.pdf'


def main():
    directory = HERE / 'resources'
    directory.mkdir(exist_ok=True)
    path, receipt = directory / 'vigenere-tableau.pdf', directory / 'receipt.json'
    if receipt.exists():
        info = json.loads(receipt.read_text())
        assert hashlib.sha256(path.read_bytes()).hexdigest() == info['sha256']
    else:
        assert not path.exists()
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read()
            assert raw.startswith(b'%PDF-')
            info = {'url': URL, 'resolved_url': response.geturl(), 'http_status': response.status,
                    'content_type': response.headers.get('Content-Type'), 'bytes': len(raw),
                    'sha256': hashlib.sha256(raw).hexdigest(),
                    'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                    'attribution': 'UC Davis ECS153 Computer Security, Fall2019, Vigenere Tableau handout',
                    'trust_boundary': 'Classical cipher reference,not Noita construction/plaintext evidence.No foreign code executed.',
                    'license_boundary': 'No redistribution license established;local research cache only.'}
        path.write_bytes(raw)
        receipt.write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(info, indent=2))


if __name__ == '__main__':
    main()
