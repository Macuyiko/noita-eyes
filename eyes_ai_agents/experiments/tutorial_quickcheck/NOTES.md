# Small tutorial-control check

Current installed game assets show the same lower carving under a keyboard
F prompt and a controller-stick prompt. The comparison image is a nearest-pixel
enlargement of native artwork, not a reconstructed screenshot or cipher fit.
The lower44x21 PNG region is byte-identical between variants; changes within
the inspected detail are confined to the upper control-symbol region.

`mountain_hall.lua` selects hall_background.png versus
hall_background_gamepad_updated.png using GameGetIsGamepadConnected(). Its
spawn_f selects controls_f.xml versus controls_stickpress.xml the same way.
The F emitter references a fixed controls_f.png. Therefore rebinding the kick
key is not guaranteed to update this static label; keyboard/controller artwork
is the available direct comparison. No game/settings changes were made.

This weakens taking the nearby carving as an established fixed F crib. It does
not identify those marks' meaning, establish that they are decorative, test
Rubedo/000 termination, or exclude a contextual/intentional puzzle clue.

This was an ad hoc bounded asset inspection in response to the user's low-weight
hint, not a substantial cryptanalytic search: no key fitting, controls/statistical
claims or source-language assumptions. The clear WAK index is parsed with bounds
checks; only named tutorial/control assets and literal direct text references
are copied. The bundle is the current installed42MB data.wak, not authenticated
historical creator source. Its hash and selected bytes are in assets.json.

No ciphertext changed; data/corpus.json remains the sole analysis corpus.
The original Discord image URL was inaccessible; the supplied screenshot itself
was not verified. Comparison instead uses the installed paired backgrounds.
No broad archive unpack or foreign executable was run. The Rubedo idea remains
a hypothesis and the Eyes puzzle remains unsolved.
