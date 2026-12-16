# Completing the already selected descriptor schemas

Initial pass retained in result_initial_schema.json/run_before_schema_fix.py.
It handled FontData/QuadChar, reported terminal_font.xml as zeroentries because
its elements are Char, and marked Ubuntu roots Font unrecognized. A zero from
that incomplete parser is not a zero-character alphabet observation.

Direct source inspection shows native terminalChar has the same ID/rectangle
attributes, and UbuntuFont contains the sameQuadChar structure. Support both
Font/FontData roots and bothChar/QuadChar children in original file order;
zero recognized entries must becomeUNRECOGNIZED_CHARACTER_SCHEMA, notPARSED0.
This finishes the originally selected11files; no new files, metrics, lookup
selection, alpha/blank policy, glyph transform or target decoder was added.
All sources/outcomes already exposed, no blind discovery claim. No actual
83-key or ciphertext fit was made from the initial incomplete inventory.
