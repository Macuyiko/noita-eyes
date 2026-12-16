"""N75 isolated fitting worker: prefix codes and LM/seeds only."""
import gzip
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import engine


def main():
    source, output = map(Path, sys.argv[1:])
    assert not output.exists()
    with np.load(source, allow_pickle=False) as d:
        assert set(d.files) == {'prefix_codes', 'prefix_lengths', 'quad', 'unigrams', 'start_seeds', 'fit_seeds', 'proposals'}
        result = engine.fit(d['prefix_codes'], d['prefix_lengths'], d['quad'], d['unigrams'], d['start_seeds'], d['fit_seeds'], int(d['proposals']))
    result['worker_input_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    output.write_bytes(gzip.compress(json.dumps(result, separators=(',', ':')).encode(), mtime=0))
    print('N75 prefix worker finished', result['proposals'], result['prefix_score'], flush=True)


if __name__ == '__main__':
    main()
