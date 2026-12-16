"""N74 passive export extraction, no rendering, requests or source execution."""
import base64
import hashlib
import io
import json
import re
import stat
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EXTENSIONS = {'.html', '.htm', '.txt', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.css'}


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return ' '.join(text.split())


class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.images, self.links = [], [], []
        self.active = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            assert self.active is None
            self.active = {'index': len(self.blocks), 'tag': tag, 'chunks': []}
        elif tag == 'br' and self.active is not None:
            self.active['chunks'].append(' ')
        if tag == 'img':
            self.images.append({'index': len(self.images), 'block_index': self.active['index'] if self.active else len(self.blocks),
                                'attrs': attrs})
        if tag == 'a' and attrs.get('href'):
            url = attrs['href']
            parsed = urlparse(url)
            if parsed.netloc == 'www.google.com' and parsed.path == '/url':
                url = parse_qs(parsed.query).get('q', [url])[0]
            self.links.append({'index': len(self.links), 'block_index': self.active['index'] if self.active else len(self.blocks), 'url': url})

    def handle_data(self, data):
        if self.active is not None:
            self.active['chunks'].append(data)

    def handle_endtag(self, tag):
        if self.active is not None and tag == self.active['tag']:
            self.blocks.append({'index': self.active['index'], 'tag': tag, 'text': normalize(''.join(self.active['chunks']))})
            self.active = None


def main():
    result_path = ROOT / 'results/trailer_altar_sources_extraction.json'
    assert not result_path.exists()
    receipt = json.loads((ROOT / 'results/trailer_altar_sources_receipt.json').read_text())
    assert len(receipt['requests']) == 2 and all(r['status'] == 200 for r in receipt['requests'])
    for r in receipt['requests']:
        data = (ROOT / r['path']).read_bytes()
        assert len(data) == r['bytes'] and digest_bytes(data) == r['sha256']
    data = (HERE / 'cache/A02.body').read_bytes()
    assets = HERE / 'assets'
    assets.mkdir(exist_ok=True)
    members, mode = [], 'plain_HTML'
    if zipfile.is_zipfile(io.BytesIO(data)):
        mode = 'ZIP_HTML'
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos = z.infolist()
            assert len(infos) <= 300 and sum(i.file_size for i in infos) <= 50 * 1024 ** 2
            for info in infos:
                path = PurePosixPath(info.filename)
                assert not path.is_absolute() and '..' not in path.parts and '\\' not in info.filename and ':' not in info.filename
                assert info.file_size <= 8 * 1024 ** 2 and not stat.S_ISLNK(info.external_attr >> 16)
                if info.is_dir() or path.suffix.lower() not in EXTENSIONS:
                    continue
                output = assets / info.filename
                assert not output.exists()
                output.parent.mkdir(parents=True, exist_ok=True)
                body = z.read(info)
                output.write_bytes(body)
                members.append({'member': info.filename, 'path': output.relative_to(ROOT).as_posix(), 'sha256': digest_bytes(body), 'bytes': len(body)})
        htmls = [m for m in members if Path(m['path']).suffix.lower() in ('.html', '.htm')]
        assert len(htmls) == 1
        text = (ROOT / htmls[0]['path']).read_text(encoding='utf-8-sig')
    else:
        text = data.decode('utf-8-sig')
    parser = Document()
    parser.feed(text)
    assert parser.active is None
    total_bytes = 0
    assert len(parser.images) <= 300
    for image in parser.images:
        src = image['attrs'].get('src', '')
        image['path'], image['sha256'], image['bytes'] = None, None, None
        if src.startswith('data:'):
            match = re.fullmatch(r'data:image/(png|jpeg|gif|webp);base64,([A-Za-z0-9+/=\r\n]+)', src)
            assert match, 'Unsupported or malformed data image; preserve original, do not execute'
            body = base64.b64decode(match[2], validate=True)
            assert len(body) <= 8 * 1024 ** 2
            total_bytes += len(body)
            assert total_bytes <= 50 * 1024 ** 2
            ext = 'jpg' if match[1] == 'jpeg' else match[1]
            output = assets / f"image{image['index']:03}.{ext}"
            assert not output.exists()
            output.write_bytes(body)
            image.update(path=output.relative_to(ROOT).as_posix(), sha256=digest_bytes(body), bytes=len(body), mime=f'image/{match[1]}')
            image['attrs']['src'] = f"EMBEDDED_DATA_SHA256:{image['sha256']}"
        elif mode == 'ZIP_HTML' and not urlparse(src).scheme:
            member = next((m for m in members if m['member'] == src), None)
            if member:
                image.update(path=member['path'], sha256=member['sha256'], bytes=member['bytes'])
        before = [b for b in parser.blocks if b['index'] < image['block_index'] and b['text']][-3:]
        after = [b for b in parser.blocks if b['index'] >= image['block_index'] and b['text']][:3]
        image['nearby_blocks'] = before + after
    readable = HERE / 'document_blocks.txt'
    assert not readable.exists()
    image_ids = {}
    for image in parser.images:
        image_ids.setdefault(image['block_index'], []).append(image['index'])
    lines = []
    for block in parser.blocks:
        if block['index'] in image_ids:
            lines.append('IMAGES ' + ','.join(map(str, image_ids[block['index']])))
        if block['text']:
            lines.append(f"P{block['index']:03}: {block['text']}")
    readable.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    result = {'status': 'PASSIVE_DOCUMENT_EXTRACTION_PENDING_REVIEW', 'mode': mode, 'blocks': parser.blocks,
              'images': parser.images, 'links': parser.links, 'zip_members': members,
              'html_source_sha256': digest_bytes(data), 'readable_path': readable.relative_to(ROOT).as_posix(),
              'readable_sha256': digest_bytes(readable.read_bytes())}
    result_path.write_text(json.dumps(result, indent=2) + '\n')
    print('N74 extracted', len(parser.blocks), 'blocks', len(parser.images), 'images', len(parser.links), 'links', mode)
    for link in parser.links:
        if not link['url'].startswith('#'):
            print('LINK', link)
    for image in parser.images:
        print('IMAGE', image['index'], image['path'], 'near', [(b['index'], b['text'][:90]) for b in image['nearby_blocks']])


if __name__ == '__main__':
    main()
