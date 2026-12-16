"""Read-only source cache. Downloaded Python is inert text, never imported."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = '359a5162d76bbc51f8fc5cc30e777eb16a829091'


def main():
    folder = HERE / 'resources'
    folder.mkdir(exist_ok=True)
    receipt = folder / 'receipt.json'
    if receipt.exists():
        info = json.loads(receipt.read_text())
        for name, entry in info['files'].items():
            assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == entry['sha256']
    else:
        info = {'commit': COMMIT, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                'boundary': 'Community proposal,not Noita authoring provenance.No foreign code executed.Local research cache only.',
                'files': {}}
        for name in ('README.md', 'cipher.py', 'scheduler.py'):
            destination = name + '.txt'
            path = folder / destination
            assert not path.exists()
            url = f'https://raw.githubusercontent.com/Azertinv/noita_eyes_cipher/{COMMIT}/{name}'
            with urllib.request.urlopen(url, timeout=60) as response:
                raw = response.read()
            path.write_bytes(raw)
            info['files'][destination] = {'url': url, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
        receipt.write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(info, indent=2))


if __name__ == '__main__':
    main()
