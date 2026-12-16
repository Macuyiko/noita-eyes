"""Offline readable views of cached N51 bytes; never executes HTML/scripts."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style') and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())


def main():
    receipt_path = HERE / 'resources/receipt.json'
    receipt = json.loads(receipt_path.read_text())
    assert len(receipt['requests']) == 8, 'Wait for the acquisition completion notification'
    outdir = HERE / 'resources/text'
    outdir.mkdir(exist_ok=True)
    records = []
    for item in receipt['requests']:
        if 'path' not in item:
            continue
        body = (ROOT / item['path']).read_bytes()
        assert hashlib.sha256(body).hexdigest() == item['sha256']
        text = body.decode('utf-8-sig', errors='replace')
        content_type = next((v for k, v in item.get('headers', {}).items() if k.lower() == 'content-type'), '')
        if 'html' in content_type.lower() or text.lstrip().lower().startswith(('<!doctype html', '<html')):
            parser = Text()
            parser.feed(text)
            text = '\n'.join(parser.parts)
        path = outdir / f'{item["id"]}_{item["label"]}.txt'
        assert not path.exists(), 'Preserve original derived view'
        path.write_text(text + '\n', encoding='utf-8')
        records.append({'id': item['id'], 'source_sha256': item['sha256'],
                        'path': str(path.relative_to(ROOT)).replace('\\', '/'),
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'source_status': item['status']})
    manifest = HERE / 'resources/text/manifest.json'
    assert not manifest.exists()
    manifest.write_text(json.dumps({'schema': 'eyes-source-readable-views-v1', 'views': records}, indent=2) + '\n', encoding='utf-8')
    print('Offline views:', len(records), '; these are normalized derivatives, not original HTML bytes')


if __name__ == '__main__':
    main()
