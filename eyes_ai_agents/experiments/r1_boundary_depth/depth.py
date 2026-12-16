"""Extend a reversible boundary trace without fixing unsighted deck positions."""
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'r1_second_rotations'))
from project import Projection, boundary_prefix, narrow, place


def phase_options(residues):
    """A slot can have one phase from either its two- or three-card pool."""
    two, three = residues & 3, residues & 28
    return (two if two.bit_count() == 1 else 0) | (three if three.bit_count() == 1 else 0)


def slot_phase_compatible(domains, phases, n):
    fixed = [(label, domain.bit_length()-1) for label, domain in enumerate(domains)
             if domain.bit_count() == 1]
    allowed = [31] * n
    for shift, masks in phases.items():
        for label, root in fixed:
            if label not in masks:
                continue
            slot = (root - shift) % n
            allowed[slot] &= phase_options(masks[label])
            if not allowed[slot]:
                return False
    return True


class DepthSearch(Projection):
    def __init__(self, rows, steps, limit, n=83, residues=True, seconds=30, nodes=250_000):
        super().__init__(rows, steps, n, residues, seconds, nodes)
        self.limit = limit

    def fit(self, history, quartets):
        state = self.first_state(history)
        if state is None:
            return 'NO', None
        domains, start = state
        labels = {label for quartet in quartets for label in quartet}
        for label in range(self.n):
            if label not in labels and not narrow(domains, label, self.all_slots ^ 15):
                return 'NO', None
        first_masks = {}
        if self.residues:
            for row, end in zip(self.rows, history):
                for t, label in enumerate(row[:end]):
                    first_masks[label] = self.add_residue(first_masks.get(label, 0), t)
        paths = tuple(() if t == len(row) else (t,) for row, t in zip(self.rows, history))
        fronts = {p: (*state, self.limit-1) for p, state in start.items()}

        def finish(allowed, phases):
            for index, quartet in enumerate(quartets):
                if not index % 128 and not self.within_budget():
                    return 'CAP', None
                if any(not allowed[label] & 15 for label in quartet):
                    continue
                for ordered in permutations(quartet):
                    if not all(allowed[label] & (1 << p) for p, label in enumerate(ordered)):
                        continue
                    trial = allowed.copy()
                    if not all(narrow(trial, label, 1 << p) for p, label in enumerate(ordered)):
                        continue
                    if self.residues and not slot_phase_compatible(trial, phases, self.n):
                        continue
                    deck = place(trial)
                    if deck is not None:
                        return 'FIT', deck
            return 'NO', None

        def visit(front, allowed, phases, paths):
            if not self.within_budget():
                return 'CAP', None
            self.nodes += 1
            if self.residues and not slot_phase_compatible(allowed, phases, self.n):
                return 'NO', None
            if not front:
                status, deck = finish(allowed, phases)
                return status, (deck, paths) if deck is not None else None
            best = None
            for panel, (begin, shift, remaining) in front.items():
                choices = list(self.choices(panel, begin, shift, allowed, phases.get(shift, {})))
                if not choices:
                    return 'NO', None
                priority = len(choices), begin, panel
                if best is None or priority < best[0]:
                    best = priority, choices, shift, remaining
            (_, begin, panel), choices, shift, remaining = best
            rest = {p: cursor for p, cursor in front.items() if p != panel}
            length = len(self.rows[panel])
            for end, next_domains, residues in reversed(choices):
                next_paths = paths
                if end < length:
                    next_paths = paths[:panel] + (paths[panel]+(end,),) + paths[panel+1:]
                next_front = rest
                if remaining > 1 and end+1 < length:
                    next_shift = (shift + self.steps[(end-begin) % 2]) % self.n
                    next_front = rest | {panel: (end+1, next_shift, remaining-1)}
                status, answer = visit(next_front, next_domains,
                                       phases | {shift: residues}, next_paths)
                if status != 'NO':
                    return status, answer
            return 'NO', None

        return visit(fronts, domains, {0: first_masks}, paths)
