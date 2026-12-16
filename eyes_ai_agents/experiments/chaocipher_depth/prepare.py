"""Cache literature and extract only the Chaocipher chapter; no target fit."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
URL = 'https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf'


def main():
    folder = HERE / 'resources'
    folder.mkdir(exist_ok=True)
    path, receipt = folder / 'lasry.pdf', folder / 'receipt.json'
    if receipt.exists():
        info = json.loads(receipt.read_text())
        assert hashlib.sha256(path.read_bytes()).hexdigest() == info['sha256']
    else:
        assert not path.exists()
        with urllib.request.urlopen(URL, timeout=90) as response:
            raw = response.read(20000001)
            assert len(raw) <= 20000000 and raw.startswith(b'%PDF-')
            info = {'url': URL, 'resolved_url': response.geturl(), 'bytes': len(raw),
                    'sha256': hashlib.sha256(raw).hexdigest(),
                    'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                    'attribution': 'George Lasry,A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics,Kassel University Press,2018',
                    'boundary': 'Cryptanalytic literature,not Noita construction evidence.No foreign cipher code executed.'}
        path.write_bytes(raw)
        receipt.write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    pages = PdfReader(path).pages
    # Checked PDF coordinates: one-based pages170..193, printed pages149..172.
    # Avoid a typography-dependent header scan and do not extract other chapters.
    assert len(pages) == 249
    selected = [(i + 1, pages[i].extract_text()) for i in range(169, 193)]
    assert 'Chaocipher' in selected[0][1] and '8.7 Summary' in selected[-2][1]
    output = folder / 'chapter8.txt'
    output.write_text('\n\n'.join(f'PDF PAGE {i}\n{text}' for i, text in selected), encoding='utf-8')
    print(json.dumps(info, indent=2))
    print('Extracted PDF pages:', [i for i, _ in selected])
    print('Chapter text SHA256:', hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
