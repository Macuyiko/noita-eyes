"""N51 bounded GET acquisition for exact bytes/headers, never executes sources."""
import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESOURCES = HERE / 'resources'
REQUESTS = [
    ('A02', 'press', 'https://noitagame.com/press/'),
    ('A03', 'attribution', 'https://raw.githubusercontent.com/mvelzel/eye-vibe/main/docs/forty-eighth-petri-eye-attribution-2026-07-26.md'),
    ('A04', 'discord_original', 'https://discord.com/channels/453998283174576133/626180507323072512/827647292805742683'),
    ('A05', 'pse', 'https://puzzling.stackexchange.com/questions/119923/noita-eye-glyphs'),
    ('A06', 'intro', 'https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/export?format=txt'),
    ('A07', 'nolla', 'https://nollagames.com/'),
    ('A08', 'wiki', 'https://noita.wiki.gg/wiki/Eye_Messages'),
    ('A09', 'podcast', 'https://eggplant.show/into-the-depths-noita-part-5'),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    receipt_path = RESOURCES / 'receipt.json'
    assert not receipt_path.exists(), 'Preserve original source acquisitions; no automatic retries'
    RESOURCES.mkdir(exist_ok=True)
    discovery = json.loads((HERE / 'discovery.json').read_text())
    assert len(discovery['queries']) == 8 and len(REQUESTS) + len(discovery['tool_page_acquisitions']) <= 12
    receipt = {'schema': 'eyes-construction-acquisition-v1', 'discovery_sha256': sha(HERE / 'discovery.json'),
               'protocol_sha256': sha(HERE / 'PROTOCOL.md'), 'acquirer_sha256': sha(Path(__file__)),
               'tool_page_acquisitions': discovery['tool_page_acquisitions'], 'requests': [],
               'budget_max_explicit_acquisitions': 12}
    for ident, label, url in REQUESTS:
        redirects = []

        class Redirects(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                redirects.append({'from': req.full_url, 'to': newurl, 'status': code})
                if len(redirects) > 3:
                    raise urllib.error.URLError('Frozen redirect limit3 exceeded')
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        item = {'id': ident, 'label': label, 'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                'redirects': redirects, 'method': 'GET', 'execution': 'BYTES_ONLY_NEVER_EXECUTED'}
        data = None
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'Noita-source-audit/1.0 (+read-only-research)', 'Accept-Encoding': 'identity'})
            with urllib.request.build_opener(Redirects()).open(request, timeout=35) as response:
                data = response.read(4_000_001)
                item.update({'status': response.status, 'final_url': response.url, 'headers': dict(response.headers.items())})
                if len(data) > 4_000_000:
                    item['error'] = 'Body exceeds frozen4MBresource limit; retained prefix, not a full source'
                    item['body_complete'] = False
                else:
                    item['body_complete'] = True
        except urllib.error.HTTPError as exc:
            data = exc.read(4_000_001)
            item.update({'status': exc.code, 'final_url': exc.url, 'headers': dict(exc.headers.items()),
                         'error': str(exc), 'body_complete': len(data) <= 4_000_000})
        except Exception as exc:
            item.update({'status': None, 'error': repr(exc), 'body_complete': False})
        if data is not None:
            destination = RESOURCES / f'{ident}_{label}.bin'
            assert not destination.exists()
            destination.write_bytes(data)
            item.update({'path': str(destination.relative_to(ROOT)).replace('\\', '/'), 'bytes': len(data), 'sha256': sha(destination)})
        receipt['requests'].append(item)
        receipt['explicit_acquisitions_used'] = len(receipt['requests']) + len(receipt['tool_page_acquisitions'])
        receipt_path.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
        print(ident, label, item['status'], item.get('bytes'), item.get('error', ''), flush=True)
    print('Receipt SHA256:', sha(receipt_path))


if __name__ == '__main__':
    main()
