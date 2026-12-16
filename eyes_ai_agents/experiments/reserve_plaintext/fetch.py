"""Prospective calibration resource acquisition only; no cipher fitting."""
import datetime
import hashlib
import json
import re
import unicodedata
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent / 'resources'
URL = 'https://www.gutenberg.org/ebooks/84.txt.utf-8'


def main():
    path = HERE / 'frankenstein.txt'
    assert not path.exists(), 'Preserve original acquisition'
    with urllib.request.urlopen(URL, timeout=90) as response:
        data = response.read()
        final_url, headers = response.url, dict(response.headers)
    text = data.decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert start and end and start.end() < end.start()
    letters = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    assert 'Frankenstein' in text[:10000]
    path.write_bytes(data)
    receipt = {'url': URL, 'final_url': final_url, 'headers': headers, 'bytes': len(data),
               'acquired_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'sha256': hashlib.sha256(data).hexdigest(), 'normalized_letters': len(letters),
               'normalized_sha256': hashlib.sha256(letters.encode()).hexdigest(),
               'normalization': 'UTF8-sig; Gutenberg START/END body; NFC lowercase; ASCIIa-z',
               'prior_attempt': 'PowerShell uv wrapper rejected stdin command argument before Python/HTTP ran; no resource or fit produced.',
               'purpose': 'Prospective cross-author calibration only; no Noita source identification or fit authorization.'}
    (HERE / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in receipt.items() if key != 'headers'}, indent=2))


if __name__ == '__main__':
    main()
