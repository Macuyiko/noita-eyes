"""N65 paragraph view from preserved source, no network or remote execution."""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs, self.current, self.links = [], None, []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag in ('script', 'style', 'noscript'):
            self.hidden += 1
        if tag in ('p', 'h1', 'h2', 'h3', 'li'):
            self.current = []
        if tag == 'a' and attr.get('href'):
            self.links.append(attr['href'])

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript') and self.hidden:
            self.hidden -= 1
        if tag in ('p', 'h1', 'h2', 'h3', 'li') and self.current is not None:
            text = re.sub(r'\s+', ' ', ''.join(self.current)).strip()
            if text:
                self.paragraphs.append(text)
            self.current = None

    def handle_data(self, data):
        if self.current is not None and not self.hidden:
            self.current.append(data)


def main():
    source, target = HERE / 'source.body', HERE / 'view.json'
    assert not target.exists()
    parser = Paragraphs()
    parser.feed(source.read_text(encoding='utf-8'))
    value = {'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
             'paragraphs': [{'index': i, 'text': p} for i, p in enumerate(parser.paragraphs)], 'links': parser.links}
    target.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('N65 paragraphs', len(parser.paragraphs), 'links', len(parser.links))


if __name__ == '__main__':
    main()
