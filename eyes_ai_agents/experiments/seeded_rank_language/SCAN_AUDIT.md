# Frozen scan-audit sampling before language fits

For each completed macro, validate all saved vector hashes and its first argmax,
and independently score256distinct row indices sampled with Python Random seed
first8bigendian SHA256("N111|scan-audit|mode|case|restart|macro"). Include the
chosen and entering candidate as extra checks. On planted inputs, the true
candidate can be checked AFTERfreeze as a diagnostic, never for key selection.
All retained phase winners get literal-deck decoding and independent scalar LM
scores. This sampling does not independently prove all full-size vector entries
or the accuracy of every conditional-global maximum. Small preflight tables are
checked completely. No fitting constant changes from PROTOCOL.md.
