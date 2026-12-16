"""Isolated N70 fitter; input contract excludes all truth and source fields."""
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
        assert set(d.files) == {'raw', 'lengths', 'logp', 'offsets', 'n', 'alphabet', 'cap', 'start_seeds', 'fit_seeds', 'sweeps'}
        fit = engine.fit(d['raw'], d['lengths'], d['logp'], d['offsets'], int(d['n']), int(d['alphabet']), int(d['cap']),
                         d['start_seeds'], d['fit_seeds'], int(d['sweeps']))
    fit['worker_input_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    output.write_bytes(gzip.compress(json.dumps(fit, separators=(',', ':')).encode(), mtime=0))
    print('N70 worker finished', fit['assignment_calls'], fit['phase_enumerations'], flush=True)


if __name__ == '__main__':
    main()
