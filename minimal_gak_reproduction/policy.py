"""Corpus loading, eye-inspector pattern policies, and independent auditing."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SIZE = 83


def load_corpus(path: Path | None = None) -> dict[str, list[int]]:
    """Load the 9-message (1,036-card) authoritative ciphertext corpus."""
    target = path or (HERE / "data.json")
    return json.loads(target.read_text(encoding="utf-8"))["full"]


# ---------------------------------------------------------------------------
# Isomorph pattern generation (port of the eye-inspector algorithm)
# ---------------------------------------------------------------------------

def pattern_of(window: list[int]) -> str:
    counts: dict[int, int] = {}
    for value in window:
        counts[value] = counts.get(value, 0) + 1
    labels: dict[int, str] = {}
    chars: list[str] = []
    for value in window:
        if counts[value] > 1:
            labels.setdefault(value, chr(65 + len(labels)))
            chars.append(labels[value])
        else:
            chars.append(".")
    return "".join(chars)


def _binomial_score(pattern: str, instances: int, alphabet: int = 83,
                    total: int = 1036, messages: int = 9) -> float:
    seen: set[str] = set()
    repeats = 0
    for ch in pattern:
        if ch != ".":
            repeats += ch in seen
            seen.add(ch)
    if repeats == 1:
        return 0.0
    p = alphabet ** -repeats
    trials = total - messages * len(pattern)
    tail = previous = 0.0
    for k in range(instances, instances + 30):
        tail += math.comb(trials, k) * (1 - p) ** (trials - k) * (p ** k)
        if tail == previous:
            break
        previous = tail
    return -math.log10(tail)


def _subpattern(pattern: str, offset: int, length: int) -> str:
    sub = pattern[offset:offset + length]
    counts: dict[str, int] = {}
    for ch in sub:
        if ch != ".":
            counts[ch] = counts.get(ch, 0) + 1
    remap: dict[str, str] = {}
    out: list[str] = []
    for ch in sub:
        if ch == "." or counts[ch] < 2:
            out.append(".")
        else:
            remap.setdefault(ch, chr(65 + len(remap)))
            out.append(remap[ch])
    return "".join(out)


def generate_inspector_patterns(
    corpus: dict[str, list[int]],
    max_length: int = 100,
    min_values: int = 2,
    shared_sections: bool = True,
    remove_redundant: bool = True,
) -> list[dict]:
    """Find non-redundant repeated-card patterns across the 9 messages."""
    rows = [corpus[n] for n in NAMES]
    found: dict[str, list[tuple[int, int]]] = {}
    for length in range(2, max_length + 1):
        for m, row in enumerate(rows):
            for i in range(len(row) - length + 1):
                window = row[i:i + length]
                if window[0] != window[-1]:
                    inner = window[1:-1]
                    if not (window[0] in inner and window[-1] in inner):
                        continue
                pat = pattern_of(window)
                if "A" in pat:
                    found.setdefault(pat, []).append((m, i))

    kept: dict[str, list[tuple[int, int]]] = {}
    for pat, insts in found.items():
        if len(set(pat) - {"."}) < min_values or len(insts) < 2:
            continue
        if not shared_sections and len({tuple(rows[m][i:i + len(pat)]) for m, i in insts}) < 2:
            continue
        kept[pat] = insts

    if remove_redundant:
        final = {}
        for pat, insts in kept.items():
            redundant = any(
                len(other) > len(pat)
                and all(
                    any(
                        m2 == m and s2 <= s and s2 + len(other) >= s + len(pat)
                        and _subpattern(other, s - s2, len(pat)) == pat
                        for m2, s2 in kept[other]
                    )
                    for m, s in insts
                )
                for other in kept
                if other != pat
            )
            if not redundant:
                final[pat] = insts
        kept = final

    ranked = sorted(kept.items(), key=lambda item: -_binomial_score(item[0], len(item[1])))
    return [
        {
            "pattern": pat,
            "score": round(_binomial_score(pat, len(insts)), 2),
            "instances": [(NAMES[m], s) for m, s in insts],
        }
        for pat, insts in ranked
    ]


# ---------------------------------------------------------------------------
# Equivalence-class compilation & merging
# ---------------------------------------------------------------------------

def merge_groups(*group_lists: list[list[tuple[str, int]]]) -> list[list[tuple[str, int]]]:
    """Transitively merge cell equality groups and sort canonically."""
    parent: dict[tuple[str, int], tuple[str, int]] = {}

    def find(cell: tuple[str, int]) -> tuple[str, int]:
        parent.setdefault(cell, cell)
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for groups in group_lists:
        for group in groups:
            if not group:
                continue
            root = find(tuple(group[0]))
            for cell in group[1:]:
                other = find(tuple(cell))
                if other != root:
                    parent[other] = root

    buckets: dict[tuple[str, int], list[tuple[str, int]]] = {}
    for cell in parent:
        buckets.setdefault(find(cell), []).append(cell)
    merged = [
        sorted(g, key=lambda c: (NAMES.index(c[0]), c[1]))
        for g in buckets.values()
        if len(g) > 1
    ]
    merged.sort(key=lambda g: (NAMES.index(g[0][0]), g[0][1]))
    return merged


def prefix_groups(corpus: dict[str, list[int]]) -> list[list[tuple[str, int]]]:
    """Post-marker matching ciphertext prefixes (positions >= 1 until mismatch)."""
    pairs: list[list[tuple[str, int]]] = []
    for i, a in enumerate(NAMES):
        for b in NAMES[i + 1:]:
            end = 1
            while end < min(len(corpus[a]), len(corpus[b])) and corpus[a][end] == corpus[b][end]:
                pairs.append([(a, end), (b, end)])
                end += 1
    return merge_groups(pairs)


def literal_sections(corpus: dict[str, list[int]], min_len: int = 2) -> list[list[tuple[str, int]]]:
    """Every aligned stretch (>= min_len) of identical ciphertext across two messages."""
    groups: list[list[tuple[str, int]]] = []
    for i, a in enumerate(NAMES):
        for b in NAMES[i + 1:]:
            ra, rb = corpus[a], corpus[b]
            t = 0
            while t < min(len(ra), len(rb)):
                end = t
                while end < min(len(ra), len(rb)) and ra[end] == rb[end]:
                    end += 1
                if end - t >= min_len:
                    for s in range(t, end):
                        groups.append([(a, s), (b, s)])
                t = end + 1 if end == t else end
    return merge_groups(groups)


POLICY_TARGETS = (
    "none",
    "site15_e4c0",
    "site18_e4c0",
    "site18_e4c0_prefix_markers",
    "site18_e4c0_lit",
)


def build_policy(corpus: dict[str, list[int]], target: str) -> tuple[list[list[tuple[str, int]]], list[dict]]:
    """Compile equality classes and pattern metadata for a named policy target."""
    if target == "none":
        return [], []
    if target not in POLICY_TARGETS:
        raise ValueError(f"unknown target {target!r}; choose from {POLICY_TARGETS}")

    min_values = 3 if target == "site15_e4c0" else 2
    items = generate_inspector_patterns(corpus, max_length=100, min_values=min_values,
                                        shared_sections=True, remove_redundant=True)
    raw_groups: list[list[tuple[str, int]]] = []
    report: list[dict] = []
    for idx, item in enumerate(items, 1):
        pat = item["pattern"]
        instances = item["instances"]
        skips: dict[tuple[str, int], set[int]] = {}
        for inst in instances:
            # Unlink E4:68 everywhere to avoid the certified card-26 top-card contradiction.
            if inst[0] == "E4" and inst[1] <= 68 < inst[1] + len(pat):
                skips[inst] = {68 - inst[1]}
        for col in range(len(pat)):
            cells = [(m, s + col) for m, s in instances if col not in skips.get((m, s), set())]
            if len(cells) > 1:
                raw_groups.append(cells)
        report.append({
            "key": f"site{idx:02d}",
            "pattern": pat,
            "score": item["score"],
            "instances": [list(inst) for inst in instances],
            "skipped_columns": {f"{m}@{s}": sorted(cols) for (m, s), cols in skips.items()},
        })

    classes = merge_groups(raw_groups)
    if target == "site18_e4c0_prefix_markers":
        classes = merge_groups(classes, prefix_groups(corpus))
    elif target == "site18_e4c0_lit":
        classes = merge_groups(classes, literal_sections(corpus))
    return classes, report


def top_card_screen(corpus: dict[str, list[int]], classes: list[list[tuple[str, int]]]) -> list[dict]:
    """Necessary condition: cards on top before an aligned equality chain move identically."""
    cell_class = {cell: idx for idx, group in enumerate(classes) for cell in group}
    conflicts: list[dict] = []
    for group in classes:
        for a in group:
            for b in group:
                if a >= b:
                    continue
                (ma, ta), (mb, tb) = a, b
                if (ma, ta - 1) in cell_class and cell_class.get((mb, tb - 1)) == cell_class[(ma, ta - 1)]:
                    continue
                if ta < 1 or tb < 1:
                    continue
                top_a, top_b = corpus[ma][ta - 1], corpus[mb][tb - 1]
                offset = 0
                while (ta + offset < len(corpus[ma]) and tb + offset < len(corpus[mb])
                       and (ma, ta + offset) in cell_class
                       and cell_class[(ma, ta + offset)] == cell_class.get((mb, tb + offset))):
                    ca, cb = corpus[ma][ta + offset], corpus[mb][tb + offset]
                    if (ca == top_a) != (cb == top_b):
                        conflicts.append({
                            "cells": [list(a), list(b)],
                            "top_cards": [top_a, top_b],
                            "offset": offset,
                            "cards": [ca, cb],
                        })
                        break
                    offset += 1
    return conflicts


# ---------------------------------------------------------------------------
# Independent replay & policy auditing
# ---------------------------------------------------------------------------

def audit_witness(
    corpus: dict[str, list[int]],
    document: dict,
    classes: list[list[tuple[str, int]]] | None = None,
    exclusive_markers: bool = False,
    max_run: int | None = None,
) -> dict:
    """Independently verify full 1,036-card forward replay, selector decoding, and policy."""
    size = document.get("deck_size", SIZE)
    initial = document.get("initial_deck", list(range(size)))
    ops = document["operations"]
    if not ops or sorted(initial) != list(range(size)):
        raise ValueError("invalid initial_deck or empty operations")
    if any(sorted(op) != list(range(size)) for op in ops):
        raise ValueError("operation row is not a permutation")
    if len({op[0] for op in ops}) != len(ops):
        raise ValueError("operation selectors op[0] are not distinct")
    if document.get("alphabet_size", len(ops)) != len(ops):
        raise ValueError("alphabet_size mismatch")
    if set(document["plaintexts"]) != set(corpus):
        raise ValueError("message keys differ from authoritative corpus")

    selectors = {op[0]: s for s, op in enumerate(ops)}
    total_cards = 0
    used: set[int] = set()
    for name, ct in corpus.items():
        pt = document["plaintexts"][name]
        if len(pt) != len(ct):
            raise ValueError(f"length mismatch in {name}: {len(pt)} != {len(ct)}")
        replay_deck = list(initial)
        decode_deck = list(initial)
        for t, (sym, card) in enumerate(zip(pt, ct)):
            if not (0 <= sym < len(ops)):
                raise ValueError(f"symbol out of range at {name}:{t}")
            replay_deck = [replay_deck[i] for i in ops[sym]]
            if replay_deck[0] != card:
                raise ValueError(f"forward replay mismatch at {name}:{t}")
            recovered = selectors.get(decode_deck.index(card))
            if recovered != sym:
                raise ValueError(f"selector decode mismatch at {name}:{t}")
            decode_deck = [decode_deck[i] for i in ops[recovered]]
            used.add(sym)
            total_cards += 1

    groups_ok = 0
    if classes:
        for group in classes:
            vals = {document["plaintexts"][n][t] for n, t in group}
            if len(vals) != 1:
                raise ValueError(f"equality group violated: {group}")
            groups_ok += 1

    markers = [document["plaintexts"][n][0] for n in NAMES if document["plaintexts"][n]]
    if exclusive_markers:
        if len(set(markers)) != len(corpus):
            raise ValueError("markers are not mutually distinct")
        marker_set = set(markers)
        if any(s in marker_set for row in document["plaintexts"].values() for s in row[1:]):
            raise ValueError("marker symbol appears in a message body")

    longest_run = 0
    for row in document["plaintexts"].values():
        prev, run_len = None, 0
        for s in row[1:]:
            run_len = run_len + 1 if s == prev else 1
            prev = s
            longest_run = max(longest_run, run_len)
    if max_run is not None and longest_run > max_run:
        raise ValueError(f"max body run {longest_run} exceeds cap {max_run}")

    return {
        "status": "verified_full_witness",
        "cards": total_cards,
        "alphabet_size": len(ops),
        "used_symbols": len(used),
        "policy_groups_satisfied": groups_ok,
        "policy_groups_total": len(classes) if classes else 0,
        "exclusive_markers": exclusive_markers,
        "max_body_run": longest_run,
        "corpus_sha256": hashlib.sha256(json.dumps(corpus, sort_keys=True).encode()).hexdigest(),
    }


def audit_frontier(
    corpus: dict[str, list[int]],
    document: dict,
    classes: list[list[tuple[str, int]]] | None = None,
    exclusive_markers: bool = False,
    max_run: int | None = None,
) -> dict:
    """Audit a partial assigned-prefix frontier against the projected equality policy."""
    partial_corpus = {n: corpus[n][:len(document["plaintexts"][n])] for n in corpus}
    projected = []
    if classes:
        for group in classes:
            sub = [(n, t) for n, t in group if t < len(partial_corpus[n])]
            if len(sub) > 1:
                projected.append(sub)
    report = audit_witness(partial_corpus, document, projected,
                           exclusive_markers=False, max_run=max_run)
    if exclusive_markers:
        markers = [row[0] for row in document["plaintexts"].values() if row]
        if len(set(markers)) != len(markers):
            raise ValueError("assigned markers are not distinct")
        marker_set = {corpus[n][0] for n in corpus}
        # Map assigned marker symbols through op[0] selectors
        selectors = [op[0] for op in document["operations"]]
        if any(selectors[s] in marker_set for row in document["plaintexts"].values() for s in row[1:]):
            raise ValueError("marker selector appears in assigned body")
    report["status"] = "verified_frontier_prefix"
    return report
