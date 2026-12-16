# Checker-only panel-order correction

The first independent checker exited1 at the fixture component-to-known-code
assertion. It decoded every supplied physical transition correctly first, then
flattened fixture raw dictionaries in JSON alphabetical key order while comparing
with input_codes in explicit corpus order. check_initial.py preserves that
checker. The corrected checker reorders fixture raw panels using corpus['names']
before graph construction. Producer, frozen model, seeds, budget, result and
target outcomes are unchanged; no fit or producer rerun. This is the same
coordinate-order hazard previously documented in N355, not a scientific result.
