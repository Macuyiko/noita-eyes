"""Offline readable text/link discovery only; originals remain byte-preserved."""
import html.parser
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


class View(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden = 0
        self.text = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('script', 'style', 'noscript'):
            self.hidden += 1
        if tag in ('a', 'link') and attrs.get('href'):
            self.links.append({'tag': tag, 'href': attrs['href'], 'rel': attrs.get('rel'), 'type': attrs.get('type')})

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript') and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.text.append(data)


def main():
    result = []
    for receipt_path in sorted(HERE.glob('receipt_*.json')):
        for entry in json.loads(receipt_path.read_text())['acquisitions']:
            if not entry['body']:
                continue
            text = (ROOT / entry['body']).read_bytes().decode('utf-8', errors='replace')
            parser = View()
            parser.feed(text)
            normalized = re.sub(r'\s+', ' ', ' '.join(parser.text)).strip()
            view = HERE / 'resources' / (entry['id'] + '.txt')
            if view.exists():
                assert view.read_text(encoding='utf-8') == normalized + '\n'
            else:
                view.write_text(normalized + '\n', encoding='utf-8')
            result.append({'id': entry['id'], 'text_characters': len(normalized), 'links': parser.links})
    path = HERE / (sys.argv[1] if len(sys.argv) > 1 else 'views.json')
    assert not path.exists()
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('Saved offline views', [(x['id'], x['text_characters'], len(x['links'])) for x in result])


if __name__ == '__main__':
    main()
