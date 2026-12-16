# Execution state

Producer completed exit0. Inspection found the reused listing helper tests
mnemonic.startswith('ret'), missing Capstone's 'repz ret'. Its original report
and listing are preserved: helper0xdfccca contains24decoded bytes after first
return, within the unchanged4096byte cache. Root and shared-target selection
remain unchanged. correct_record.py clips this listing, recalculates coverage
and creates report_corrected.json, without rewriting producer artifacts.

The first corrector execution exited1 on its assertion of11original instruction
records; the actual preserved listing has10. No corrected report was emitted.
That corrector SHA256 was
90e62ac13566f1e230b1add72e40e1da54cca81d45686d9f34e34125fb6d7d87.
Only expected original count11->10 was corrected. No byte, target or scope changed.
