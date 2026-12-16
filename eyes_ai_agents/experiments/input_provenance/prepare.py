"""Cache only the seven discovered public sources; never execute their code."""
import hashlib
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLOB = '6f06d4ca0e213bf4ec6cc89d33f358957a5f32a0'
URLS = {
    'wiki_east.png': 'https://noita.wiki.gg/images/1x-eyes-east.png?8e7167&format=original',
    'wiki_west.png': 'https://noita.wiki.gg/images/1x-eyes-west.png?220c6d&format=original',
    'wiki_east_page.html': 'https://noita.wiki.gg/wiki/File:1x-eyes-east.png?oldid=11536',
    'wiki_west_page.html': 'https://noita.wiki.gg/wiki/File:1x-eyes-west.png?oldid=12378',
    'xkeeper.php': 'https://gist.githubusercontent.com/Xkeeper0/a6eda18571ef889be291822c400cc6c8/raw/' + BLOB + '/noita-eyes.php',
    'gist_metadata.json': 'https://api.github.com/gists/a6eda18571ef889be291822c400cc6c8',
    'mirror_blob.json': 'https://api.github.com/repos/hansborr/noita-eye-puzzle-scratchpad/git/blobs/' + BLOB,
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    directory = HERE / 'resources'
    directory.mkdir(exist_ok=True)
    receipt_path = directory / 'receipt.json'
    receipt = json.loads(receipt_path.read_text()) if receipt_path.exists() else {'schema': 'eyes-source-receipt-v1', 'sources': {}}
    for name, url in URLS.items():
        target = directory / name
        if name in receipt['sources']:
            assert receipt['sources'][name]['url'] == url
            if receipt['sources'][name].get('status') == 'HTTP_FAILURE':
                print(name, 'declared network failure retained; not retried')
                continue
            assert sha(target.read_bytes()) == receipt['sources'][name]['sha256']
            continue
        if target.exists():
            raise FileExistsError('unregistered existing file will not be overwritten: ' + str(target))
        request = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (compatible; Noita-local-provenance-audit/1.0)', 'Accept': '*/*'})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read()
                record = {'url': url, 'resolved_url': response.geturl(), 'http_status': response.status,
                          'content_type': response.headers.get('Content-Type'), 'bytes': len(raw),
                          'sha256': sha(raw), 'retrieved_utc': datetime.now(timezone.utc).isoformat()}
        except urllib.error.HTTPError as error:
            receipt['sources'][name] = {'url': url, 'status': 'HTTP_FAILURE', 'http_status': error.code,
                                       'observed_utc': datetime.now(timezone.utc).isoformat()}
            receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
            print(name, 'HTTP failure', error.code, 'recorded; not replaced by another source')
            continue
        target.write_bytes(raw)
        receipt['sources'][name] = record
        receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
        print(name, len(raw), record['sha256'])
    receipt['status'] = ('CACHED_WITH_DECLARED_NETWORK_FAILURES' if any(
        item.get('status') == 'HTTP_FAILURE' for item in receipt['sources'].values()) else 'ALL_SEVEN_SOURCES_CACHED')
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print('Cached source bytes verified; failures retained; downloaded PHP has NOT been executed.')


if __name__ == '__main__':
    main()
