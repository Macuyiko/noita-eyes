"""N42 fixed fresh sources and plants. Truth is not passed to the wrapper."""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_assignment.inputs import source, encode, digest, sha, NAMES, LENGTHS, prefix

SEED = 2026102842


def plant(index, letters):
    offset = 212000 + 1200 * index
    passage = letters[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': index, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT', 'available_cells': len(passage)}
    rng = random.Random(SEED + 100 + index)
    initial = rng.sample(range(83), 83)
    selectors = rng.sample(range(1, 83), 26)
    plain, raw, at = {}, {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + length]
        raw[name] = encode([selectors[c] for c in plain[name]], initial)
        at += length
    return {'index': index, 'offset': offset, 'status': 'AVAILABLE', 'initial': initial,
            'selectors': selectors, 'plain': plain, 'raw': raw}
