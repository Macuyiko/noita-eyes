"""N59 bounded public-byte acquisition; never executes fetched content."""
import concurrent.futures
import datetime
import hashlib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INITIAL = [
    ('A01', 'https://raw.githubusercontent.com/mvelzel/eye-vibe/main/docs/public-automaton-screen-results-2026-07-30.md'),
    ('A02', 'https://raw.githubusercontent.com/mvelzel/eye-vibe/main/src/eye_mystery/public_automaton.py'),
    ('A03', 'https://raw.githubusercontent.com/hansborr/noita-eye-puzzle-scratchpad/main/README.md'),
    ('A04', 'https://vibeagentmaking.com/blog/noita-s-eye-messages-in-one-evening-seven-of-the-nine-known-rules-and-the-conclusion-i-had-to-take-back/'),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(item):
    identifier, url = item
    directory = HERE / 'sources'
    directory.mkdir(exist_ok=True)
    destination = directory / (identifier + '.body')
    assert not destination.exists()
    record = {'id': identifier, 'requested_url': url, 'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    request = urllib.request.Request(url, headers={'User-Agent': 'NoitaResearch/1.0 (read-only bounded source audit)'})
    try:
        response = urllib.request.urlopen(request, timeout=45)
    except urllib.error.HTTPError as error:
        response = error
    except Exception as error:
        record.update(status=None, error_type=type(error).__name__, error=str(error), body=None)
        return record
    with response:
        content = response.read()
        record.update(status=response.code, final_url=response.geturl(), headers=dict(response.headers.items()))
        destination.write_bytes(content)
        record.update(body=destination.relative_to(ROOT).as_posix(), bytes=len(content), sha256=sha(destination))
    return record


def main():
    # Later batches can specify an explicit JSON list of [id,url] pairs, never a crawl.
    tasks = INITIAL if len(sys.argv) == 1 else json.loads(Path(sys.argv[1]).read_text())
    existing = sorted(HERE.glob('receipt_*.json'))
    count = sum(len(json.loads(p.read_text())['acquisitions']) for p in existing)
    assert count + len(tasks) <= 8
    used = {a['id'] for p in existing for a in json.loads(p.read_text())['acquisitions']}
    assert len({a for a, _ in tasks}) == len(tasks) and not used.intersection(a for a, _ in tasks)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, tasks))
    receipt = {'scope': 'Explicit bounded unauthenticated HTTPS attempts; automatic HTTP redirects may occur',
               'acquisitions': records,
               'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in (Path(__file__), HERE / 'PROTOCOL.md', HERE / 'discovery.json')}}
    output = HERE / f'receipt_{len(existing) + 1}.json'
    assert not output.exists()
    output.write_text(json.dumps(receipt, indent=2) + '\n')
    for record in records:
        print(record['id'], record['status'], record.get('bytes'), record.get('error'), record['requested_url'])
    print('Receipt', sha(output))


if __name__ == '__main__':
    main()
