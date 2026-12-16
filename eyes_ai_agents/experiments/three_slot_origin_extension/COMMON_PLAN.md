# Keep the common opening and free the later branch words

Retain the N1202 physical split model, including the full-body domains and
cut pair tables. Fix only the common operation prefix, either 24 or 12
operations from each dataset's original frozen 48-cell witness. The three
branch words are entirely free. With the same opening length on both
datasets, test depth 52 for 40 seconds per run with 16 workers. Only run
the target if the control passes. If either 52-cell run is unresolved or
negative, move to the other opening length. If both pass, try depth 56
with the same opening length and a 55-second cap for each dataset. Use
the returned 52-cell fit as a hint. End after that 56-cell stage.

The existing N1202 model and its physical checks apply. Confirm that
every returned deck emits its frozen prefix and re-encode all claimed
cells independently. An infeasible result pertains only to the pinned
operation prefix and to necessary full-body constraints in the model.
All target data is exposed. No H1 equalities.
