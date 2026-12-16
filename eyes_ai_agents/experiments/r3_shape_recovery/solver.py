"""R3 trigger-run search with constraints shared by template shape."""

from dataclasses import dataclass, field
from time import monotonic


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


@dataclass
class Node:
    cells: tuple
    labels: tuple
    children: list = field(default_factory=list)
    suffix: dict = field(default_factory=dict)


def decode(deck, rows, width, updates):
    tapes = {}
    for name, row in rows.items():
        state = list(deck)
        out = []
        for c in row:
            h = state.index(c)
            if h >= width:
                break
            out.append(h)
            state = [state[i] for i in updates[h == 0]]
        tapes[name] = out
    return tapes


def build(rows, ties):
    """Node lists are indexed at body positions, with raw 1 at body 0."""
    names = list(rows)
    latest = {}
    roots, nodes = [], []
    for at in range(max(map(len,rows.values()))):
        active = [p for p in names if len(rows[p]) > at]
        groups = {p:p for p in active}

        def head(p):
            while p != groups[p]:
                p = groups[p]
            return p

        signatures = {}
        for p in active:
            prefix = tuple(rows[p][:at+1])
            groups[p] = head(signatures.setdefault(prefix,p))
        for a,b,stop in ties:
            if at < stop and a in groups and b in groups:
                groups[head(a)] = head(b)
        clustered = {}
        for p in active:
            clustered.setdefault(head(p),[]).append(p)
        for team in clustered.values():
            prev = {latest.get(p,-1) for p in team}
            assert len(prev) == 1
            index = len(nodes)
            node = Node(tuple((p,at) for p in team),tuple(sorted({rows[p][at] for p in team})))
            nodes.append(node)
            (roots if at == 0 else nodes[prev.pop()].children).append(index)
            latest.update({p:index for p in team})
    return nodes,roots


