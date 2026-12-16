"""N68 fitting process receives only equality classes, frozen LM and seeds."""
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
    with np.load(source, allow_pickle=False) as data:
        assert set(data.files) == {'groups', 'lengths', 'logp', 'offsets', 'alphabet', 'start_seeds', 'fit_seeds'}
        result = engine.fit(data['groups'], data['lengths'], data['logp'], data['offsets'], int(data['alphabet']),
                            data['start_seeds'], data['fit_seeds'])
    result['worker_input_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    output.write_bytes(gzip.compress(json.dumps(result, separators=(',', ':')).encode(), mtime=0))
    print('N68 worker finished', result['assignment_calls'], result['restarts'][result['selected_restart']]['best_score'], flush=True)


if __name__ == '__main__':
    main()
