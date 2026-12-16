"""Constructive read/unread-invariant trajectory router.

Core invariant:
  Every operation ``p`` satisfies ``ops[p][0] == p`` (immediately plaintext-
  reversible).  Messages are decoded chronologically.  When a card emitted at
  step ``t0`` is emitted again at step ``t``, every intermediate landing
  ``(symbols[s], landing)`` for ``t0 < s < t`` becomes *read* (protected).
  Swapping any two *unread* entries inside an operation never changes any
  already-decoded symbol, so previously satisfied equalities stay invariant.
"""

from __future__ import annotations

import hashlib
import json
import random

from policy import NAMES, SIZE


class TrajectoryRouter:
    """Incremental single-card trajectory router with read/unread protection."""

    def __init__(
        self,
        corpus: dict[str, list[int]],
        classes: list[list[tuple[str, int]]],
        seed: int = 1,
        alphabet: int = 82,
        reserve: int = 0,
        references: dict[int, tuple[str, int]] | None = None,
        mode: str = "cool",
        cool_bucket: int = 6,
        exclusive_markers: bool = False,
        max_run: int | None = None,
        inequalities: list[tuple[tuple[str, int], tuple[str, int]]] = (),
        new_read_cost: int = 3,
        lookahead_start: int = 850,
        lookahead_events: int = 0,
        lookahead_candidates: int = 6,
        lookahead_rollouts: int = 1,
    ):
        self.corpus = corpus
        self.rng = random.Random(seed)
        self.alphabet = alphabet
        self.reserve_size = reserve
        self.references = references or {}
        self.mode = mode
        self.cool_bucket = cool_bucket
        self.exclusive_markers = exclusive_markers
        self.marker_cards = {row[0] for row in corpus.values() if row}
        self.max_run = max_run
        self.new_read_cost = new_read_cost
        self.lookahead_start = lookahead_start
        self.lookahead_events = lookahead_events
        self.lookahead_candidates = lookahead_candidates
        self.lookahead_rollouts = lookahead_rollouts

        # Initialize all 82 operations as random permutations with op[0] == p.
        self.ops: list[list[int] | None] = [None] * SIZE
        self.inv: list[list[int] | None] = [None] * SIZE
        for p in range(1, SIZE):
            rest = [i for i in range(SIZE) if i != p]
            self.rng.shuffle(rest)
            self.set_operation(p, [p] + rest)

        # Precompute previous occurrence t0 of each card for O(gap) trajectory tracing.
        self.previous: dict[tuple[str, int, int], int] = {}
        for name, row in corpus.items():
            seen: dict[int, int] = {}
            for t, card in enumerate(row):
                self.previous[name, t, card] = seen.get(card, -1)
                seen[card] = t

        # State tracked across checkpoints.
        self.read: list[set[int]] = [{0} if p else set() for p in range(SIZE)]
        self.read_event: dict[tuple[int, int], int] = {}
        self.decoded: dict[str, list[int]] = {name: [] for name in corpus}
        self.cell_class = {cell: k for k, group in enumerate(classes) for cell in group}
        self.class_cells: dict[int, list[tuple[str, int]]] = {}
        for cell, k in self.cell_class.items():
            self.class_cells.setdefault(k, []).append(cell)
        self.class_symbol: dict[int, int] = {}
        self.used: set[int] = set()
        self.uses: dict[int, int] = {}
        self.gadgets: set[int] = set()
        self.release_at: dict[tuple[str, int], list[int]] = {}
        self.alignments_done = 0
        self.opened: list[int] = []

        # Inequality neighbors (e.g. injective word-letter disequalities).
        self.inequality_neighbors: dict[tuple[str, int], set[tuple[str, int]]] = {}
        self.inequality_neighbor_classes: dict[tuple[str, int], set[int]] = {}
        for a, b in inequalities:
            a, b = tuple(a), tuple(b)
            for cell, other in ((a, b), (b, a)):
                cls = self.cell_class.get(cell)
                targets = classes[cls] if cls is not None else [cell]
                for target in targets:
                    target = tuple(target)
                    self.inequality_neighbors.setdefault(target, set()).add(other)
                    nbr_cls = self.cell_class.get(other)
                    if nbr_cls is not None:
                        self.inequality_neighbor_classes.setdefault(target, set()).add(nbr_cls)

        # Schedule & taboo metadata (set by the search driver).
        self.events: list[tuple[str, int]] = []
        self.event_index: dict[tuple[str, int], int] = {}
        self.alignment_events: list[int] = []
        self.taboo: dict[int, set[tuple[int, int]]] = {}
        self.k = 0
        self.deadline = float("inf")

    # -- operation & trajectory helpers ------------------------------------

    def set_operation(self, p: int, op: list[int]) -> None:
        self.ops[p] = list(op)
        inv = [0] * SIZE
        for idx, value in enumerate(op):
            inv[value] = idx
        self.inv[p] = inv

    def card_path(self, name: str, t: int, card: int) -> tuple[int, list[int]]:
        """Return (previous_t0, landings_for_t0<s<t) by inverse-tracing a single card."""
        t0 = self.previous.get((name, t, card))
        if t0 is None:
            t0 = max((s for s in range(t) if self.corpus[name][s] == card), default=-1)
        pos = 0 if t0 >= 0 else card
        landings: list[int] = []
        for sym in self.decoded[name][t0 + 1:t]:
            pos = self.inv[sym][pos]
            landings.append(pos)
        return t0, landings

    def natural_symbol(self, name: str, t: int) -> int:
        t0, landings = self.card_path(name, t, self.corpus[name][t])
        return landings[-1] if landings else (0 if t0 >= 0 else self.corpus[name][t])

    def path_hits(self, name: str, t: int, card: int, forbidden: set[tuple[int, int]] | None) -> bool:
        if not forbidden:
            return False
        t0, landings = self.card_path(name, t, card)
        symbols = self.decoded[name]
        return any((symbols[s], landing) in forbidden for s, landing in zip(range(t0 + 1, t), landings))

    def blockers(self, name: str, t: int) -> list[tuple[int, tuple[int, int]]]:
        """Protected (event, (p, landing)) entries forcing this card's trajectory, latest first."""
        t0, landings = self.card_path(name, t, self.corpus[name][t])
        symbols = self.decoded[name]
        found: list[tuple[int, tuple[int, int]]] = []
        for s, landing in zip(range(t0 + 1, t), landings):
            p = symbols[s]
            if landing in self.read[p]:
                ev = self.read_event.get((p, landing))
                if ev is not None and ev < self.k:
                    found.append((ev, (p, landing)))
        return sorted(set(found), reverse=True)

    def swap(self, p: int, i: int, j: int) -> None:
        if i in self.read[p] or j in self.read[p]:
            raise AssertionError(f"read/unread invariant violated on op {p}: ({i}, {j})")
        op, inv = self.ops[p], self.inv[p]
        op[i], op[j] = op[j], op[i]
        inv[op[i]], inv[op[j]] = i, j

    def decode_all(self, lengths: dict[str, int]) -> dict[str, list[int]]:
        """Full forward-deck check over prefixes of the given lengths."""
        out: dict[str, list[int]] = {}
        for name, length in lengths.items():
            deck = list(range(SIZE))
            syms: list[int] = []
            for card in self.corpus[name][:length]:
                p = deck.index(card)
                syms.append(p)
                deck = [deck[i] for i in self.ops[p]]
                assert deck[0] == card
            out[name] = syms
        return out

    # -- read-aware shortest-path routing ----------------------------------

    def plan(self, name: str, t: int, card: int, targets: set[int],
             preference, forbidden: set[tuple[int, int]] | None = None):
        """Find minimum-cost path over unread swaps to land ``card`` in ``targets``."""
        forbidden = forbidden or set()
        t0 = self.previous.get((name, t, card))
        if t0 is None:
            t0 = max((s for s in range(t) if self.corpus[name][s] == card), default=-1)
        symbols = self.decoded[name]
        cost: dict[int, int] = {0 if t0 >= 0 else card: 0}
        parents: list[tuple[int, dict[int, tuple[int, bool]]]] = []

        for s in range(t0 + 1, t):
            p = symbols[s]
            inv, read = self.inv[p], self.read[p]
            layer: dict[int, int] = {}
            parent: dict[int, tuple[int, bool]] = {}
            best_unread: tuple[int, int] | None = None

            for a, c in cost.items():
                if a == p:
                    continue
                i = inv[a]
                if i == 0:
                    continue
                direct = c + (0 if i in read else self.new_read_cost)
                if (p, i) not in forbidden and (i not in layer or direct < layer[i]):
                    layer[i], parent[i] = direct, (a, False)
                if i not in read and (best_unread is None or c < best_unread[0]):
                    best_unread = (c, a)

            if best_unread is not None:
                redirect_cost = best_unread[0] + self.new_read_cost + 1
                for j in range(1, SIZE):
                    if j not in read and (p, j) not in forbidden:
                        if j not in layer or redirect_cost < layer[j]:
                            layer[j], parent[j] = redirect_cost, (best_unread[1], True)

            parents.append((s, parent))
            cost = layer

        options = [(c, preference(q), q) for q, c in cost.items() if q in targets]
        if not options:
            return None
        options.sort()
        goal = options[0][2]

        moves: list[tuple[int, int, int]] = []
        pos = goal
        for s, parent in reversed(parents):
            prev, redirect = parent[pos]
            if redirect:
                moves.append((s, prev, pos))
            pos = prev
        moves.reverse()
        return goal, moves

    def route(self, name: str, t: int, targets: set[int], preference,
              attempts: int = 12, forbidden: set[tuple[int, int]] | None = None) -> bool:
        targets = {p for p in targets if not self.symbol_blocked(name, p)}
        if not targets:
            return False
        card = self.corpus[name][t]
        for _ in range(attempts):
            if self.natural_symbol(name, t) in targets and not self.path_hits(name, t, card, forbidden):
                return True
            planned = self.plan(name, t, card, targets, preference, forbidden)
            if planned is None:
                return False
            _, moves = planned
            for s, _, dest in moves:
                _, landings = self.card_path(name, s + 1, card)
                actual = landings[-1] if landings else None
                if actual is None or actual == dest:
                    continue
                p = self.decoded[name][s]
                if actual in self.read[p] or dest in self.read[p]:
                    break
                self.swap(p, actual, dest)
        return self.natural_symbol(name, t) in targets and not self.path_hits(name, t, card, forbidden)

    # -- policy, budget, and alignment constraints -------------------------

    def symbol_blocked(self, name: str, symbol: int) -> bool:
        prior = self.decoded[name]
        if self.exclusive_markers and prior and symbol in self.marker_cards:
            return True
        cell = (name, len(prior))
        for cls in self.inequality_neighbor_classes.get(cell, ()):
            if self.class_symbol.get(cls) == symbol:
                return True
        for other, t in self.inequality_neighbors.get(cell, ()):
            if t < len(self.decoded[other]) and self.decoded[other][t] == symbol:
                return True
        if self.max_run is not None and len(prior) >= self.max_run:
            if all(p == symbol for p in prior[-self.max_run:]):
                return True
        return False

    def pending_reserve(self) -> int:
        remaining = sum(1 for k in self.alignment_events if k >= self.k)
        return max(0, min(self.reserve_size - self.alignments_done, remaining))

    def base_budget(self) -> int:
        return self.alphabet - len(self.gadgets) - self.pending_reserve()

    def base_used(self) -> set[int]:
        return self.used - self.gadgets

    def preference(self):
        rng, uses = self.rng, self.uses
        if self.mode == "hot":
            return lambda q: (-uses.get(q, 0) // 8, rng.random())
        if self.mode == "cool":
            bucket = self.cool_bucket
            return lambda q: (len(self.read[q]) // bucket, rng.random())
        return lambda q: rng.random()

    def is_alignment(self, name: str, t: int) -> bool:
        nxt = self.cell_class.get((name, t + 1))
        if nxt is None or self.references.get(nxt) == (name, t + 1):
            return False
        cls = self.cell_class.get((name, t))
        if cls is None:
            return True
        if self.references.get(cls) != (name, t):
            return False
        return self.references[cls][0] != self.references[nxt][0]

    # -- decoding step + optional bounded rollout lookahead ----------------

    def commit_step(self, name: str, t: int) -> bool:
        card = self.corpus[name][t]
        cls = self.cell_class.get((name, t))
        forbidden = self.taboo.get(self.k)
        kind = "free"

        if cls is not None and cls in self.class_symbol:
            kind = "class"
            if not self.route(name, t, {self.class_symbol[cls]}, lambda q: 0, forbidden=forbidden):
                return False
        elif self.is_alignment(name, t):
            fresh = set(range(1, SIZE)) - self.used
            if len(self.gadgets) < self.reserve_size and fresh:
                if self.route(name, t, fresh, lambda q: self.rng.random(), forbidden=forbidden):
                    kind = "alignment"

        if kind == "free":
            base = self.base_used()
            natural = self.natural_symbol(name, t)
            hits = self.path_hits(name, t, card, forbidden)
            if natural not in base or hits or self.symbol_blocked(name, natural):
                routed = bool(base) and self.route(name, t, base, self.preference(), forbidden=forbidden)
                if not routed and len(self.base_used()) < self.base_budget():
                    if (hits or self.symbol_blocked(name, natural)) and not self.route(
                        name, t, set(range(1, SIZE)), lambda q: 0, forbidden=forbidden
                    ):
                        return False
                elif not routed:
                    if not self.route(name, t, self.used, lambda q: 0, forbidden=forbidden):
                        return False

        if self.path_hits(name, t, card, forbidden):
            return False
        p = self.natural_symbol(name, t)
        if self.symbol_blocked(name, p):
            return False
        if kind == "class" and p != self.class_symbol[cls]:
            return False

        t0, landings = self.card_path(name, t, card)
        symbols = self.decoded[name]
        for s, landing in zip(range(t0 + 1, t), landings):
            self.read[symbols[s]].add(landing)
            self.read_event.setdefault((symbols[s], landing), self.k)
        symbols.append(p)
        if p not in self.used:
            self.opened.append(self.k)
        if kind == "alignment":
            self.alignments_done += 1
            if p not in self.used:
                self.gadgets.add(p)
                end = t
                while (name, end + 1) in self.cell_class:
                    end += 1
                self.release_at.setdefault((name, end), []).append(p)
        for g in self.release_at.pop((name, t), []):
            self.gadgets.discard(g)
        self.used.add(p)
        self.uses[p] = self.uses.get(p, 0) + 1
        if cls is not None and cls not in self.class_symbol:
            self.class_symbol[cls] = p
        return len(self.used) <= self.alphabet

    def step(self, name: str, t: int) -> bool:
        """Decode (name, t), using bounded schedule lookahead when enabled and late enough."""
        decoded_count = sum(map(len, self.decoded.values()))
        if (
            self.lookahead_events <= 0
            or not self.used
            or t == 0
            or decoded_count < self.lookahead_start
        ):
            return self.commit_step(name, t)

        root = self.snapshot()
        natural = self.natural_symbol(name, t)
        others = list(self.used - {natural})
        self.rng.shuffle(others)
        choices = ([natural] if natural in self.used else []) + others[:self.lookahead_candidates]
        cls = self.cell_class.get((name, t))
        if cls is not None and cls in self.class_symbol:
            choices = [self.class_symbol[cls]]
        elif len(self.base_used()) < self.base_budget():
            fresh = sorted(set(range(1, SIZE)) - self.used)
            self.rng.shuffle(fresh)
            choices += fresh[:self.lookahead_candidates]

        choices = [sym for sym in choices for _ in range(self.lookahead_rollouts)]
        futures: list[tuple[str, int]] = []
        positions = {n: len(row) for n, row in self.decoded.items()}
        for other, idx in self.events[self.k + 1:]:
            if len(futures) >= self.lookahead_events:
                break
            if idx == positions[other]:
                futures.append((other, idx))
                positions[other] += 1

        before_reads = sum(map(len, self.read))
        best_score = None
        best_state = None
        for sym in choices:
            if len(self.events) and self.k < len(self.events):
                from time import monotonic
                if monotonic() >= self.deadline:
                    self.restore(root)
                    return False
            self.restore(root)
            if not self.route(name, t, {sym}, lambda q: 0, forbidden=self.taboo.get(self.k)):
                continue
            if cls is not None and cls not in self.class_symbol:
                self.class_symbol[cls] = sym
            if not self.commit_step(name, t):
                continue
            first = self.snapshot()
            reached = 0
            for f_name, f_t in futures:
                self.k = self.event_index[f_name, f_t]
                if not self.commit_step(f_name, f_t):
                    break
                reached += 1
            score = (reached, -(sum(map(len, self.read)) - before_reads),
                     -sum(map(len, first[2])), self.rng.random())
            if best_score is None or score > best_score:
                # Retain unread table edits discovered during lookahead, not future symbols.
                updated = list(first)
                updated[0] = [list(op) if op is not None else None for op in self.ops]
                updated[1] = [list(inv) if inv is not None else None for inv in self.inv]
                best_score = score
                best_state = tuple(updated)

        if best_state is None:
            self.restore(root)
            return self.commit_step(name, t)
        self.restore(best_state)
        return True

    # -- snapshots & exports -----------------------------------------------

    def snapshot(self):
        return (
            [list(op) if op is not None else None for op in self.ops],
            [list(inv) if inv is not None else None for inv in self.inv],
            [set(r) for r in self.read],
            {n: list(s) for n, s in self.decoded.items()},
            dict(self.class_symbol),
            set(self.used),
            dict(self.uses),
            set(self.gadgets),
            list(self.opened),
            self.alignments_done,
            {key: list(val) for key, val in self.release_at.items()},
            dict(self.read_event),
            self.k,
        )

    def restore(self, state) -> None:
        # Deep-copy every mutable container so later branches never corrupt checkpoints.
        (ops, inv, read, decoded, class_symbol, used, uses,
         gadgets, opened, alignments_done, release_at, read_event, k) = state
        self.ops = [list(op) if op is not None else None for op in ops]
        self.inv = [list(row) if row is not None else None for row in inv]
        self.read = [set(entries) for entries in read]
        self.decoded = {n: list(syms) for n, syms in decoded.items()}
        self.class_symbol = dict(class_symbol)
        self.used = set(used)
        self.uses = dict(uses)
        self.gadgets = set(gadgets)
        self.opened = list(opened)
        self.alignments_done = alignments_done
        self.release_at = {key: list(val) for key, val in release_at.items()}
        self.read_event = dict(read_event)
        self.k = k

    def export_frontier(self) -> dict:
        used = sorted(self.used)
        dense = {p: i for i, p in enumerate(used)}
        return {
            "cipher": "ordinary GAK; permute deck, then emit top card",
            "deck_size": SIZE,
            "alphabet_size": len(used),
            "initial_deck": list(range(SIZE)),
            "operations": [list(self.ops[p]) for p in used],
            "plaintexts": {n: [dense[p] for p in row] for n, row in self.decoded.items()},
            "full_data": False,
        }

    def export_witness(self, classes: list[list[tuple[str, int]]], report: list[dict]) -> dict:
        full = self.decode_all({n: len(row) for n, row in self.corpus.items()})
        used = sorted({p for row in full.values() for p in row})
        dense = {p: i for i, p in enumerate(used)}
        operations = [list(self.ops[p]) for p in used]
        plaintexts = {n: [dense[p] for p in row] for n, row in full.items()}
        satisfied = sum(1 for g in classes if len({plaintexts[n][t] for n, t in g}) == 1)
        doc = {
            "cipher": "ordinary GAK; permute deck, then output top card",
            "deck_size": SIZE,
            "alphabet_size": len(operations),
            "initial_deck": list(range(SIZE)),
            "operations": operations,
            "plaintexts": plaintexts,
            "ciphertexts": {n: list(row) for n, row in self.corpus.items()},
            "template_equalities_enforced": bool(classes),
            "plaintext_reversible": True,
            "policy_patterns": report,
            "policy_groups": len(classes),
            "policy_groups_satisfied": satisfied,
        }
        doc["sha256"] = hashlib.sha256(
            json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("ascii")
        ).hexdigest()
        return doc
