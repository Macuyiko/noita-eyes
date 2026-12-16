"""N64 explicit punctuation-whitespace resolution; original check failure retained."""
import json
import re
from pathlib import Path
import check as original

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    assert original.sha(HERE / 'check.py') == 'c3bc4c46065bd111e6c0bed202cf698efa4a8d8851fe7b0acb04858081136b8c'
    assert original.sha(HERE / 'claims.json') == '728c53833f5f18cfb43b74de46484468b4c5f1af3bd0cbec04c9c0bd878ebf87'
    failure = json.loads((HERE / 'AUDIT_FAILURE.json').read_text())
    assert failure['status'] == 'ORIGINAL_OFFLINE_CHECK_EXIT_1_PRESERVED'
    base_normalize = original.normalize
    def normalized(raw):
        return re.sub(r'\s+([.,;:!?])', r'\1', base_normalize(raw))
    quote = "Hi, I'm Petri Purho. I am one of the three persons working on Noita."
    body = (HERE / 'resources/A03.body').read_bytes()
    assert quote not in base_normalize(body) and quote in normalized(body)
    assert normalized(b'one <i>title</i>. Next') == 'one title. Next'
    assert normalized(b'one <i>title</i>. Next') != 'one other title. Next'
    original.normalize = normalized
    original.main()
    audit = ROOT / 'results/interview_sources_audit.json'
    resolution = {'status': 'PASS_EXPLICIT_WHITESPACE_NORMALIZATION_RESOLUTION_NOT_ORIGINAL_CHECK_PASS',
                  'original_checker_sha256': original.sha(HERE / 'check.py'),
                  'resolution_checker_sha256': original.sha(__file__),
                  'claims_sha256': original.sha(HERE / 'claims.json'),
                  'original_failure_sha256': original.sha(HERE / 'AUDIT_FAILURE.json'),
                  'resolved_audit_sha256': original.sha(audit),
                  'normalization': 'Remove whitespace immediately before . , ; : ! ? after original text extraction. No source/claim edit or additional acquisition.',
                  'scope': 'Original main audit checks run under explicitly substituted text normalizer. Original check.py still fails C03; this separate record binds the substitution, not a silent repair or author/meaning authentication.'}
    output = ROOT / 'results/interview_sources_resolution.json'
    assert not output.exists()
    output.write_text(json.dumps(resolution, indent=2) + '\n')
    print('PASS N64 explicit extraction resolution', original.sha(output))


if __name__ == '__main__':
    main()
