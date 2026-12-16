"""Cache primary algorithm reference, never execute its code appendix."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = 'https://www.chaocipher.com/ActualChaocipher/Chaocipher-Revealed-Algorithm.pdf'


def main():
    folder = HERE / 'resources'
    folder.mkdir(exist_ok=True)
    receipt, path = folder / 'receipt.json', folder / 'algorithm.pdf'
    if receipt.exists():
        info = json.loads(receipt.read_text())
        assert hashlib.sha256(path.read_bytes()).hexdigest() == info['sha256']
    else:
        assert not path.exists()
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read()
            assert raw.startswith(b'%PDF-')
            info = {'url': URL, 'resolved_url': response.geturl(), 'bytes': len(raw),
                    'sha256': hashlib.sha256(raw).hexdigest(),
                    'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                    'attribution': 'Moshe Rubin,Chaocipher Revealed:The Algorithm,2010',
                    'boundary': 'Classical source,not Noita construction evidence.Code appendix never executed.Local research cache only.'}
        path.write_bytes(raw)
        receipt.write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(info, indent=2))


if __name__ == '__main__':
    main()
