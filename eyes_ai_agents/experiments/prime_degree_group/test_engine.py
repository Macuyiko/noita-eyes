"""Frozen algebra/source preflight only; does not load/evaluate target data."""
from run import source_audit, window_cases, group_cases, negative_cases, symmetric_generation
import check
import json


def artifact(value):
    # The independent checker intentionally consumes JSON list records.
    return json.loads(json.dumps(value))


if __name__ == '__main__':
    print(check.source_check(artifact(source_audit())))
    print(check.window_check(artifact(window_cases())))
    print(check.group_check(artifact(group_cases())))
    print(check.negative_check(artifact(negative_cases())))
    print(check.symmetric_check(artifact(symmetric_generation())))
    print('PASS: all N35 algebra/source preflight checks; no target fits')
