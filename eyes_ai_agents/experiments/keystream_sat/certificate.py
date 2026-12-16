"""Bounded, pure-Python DPLL producer of DRUP clauses; verifier is separate."""
import time


class CertificateLimit(Exception):
    pass


def derive(cnf, node_budget=20000, seconds=120):
    started = time.monotonic()
    database = [tuple(row) for row in cnf]
    lines, nodes = [], 0

    def check_time():
        if time.monotonic() - started > seconds:
            raise CertificateLimit('certificate wall limit')

    def propagate(assumptions):
        values = {}
        for literal in assumptions:
            variable, value = abs(literal), literal > 0
            if variable in values and values[variable] != value:
                return values, True
            values[variable] = value
        changed = True
        while changed:
            changed = False
            for index, clause in enumerate(database):
                if index % 1024 == 0:
                    check_time()
                unknown = []
                for literal in clause:
                    variable = abs(literal)
                    if variable not in values:
                        unknown.append(literal)
                    elif values[variable] == (literal > 0):
                        break
                else:
                    if not unknown:
                        return values, True
                    if len(unknown) == 1:
                        literal = unknown[0]
                        values[abs(literal)] = literal > 0
                        changed = True
        return values, False

    def learn(assumptions):
        row = tuple(-x for x in assumptions)
        database.append(row)
        lines.append(' '.join(map(str, row)) + (' 0' if row else '0'))

    def search(assumptions):
        nonlocal nodes
        nodes += 1
        check_time()
        if nodes > node_budget:
            raise CertificateLimit('certificate node limit')
        values, conflict = propagate(assumptions)
        if conflict:
            learn(assumptions)
            return False
        best = None
        for index, clause in enumerate(database):
            if index % 1024 == 0:
                check_time()
            if any(abs(x) in values and values[abs(x)] == (x > 0) for x in clause):
                continue
            unknown = [x for x in clause if abs(x) not in values]
            if unknown and (best is None or len(unknown) < len(best)):
                best = unknown
        if best is None:
            return True
        literal = best[0]
        if search(assumptions + [literal]) or search(assumptions + [-literal]):
            return True
        learn(assumptions)
        return False

    try:
        sat = search([])
        status = 'SAT_FOUND_CONTRADICTS_NATIVE_UNSAT' if sat else 'DRUP_CANDIDATE'
    except (CertificateLimit, RecursionError) as error:
        status = 'UNVERIFIED_CERTIFICATE_LIMIT'
        reason = str(error)
    result = {'status': status, 'proof_lines': lines, 'nodes': nodes,
              'node_budget': node_budget, 'wall_limit_seconds': seconds,
              'wall_seconds': time.monotonic() - started,
              'producer': 'pure_python_DPLL_naive_UP;separate_watched_literal_verifier'}
    if status == 'UNVERIFIED_CERTIFICATE_LIMIT':
        result['reason'] = reason
    return result
