"""Helpers to build and call the native scanner inside the pinned container."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
N = 83


def build():
    subprocess.run(["docker", "run", "--rm", "--mount", f"type=bind,source={HERE},target=/work",
                    "-w", "/work", "--entrypoint", "g++", IMAGE, "-std=c++17", "-O3",
                    "-march=native", "-fopenmp", "lbscan.cpp", "-o", "lbscan"], check=True, timeout=300)


def write_corpus(rows, name):
    text = "".join(" ".join(map(str, [len(r), *r])) + "\n" for r in rows)
    (HERE / name).write_text(text, encoding="ascii", newline="\n")


def engine(timeout=3600, **kw):
    """Run the scanner. Paths are relative to this directory."""
    args = [f"{k}={v}" for k, v in kw.items()]
    threads = str(kw.get("threads", 12))
    done = subprocess.run(["docker", "run", "--rm", f"--cpus={threads}",
                           "--mount", f"type=bind,source={HERE},target=/work", "-w", "/work",
                           "--entrypoint", "/work/lbscan", IMAGE, *args],
                          capture_output=True, text=True, timeout=timeout)
    if done.returncode != 0:
        raise RuntimeError(done.stderr + done.stdout)
    return done.stdout


def parse_hits(name):
    """Return (hits, stats, best). A hit is (deck_desc, clock, var, x, j, kused, ntrig, pos0)."""
    hits, stats, best = [], {}, None
    for line in (HERE / name).read_text().splitlines():
        if line.startswith("HIT "):
            deck, clock, key, pos0, tail = [part.split() for part in line[4:].split("|")]
            hits.append((tuple(map(int, deck)), int(clock[0]), *map(int, key),
                         *map(int, tail), tuple(map(int, pos0))))
        elif line.startswith("STATS "):
            stats = {k: float(v) if "." in v else int(v)
                     for k, v in (item.split("=") for item in line[6:].split())}
        elif line.startswith("BEST "):
            best = line[5:]
    return hits, stats, best


def deck_from_pos0(pos0):
    deck = [0] * N
    for symbol, slot in enumerate(pos0):
        deck[slot] = symbol
    return deck
