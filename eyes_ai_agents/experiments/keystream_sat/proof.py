"""Independent DRUP verifier. No SAT solver imports; deletion is safely ignored."""
import time


class ProofError(Exception):
    pass


class RUP:
    def __init__(self, cnf):
        self.rows, self.watches, self.units = [], {}, []
        self.empty = False
        self.values, self.marks, self.stamp = [0], [0], 0
        for row in cnf:
            self.add(row)

    def ensure(self, variable):
        if variable >= len(self.values):
            extra = variable + 1 - len(self.values)
            self.values.extend([0] * extra)
            self.marks.extend([0] * extra)

    def add(self, row):
        row = list(dict.fromkeys(row))
        literals = set(row)
        if any(-x in literals for x in row):
            return
        if not row:
            self.empty = True
            return
        self.ensure(max(map(abs, row)))
        if len(row) == 1:
            self.units.append(row[0])
            return
        index = len(self.rows)
        self.rows.append(row)
        for literal in row[:2]:
            self.watches.setdefault(literal, []).append(index)

    def check(self, row):
        if self.empty:
            return True
        if row:
            self.ensure(max(map(abs, row)))
        self.stamp += 1
        stamp, queue = self.stamp, []

        def value(literal):
            v = abs(literal)
            if self.marks[v] != stamp:
                return 0
            return self.values[v] if literal > 0 else -self.values[v]

        def assign(literal):
            v = abs(literal)
            if self.marks[v] == stamp:
                return value(literal) > 0
            self.marks[v] = stamp
            self.values[v] = 1 if literal > 0 else -1
            queue.append(literal)
            return True

        for literal in [-x for x in row] + self.units:
            if not assign(literal):
                return True
        for literal in queue:
            false = -literal
            watches = self.watches.setdefault(false, [])
            index = 0
            while index < len(watches):
                clause_id = watches[index]
                clause = self.rows[clause_id]
                if clause[0] == false:
                    clause[0], clause[1] = clause[1], clause[0]
                if clause[1] != false:
                    watches[index] = watches[-1]
                    watches.pop()
                    continue
                if value(clause[0]) > 0:
                    index += 1
                    continue
                replacement = next((j for j in range(2, len(clause)) if value(clause[j]) >= 0), None)
                if replacement is not None:
                    clause[1], clause[replacement] = clause[replacement], clause[1]
                    self.watches.setdefault(clause[1], []).append(clause_id)
                    watches[index] = watches[-1]
                    watches.pop()
                else:
                    if not assign(clause[0]):
                        return True
                    index += 1
        return False


def verify(cnf, lines, seconds=300):
    checker, started = RUP(cnf), time.monotonic()
    additions = deletions = 0
    final_empty = False
    for line in lines:
        if time.monotonic() - started > seconds:
            raise ProofError('UNVERIFIED_PROOF_TIMEOUT')
        fields = line.split()
        if not fields:
            continue
        if fields[0] == 'd':
            deletions += 1
            continue
        row = list(map(int, fields))
        if not row or row[-1] != 0 or 0 in row[:-1]:
            raise ProofError('Malformed DRUP clause')
        row.pop()
        if not checker.check(row):
            raise ProofError(f'Non-RUP addition at proof step {additions}')
        checker.add(row)
        additions += 1
        final_empty = not row
    if not final_empty:
        raise ProofError('No checked final empty clause')
    return {'verified': True, 'additions': additions, 'ignored_deletions': deletions}
