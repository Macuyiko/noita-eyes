import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
prime = 83


def main():
    source = (ROOT / "data/corpus.json").read_bytes()
    result = json.loads((HERE / "result.json").read_bytes())
    full = json.loads(source)["full"]
    assert result["corpus_sha256"] == hashlib.sha256(source).hexdigest()
    assert result["code_sha256"] == hashlib.sha256((HERE / "check.py").read_bytes()).hexdigest()
    witness = result["witness"]
    chart = {int(label): coordinate for label, coordinate in witness["chart"].items()}
    decoder = {coordinate: label for label, coordinate in chart.items()}
    assert set(decoder) == set(chart) == set(range(prime))
    key = witness["replay_key"]
    # Reconstruct literal one-step function tables and check invertibility
    # exhaustively, independent of the producer's matrix inverse.
    maps = []
    field = range(prime)
    for ((a, b), (c, d)), (e, f) in key["updates"]:
        destinations = [prime * ((a * x + b * y - e) % prime)
                        + (c * x + d * y - f) % prime for x in field for y in field]
        assert len(set(destinations)) == prime**2
        maps.append(destinations)
    maps.append(list(range(prime**2)))
    count = 0
    for (panel, start, end), (x, y) in zip(result["windows"], key["initial_states"]):
        state = prime * x + y
        for input_, expected in zip(key["input_word"], full[panel][start:end]):
            output = decoder[(state // prime + input_) % prime]
            assert output == expected
            assert (chart[output] - state // prime) % prime == input_
            state = maps[input_][state]
            count += 1
    assert count == 108
    print(f"PASS. {count} ciphertext values replayed, {len(maps)} updates bijective.")


if __name__ == "__main__":
    main()
