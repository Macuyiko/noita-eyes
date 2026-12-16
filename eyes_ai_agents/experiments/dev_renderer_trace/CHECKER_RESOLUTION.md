# Preserved audit-fixture failure

Original check.py exited1with StopIteration while selecting a relative-branch
operand in the actual fingerprint for a deliberately corrupted-target fixture.
The99byte fingerprint contains only absolute-image address fields; the earlier
synthetic preflight did contain relative branches. No PASS audit was emitted.

Original failed check.py is preserved unchanged. resolve_check.py makes exactly
three textual replacements into check_resolved.py: rename that negative case,
select an existing masked address field rather than a nonexistent relative one,
and bind the resolved checker's own hash. checker_resolution.json records exact
old/new strings and both code hashes. Inputs, protocol, source fingerprint, scans
and report.json were not changed. The known N115relative call remains separately
checked, and synthetic relative-destination checks remain in preflight.json.
