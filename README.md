# noita-eyes

* `data.json` and `reproduce.py` -> prove that GAK with equality templates becomes UNSAT by horizon 92
* `witness_68.json` and `replay_witness` -> full horizon solution with 68 alphabet size without assuming equality templates

Also:

The UNSAT proof uses the template equality groups only, the 36 separate inequality constraints were not imposed.

It holds for:

- Full messages: UNSAT by H=92.
- Body-only messages: UNSAT by body H=91.
- Initial decks: identity, any one deck order shared by all messages, or a different arbitrary deck for each message.

So merely changing how a common initial deck is sorted cannot fix it. Even allowing each message its own starting order did not fix it.

Open:

* Lowering horizon 92 bound and 68 alphabet size
* Minimal set of have-to-be-broken equality templates
* XGAK SAT? But search space very large