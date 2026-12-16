Checker-only corrections; producer inputs/code/results unchanged:

1. Initial witness check compared pair-key dictionaries whose insertion orders
   could reverse a pair name. Corrected to compare explicit unordered panel
   pairs' LCPvalues. Preserved check.failed_pair_order.py.
2. csv.DictReader collapsed two blank header names and lost the record-key
   column. Assigned a unique name to the first column before DictReader;
   exact source fields/normalizers are unchanged. Preserved
   check.failed_blank_header.py.
3. The independent Hall checker linearly rescanned all4000source positions
   for each of millions of subtree calls. This audit attempt was interrupted
   at confirmed task PID36552, then its session observed terminal exit1/reaped.
   It had no PASSreceipt. This was a diagnosed algorithmic inefficiency, not
   an observation timeout or a cipher-fitting restart. Original checker retained
   as check.slow_prefix_scan.py. Replaced that exact startswith filter by a
   memoized character-by-character prefix filter. The Hall matching, source
   universe, model, budgets, inputs and outcomes are unchanged; full tiny
   oracles and all actual decisions are rerun by the corrected checker.

Final check.json determines the audit outcome; this note alone asserts no PASS.
