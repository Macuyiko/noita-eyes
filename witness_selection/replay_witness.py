"""Verify a standalone ordinary-GAK witness. Python standard library only.

Run: python replay_witness.py [witness_26.json | witness_37.json | witness_68.json]
"""

import json
import sys
from pathlib import Path


path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("witness_68.json")
data = json.loads(path.read_text(encoding="utf-8"))
deck = data["initial_deck"]
operations = data["operations"]
expected = data["ciphertexts"]
plaintexts = data["plaintexts"]
n = data["deck_size"]

if sorted(deck) != list(range(n)) or len(operations) != data["alphabet_size"]:
    raise ValueError("Invalid initial deck or alphabet size")
if any(sorted(operation) != list(range(n)) for operation in operations):
    raise ValueError("An operation is not a complete deck permutation")
if len({operation[0] for operation in operations}) != len(operations):
    raise ValueError("Symbols are not immediately plaintext-reversible")
if len(expected) != 9 or set(expected) != set(plaintexts):
    raise ValueError("Expected nine matching message names")

used_symbols = set()
total = 0
for name, ciphertext in expected.items():
    state = deck[:]
    symbols = plaintexts[name]
    if len(symbols) != len(ciphertext):
        raise ValueError(f"{name}: plaintext and ciphertext lengths differ")
    output = []
    for symbol in symbols:
        if not isinstance(symbol, int) or not 0 <= symbol < len(operations):
            raise ValueError(f"{name}: invalid plaintext symbol {symbol!r}")
        used_symbols.add(symbol)
        state = [state[old_position] for old_position in operations[symbol]]
        output.append(state[0])
    if output != ciphertext:
        first = next(i for i, (a, b) in enumerate(zip(output, ciphertext)) if a != b)
        raise ValueError(f"{name}: mismatch at full-message position {first + 1}")
    total += len(output)
    print(f"{name}: {len(output)}/{len(ciphertext)} exact")

if used_symbols != set(range(len(operations))):
    raise ValueError("Not every listed plaintext symbol is used")
print(f"PASS: {total}/{total} cards, {len(operations)} reversible symbols, all 9 messages")
