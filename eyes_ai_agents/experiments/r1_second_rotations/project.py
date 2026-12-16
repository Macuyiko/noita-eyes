"""Project the consecutive-alias model onto its first two boundaries."""
from itertools import permutations
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'r1_separator_rotations'))
from search import fallback_length, feasible_phases, narrow, place


def boundary_prefix(row, deck, steps, limit):
    """Direct test on a physical deck, ending just after the requested boundary."""
    count = phase = 0
    previous = None
    boundaries = []
    for t, card in enumerate(row):
        if card in deck[:4]:
            expected = phase % 4
            if deck[expected] == previous:
                expected = (expected + 1) % 4
            if deck[expected] != card:
                return None
            boundaries.append(t)
            count += 1
            if count == limit:
                break
            step = steps[phase % 2] % len(deck)
            deck = deck[step:] + deck[:step]
            phase = 0
        else:
            phase += 1
        previous = card
    return tuple(boundaries)


class Projection:
    def __init__(self, rows, steps, n=83, residues=True, seconds=45, nodes=500_000):
        assert all(a != b for row in rows for a, b in zip(row, row[1:]))
        self.rows, self.steps, self.n, self.residues = rows, steps, n, residues
        self.all_slots = (1 << n) - 1
        self.fallback = [[fallback_length(row, start) for start in range(len(row))]
                         for row in rows] if residues else None
        self.nodes = 0
        self.deadline = perf_counter() + seconds
        self.cap = nodes

    def within_budget(self):
        return self.nodes < self.cap and perf_counter() < self.deadline

    def add_residue(self, previous, phase):
        return previous | (1 << (phase % 2)) | (4 << (phase % 3))

    def first_state(self, history):
        allowed = [self.all_slots] * self.n
        masks = {}
        fronts = {}
        for panel, (row, end) in enumerate(zip(self.rows, history)):
            for t, card in enumerate(row[:end]):
                if not narrow(allowed, card, self.all_slots ^ 15):
                    return None
                if self.residues:
                    mask = self.add_residue(masks.get(card, 0), t)
                    if not feasible_phases(mask):
                        return None
                    masks[card] = mask
            if end == len(row):
                continue
            if not narrow(allowed, row[end], 1 << (end % 4)):
                return None
            if end + 1 < len(row):
                fronts[panel] = (end + 1, self.steps[end % 2] % self.n)
        return allowed, fronts

    def choices(self, panel, start, shift, allowed, seen):
        row = self.rows[panel]
        slots = [1 << ((shift + j) % self.n) for j in range(4)]
        normal = self.all_slots ^ sum(slots)
        skip = self.fallback[panel][start] if self.residues else len(row)
        ordinary, masks = allowed.copy(), seen.copy()
        for phase, t in enumerate(range(start, len(row))):
            card = row[t]
            if ordinary[card] & slots[phase % 4]:
                candidate = ordinary.copy()
                if narrow(candidate, card, slots[phase % 4]):
                    yield t, candidate, masks.copy()
            if not phase and ordinary[card] & slots[1] and ordinary[row[t-1]] & slots[0]:
                candidate = ordinary.copy()
                if narrow(candidate, row[t-1], slots[0]) and narrow(candidate, card, slots[1]):
                    yield t, candidate, masks.copy()
            if not narrow(ordinary, card, normal):
                return
            if phase >= skip:
                mask = self.add_residue(masks.get(card, 0), phase)
                if not feasible_phases(mask):
                    return
                masks[card] = mask
        yield len(row), ordinary, masks

    def fit(self, history, quartets):
        # All aliases must come from the history's quartet catalogue.
        labels = {label for q in quartets for label in q}
        start = self.first_state(history)
        if start is None:
            return 'NO', None
        domains, fronts = start
        for card in range(self.n):
            if card not in labels and not narrow(domains, card, self.all_slots ^ 15):
                return 'NO', None

        def assign_first_slots(allowed):
            for i, quartet in enumerate(quartets):
                if not i % 128 and not self.within_budget():
                    return 'CAP', None
                if any(not (allowed[c] & 15) for c in quartet):
                    continue
                for ordered in permutations(quartet):
                    if not all(allowed[c] & (1 << p) for p, c in enumerate(ordered)):
                        continue
                    more = allowed.copy()
                    if all(narrow(more, c, 1 << p) for p, c in enumerate(ordered)):
                        deck = place(more)
                        if deck is not None:
                            return 'FIT', deck
            return 'NO', None

        def visit(front, allowed, known, paths):
            if not self.within_budget():
                return 'CAP', None
            self.nodes += 1
            if not front:
                status, deck = assign_first_slots(allowed)
                return status, (deck, paths) if deck is not None else None
            best = None
            for panel, (begin, shift) in front.items():
                options = list(self.choices(panel, begin, shift, allowed, known.get(shift, {})))
                if not options:
                    return 'NO', None
                key = len(options), begin, panel
                if best is None or key < best[0]:
                    best = key, options, shift
            (_, _, panel), options, shift = best
            rest = {p: beginning for p, beginning in front.items() if p != panel}
            for end, next_domains, residues in reversed(options):
                status, answer = visit(rest, next_domains, known | {shift: residues},
                                       paths | {panel: end})
                if status != 'NO':
                    return status, answer
            return 'NO', None

        return visit(fronts, domains, {}, {})
