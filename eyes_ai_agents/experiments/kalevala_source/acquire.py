"""N54 exactly two public edition GETs, exact bytes, no retries or execution."""
import csv
import hashlib
import io
import json
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = HERE / 'resources'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.links = [], []

    def handle_data(self, value):
        self.text.append(value)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'a' and 'href' in attributes:
            href = attributes['href']
            if 'text/plain' in attributes.get('type', '') or '5186.txt' in href or 'pg5186.txt' in href:
                self.links.append(href)


def main():
    receipt_path, manifest_path = RES / 'receipt.json', HERE / 'source_manifest.json'
    assert not receipt_path.exists() and not manifest_path.exists(), 'Preserve acquisitions; no retries'
    RES.mkdir(exist_ok=True)
    discovery = json.loads((HERE / 'discovery.json').read_text(encoding='utf-8'))
    assert discovery['query_count'] == 1
    receipt = {'schema': 'eyes-kalevala-acquisition-v1', 'protocol_sha256': sha(HERE / 'PROTOCOL.md'),
               'discovery_sha256': sha(HERE / 'discovery.json'), 'acquirer_sha256': sha(__file__), 'requests': []}

    def acquire(ident, url):
        redirects = []

        class Redirects(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                redirects.append({'from': req.full_url, 'to': newurl, 'status': code})
                if len(redirects) > 3:
                    raise urllib.error.URLError('Redirect limit3 exceeded')
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        item = {'id': ident, 'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat(), 'redirects': redirects}
        data = None
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Noita-known-source-research/1.0', 'Accept-Encoding': 'identity'})
            with urllib.request.build_opener(Redirects()).open(req, timeout=40) as response:
                data = response.read(4_000_001)
                item.update(status=response.status, final_url=response.url, headers=dict(response.headers.items()))
        except urllib.error.HTTPError as exc:
            data = exc.read(4_000_001)
            item.update(status=exc.code, final_url=exc.url, headers=dict(exc.headers.items()), error=str(exc))
        except Exception as exc:
            item.update(status=None, error=repr(exc))
        item['body_complete'] = data is not None and len(data) <= 4_000_000
        if data is not None:
            path = RES / f'{ident}.bin'
            assert not path.exists()
            path.write_bytes(data)
            item.update(path=path.relative_to(ROOT).as_posix(), bytes=len(data), sha256=sha(path))
        receipt['requests'].append(item)
        receipt_path.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
        print(ident, item['status'], item.get('bytes'), item.get('error', ''), flush=True)
        assert item['status'] == 200 and item['body_complete'], 'UNKNOWN_SOURCE; no alternate acquisition permitted'
        return data, item

    metadata, first = acquire('metadata', discovery['selected_metadata_url'])
    parser = Metadata()
    parser.feed(metadata.decode('utf-8-sig'))
    visible = ' '.join(' '.join(parser.text).split())
    assert 'Crawford, John Martin' in visible and 'English' in visible and '5186' in visible
    links = sorted({urllib.parse.urljoin(first['final_url'], url) for url in parser.links})
    assert len(links) == 1, f'UNKNOWN_SOURCE_LINK: {links}'
    text, second = acquire('text', links[0])
    decoded = text.decode('utf-8-sig')
    assert 'JOHN MARTIN CRAWFORD' in decoded and 'Language: English' in decoded
    start = list(re.finditer(r'^\*\*\* START OF .*\*\*\*\s*$', decoded, re.M))
    end = list(re.finditer(r'^\*\*\* END OF .*\*\*\*\s*$', decoded, re.M))
    assert len(start) == len(end) == 1 and start[0].end() < end[0].start(), 'UNKNOWN_SOURCE_WRAPPER'
    normalized = ''.join(c for c in unicodedata.normalize('NFC', decoded[start[0].end():end[0].start()]).lower() if 'a' <= c <= 'z')
    assert 1036 <= len(normalized) <= 2000000, 'UNKNOWN_SOURCE_SIZE'
    localization = ROOT / 'experiments/book_source/resources/common.csv'
    assert sha(localization) == '85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
    rows = csv.reader(io.StringIO(localization.read_text(encoding='utf-8-sig'), newline=''))
    header = next(rows)
    assert header.count('en') == 1
    column = header.index('en')
    motivation = {row[0]: row[column] for row in rows if row and row[0] in {'item_mcguffin_12', 'action_kantele_a'}}
    assert motivation == {'item_mcguffin_12': 'Sampo', 'action_kantele_a': 'Kantele - note A'}
    manifest = {'schema': 'eyes-kalevala-source-v1', 'title': 'Kalevala : the Epic Poem of Finland — Complete',
                'edition_id': 5186, 'translator': 'John Martin Crawford', 'language': 'English',
                'receipt_sha256': sha(receipt_path), 'protocol_sha256': sha(HERE / 'PROTOCOL.md'),
                'metadata': first, 'text': second, 'normalized_letters': len(normalized),
                'normalized_sha256': hashlib.sha256(normalized.encode('ascii')).hexdigest(),
                'candidate_offsets': len(normalized) - 1036 + 1,
                'motivation_source_sha256': sha(localization), 'motivation': motivation,
                'limits': 'Literary candidate only; no Eye construction/source attribution. Metadata/text establish the hosted edition, not historical author intent or exact pre2020 bytes.'}
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print('Source manifest frozen BEFORE fitting:', sha(manifest_path))
    print('Letters:', len(normalized), 'candidate offsets:', manifest['candidate_offsets'])


if __name__ == '__main__':
    main()
