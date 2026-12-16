"""Fetch and hash only the two preregistered public-domain language resources."""
import json
import urllib.request
from datetime import datetime, timezone

from language import HERE, URLS, MODES, file_hash, build_model


def main():
    directory = HERE / 'resources'
    directory.mkdir(exist_ok=True)
    records = {}
    for language, url in URLS.items():
        target = directory / (language + '.txt')
        if not target.exists():
            request = urllib.request.Request(url, headers={'User-Agent': 'Noita-research/1.0 (public-domain language calibration)'})
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read()
            target.write_bytes(raw)
        raw = target.read_text(encoding='utf-8-sig')
        assert 'Project Gutenberg' in raw
        assert ('Language: English' if language == 'en' else 'Language: Finnish') in raw
        records[language] = {'url': url, 'sha256': file_hash(target), 'bytes': target.stat().st_size,
                             'retrieved_or_verified_utc': datetime.now(timezone.utc).isoformat()}
    receipt = {'resources': records, 'modes': {}}
    for mode in MODES:
        model = build_model(mode)
        receipt['modes'][mode] = {key: model[key] for key in (
            'alphabet', 'normalized_sha256', 'model_sha256', 'train_chars')}
        receipt['modes'][mode]['normalized_chars'] = len(model['values'])
    target = HERE / 'resources/receipt.json'
    if target.exists():
        previous = json.loads(target.read_text())
        assert previous['modes'] == receipt['modes']
        assert all(previous['resources'][key]['sha256'] == item['sha256'] for key, item in records.items())
        print('Existing frozen receipt verified; not overwritten')
    else:
        target.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
