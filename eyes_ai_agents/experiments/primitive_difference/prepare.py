"""Cache Lymm's explicitly speculative source note, never execute it."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
URL='https://docs.google.com/document/d/1H3dpTLw8oE5TGQLsjQEk4O9tT8B106N93AH1e5-ag2c/export?format=txt'


def main():
    directory=HERE/'resources'
    directory.mkdir(exist_ok=True)
    target,receipt=directory/'why83.txt',directory/'receipt.json'
    if receipt.exists():
        record=json.loads(receipt.read_text())
        assert record['url']==URL and hashlib.sha256(target.read_bytes()).hexdigest()==record['sha256']
        print('Cached note verified; no replacement.')
        return
    assert not target.exists()
    with urllib.request.urlopen(URL,timeout=60) as response:
        raw=response.read()
        record={'url':URL,'resolved_url':response.geturl(),'http_status':response.status,
                'content_type':response.headers.get('Content-Type'),'bytes':len(raw),
                'sha256':hashlib.sha256(raw).hexdigest(),'retrieved_utc':datetime.now(timezone.utc).isoformat(),
                'attribution':'Why83? — Lymm, linked from CodeWarrior0 Analytical Overview',
                'trust_boundary':'Explicit speculative community hypothesis; no authenticated developer construction or license established.'}
    target.write_bytes(raw)
    receipt.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('Source SHA256:',record['sha256'])


if __name__=='__main__':
    main()