class Recovery:
    def __init__(self,rows,width,updates,ties):
        self.rows = rows
        self.width = width
        self.updates = updates
        self.size = len(updates[0])
        self.all = (1<<self.size)-1
        self.ordinary = (1<<width)-2
        self.nodes,self.roots = build(rows,ties)
        # Use chunked tables for the two fixed permutations in these DP passes.
        self.table = [
            [[sum(1<<update[8*i+j] for j in range(min(8,self.size-8*i)) if value>>j&1)
              for value in range(256)] for i in range((self.size+7)//8)]
            for update in updates
        ]
        for node in reversed(self.nodes):
            descendant = {}
            for child in node.children:
                for label,mask in self.nodes[child].suffix.items():
                    descendant[label] = descendant.get(label,self.all) & mask
            for c in set(descendant) | set(node.labels):
                mask = descendant.get(c,self.all)
                normal = self.transition(mask,0)
                if c in node.labels:
                    normal &= self.ordinary
                if len(node.labels) == 1:
                    special = self.transition(mask,1) & (1 if c == node.labels[0] else self.all-1)
                    normal |= special
                if normal != self.all:
                    node.suffix[c] = normal
        self.scans = self.failed_hall = self.failed_domains = 0
        self.peak = 0
        self.explored = 0
        self.cutoff = None
        self.stopped = None

    def transition(self, mask, mode):
        if mask in (0,self.all):
            return mask
        answer = 0
        for table in self.table[mode]:
            answer |= table[mask&255]
            mask >>= 8
        return answer

    def matching(self, domains):
        owner = [-1]*self.size
        for c in sorted(range(self.size),key=lambda c:(domains[c].bit_count(),c)):
            visited = 0

            def extend(a):
                nonlocal visited
                for i in bits(domains[a]&~visited):
                    if visited>>i&1:
                        continue
                    visited |= 1<<i
                    if owner[i] == -1 or extend(owner[i]):
                        owner[i] = a
                        return True
                return False

            if not extend(c):
                return None
        return owner

    def restrict(self, domains, children, origins):
        chart = domains.copy()
        for child in children:
            for c, mask in self.nodes[child].suffix.items():
                if not mask:
                    self.failed_domains += 1
                    return None
                # Map the smaller of the possible and impossible subsets.
                if mask.bit_count() > self.size//2:
                    allowed = self.all ^ sum(1<<origins[k] for k in bits(self.all^mask))
                else:
                    allowed = sum(1<<origins[k] for k in bits(mask))
                chart[c] &= allowed
                if not chart[c]:
                    self.failed_domains += 1
                    return None
        return chart

    def options(self, item, domains, hints):
        index,origins = item
        grown = domains.copy()
        options = []
        consumed = 0
        while True:
            node = self.nodes[index]
            mode = hints.get(index)
            consumed += len(node.cells)
            if mode != 0 and len(node.labels) == 1:
                c = node.labels[0]
                slot = 1<<origins[0]
                if grown[c]&slot:
                    trigger = grown.copy()
                    trigger[c] = slot
                    # The chosen trigger owns this slot throughout the deck.
                    trigger = [v&~slot if j != c else slot for j,v in enumerate(trigger)]
                    if all(trigger):
                        positions = tuple(origins[i] for i in self.updates[1])
                        next_domains = self.restrict(trigger,node.children,positions)
                        if next_domains is not None:
                            options.append((consumed,next_domains,[(u,positions) for u in node.children]))
            if mode == 1:
                break
            allowed = sum(1<<origins[j] for j in range(1,self.width))
            for label in node.labels:
                grown[label] &= allowed
            if any(not grown[label] for label in node.labels):
                self.failed_domains += 1
                break
            origins = tuple(origins[i] for i in self.updates[0])
            if len(node.children) != 1:
                next_domains = self.restrict(grown,node.children,origins)
                if next_domains is not None:
                    options.append((consumed,next_domains,[(u,origins) for u in node.children]))
                break
            index = node.children[0]
        return options

    def search(self, total, seconds, hints=None, enumerate_decks=False):
        self.cutoff = total
        until = monotonic()+seconds
        hints = {} if hints is None else hints
        initial = tuple(range(self.size))
        projected = self.restrict([self.all]*self.size,self.roots,initial)
        if projected is None:
            return

        def all_decks(domains):
            if not enumerate_decks:
                q = self.matching(domains)
                if q is not None:
                    yield q
                return
            # Used only for the tiny complete-key calibration.
            from itertools import permutations
            for q in permutations(range(self.size)):
                if all(domains[c]>>i&1 for i,c in enumerate(q)):
                    yield q

        def visit(frontier, domains, covered):
            self.peak = max(self.peak,covered)
            if self.explored >= self.cutoff or monotonic() >= until:
                self.stopped = "node_cap" if self.explored >= self.cutoff else "time_cap"
                return
            self.explored += 1
            if not frontier:
                yield from all_decks(domains)
                return
            at = max(range(len(frontier)),key=lambda i:(len(self.nodes[frontier[i][0]].suffix),
                                                         len(self.nodes[frontier[i][0]].cells),-i))
            options = []
            for added,chart,children in self.options(frontier[at],domains,hints):
                self.scans += 1
                if not self.matching(chart):
                    self.failed_hall += 1
                    continue
                remaining = sum(x.bit_count() for x in chart)
                options.append((remaining,-added,chart,children))
            tail = frontier[:at]+frontier[at+1:]
            for _,neg_added,chart,children in sorted(options,key=lambda x:x[:2]):
                yield from visit(tail+children,chart,covered-neg_added)
                if self.stopped:
                    break

        yield from visit([(r,initial) for r in self.roots],projected,0)

    def diagnostics(self):
        return dict(nodes=len(self.nodes), expanded=self.explored, options=self.scans, peak=self.peak,
                    hall_rejections=self.failed_hall, domain_rejections=self.failed_domains,
                    stop=self.stopped)
