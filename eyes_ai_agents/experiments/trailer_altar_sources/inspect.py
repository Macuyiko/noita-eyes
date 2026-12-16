"""Separate N74 UTF-8 read-only reporter; never reruns extraction/acquisition."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    result = json.loads((ROOT / 'results/trailer_altar_sources_extraction.json').read_text())
    print('Saved extraction', result['mode'], len(result['blocks']), 'blocks', len(result['images']), 'images')
    for i in (4, 5):
        image = result['images'][i]
        print('SELECTED', i, image['path'], image['sha256'], image['bytes'])
        for block in image['nearby_blocks']:
            print('CONTEXT', block['index'], block['text'])
    for link in result['links']:
        print('LINK', link)


if __name__ == '__main__':
    main()
