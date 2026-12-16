"""Recover an arbitrary R3 deck by jointly parsing words on all panels."""

from dataclasses import dataclass, field
from itertools import permutations
from time import monotonic


@dataclass
class Word:
    children: dict = field(default_factory=dict)
    end: bool = False


class Recovery:
    def __init__(self, rows, stride, trigger, words):
        self.rows = rows
        self.s = stride
        self.g = tuple(trigger)
        self.n = len(trigger)
        self.root = Word()
        for word in words:
            node = self.root
            assert word and not any(h == 0 for h in word)
            for h in word:
                node = node.children.setdefault(h,Word())
            node.end = True
        self.expanded = self.tests = self.generated = self.peak = 0
        self.stop = None

    def words(self, frontier, chart, slots, limit=None):
        p,pos,origins = frontier
        raw = self.rows[p]
        labels = chart.copy()
        taken = slots.copy()
        changes = []
        output = []
        self.tests += 1

        def bind(label, place):
            if labels[label] >= 0:
                return labels[label] == place
            if taken[place] >= 0:
                return False
            labels[label] = place
            taken[place] = label
            changes.append((label,place))
            return True

        def undo(size):
            while len(changes) > size:
                label,slot = changes.pop()
                labels[label] = taken[slot] = -1

        def visit(index, offset, node):
            if limit is not None and len(output) >= limit:
                return
            if index == len(raw):
                output.append((None,tuple(changes),index-pos))
                return
            label = raw[index]
            slot = labels[label]
            if node.end:
                size = len(changes)
                if bind(label,origins[offset]):
                    next_origin = tuple(origins[(v+offset)%self.n] for v in self.g)
                    nxt = (p,index+1,next_origin) if index+1 < len(raw) else None
                    output.append((nxt,tuple(changes),index-pos+1))
                undo(size)
            advance = (offset+self.s)%self.n
            if slot != -1:
                head = (origins.index(slot)-offset)%self.n
                nxt = node.children.get(head)
                if nxt is not None:
                    visit(index+1,advance,nxt)
            else:
                size = len(changes)
                for head,nxt in node.children.items():
                    if limit is not None and len(output) >= limit:
                        break
                    if bind(label,origins[(head+offset)%self.n]):
                        visit(index+1,advance,nxt)
                    undo(size)

        visit(pos,0,self.root)
        self.generated += len(output)
        return output

    def search(self, nodes, seconds, all_decks=False):
        root = tuple(range(self.n))
        until = monotonic()+seconds
        size = sum(map(len,self.rows.values()))
        begin = [(p,0,root) for p in self.rows]

        def recurse(frontier,chart,slots,matched):
            self.peak = max(matched,self.peak)
            if self.expanded >= nodes or monotonic() >= until:
                self.stop = "node_cap" if self.expanded >= nodes else "time_cap"
                return
            self.expanded += 1
            if not frontier:
                assert matched == size
                open_places = [i for i,r in enumerate(slots) if r == -1]
                free_labels = [r for r,i in enumerate(chart) if i == -1]
                completions = permutations(free_labels) if all_decks else [free_labels]
                for ordering in completions:
                    q = slots.copy()
                    for i,label in zip(open_places,ordering,strict=True):
                        q[i] = label
                    yield q
                return
            limit = 32
            selected = None
            smallest = limit+1
            for i,x in enumerate(frontier):
                probe = self.words(x,chart,slots,limit)
                if not probe:
                    return
                if len(probe) < smallest:
                    selected = i,probe
                    smallest = len(probe)
                    limit = smallest
                    if limit == 1:
                        break
            at,actions = selected
            if smallest == 32:
                actions = self.words(frontier[at],chart,slots)
            remaining = frontier[:at]+frontier[at+1:]
            for following,changes,extra in actions:
                for label,place in changes:
                    assert chart[label] == slots[place] == -1
                    chart[label],slots[place] = place,label
                next_items = remaining if following is None else remaining+[following]
                yield from recurse(next_items,chart,slots,matched+extra)
                for label,place in changes:
                    chart[label] = slots[place] = -1
                if self.stop:
                    return

        yield from recurse(begin,[-1]*self.n,[-1]*self.n,0)

    def diagnostics(self):
        return dict(expanded=self.expanded,frontier_probes=self.tests,word_options=self.generated,
                    peak=self.peak,stop=self.stop)
