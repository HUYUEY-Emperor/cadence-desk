# Before collecting the scored trace

Pilot: 360 Windows primary-display wait intervals, approximately 8.33 ms.
The pilot is excluded from scoring. Do not switch the refresh mode.

Use one new 361-event sample, relative timestamps only. Require strictly
increasing times, each interval within 0.5 to 1.5 nominal periods, span
within 1% of expected, and 95% of intervals within 15% of nominal.
Otherwise suppress the cadence claim and advise a repeat measurement.
A fifth control removes event 101 from the same trace. Label it as injected.

Make four two-second, constant-rate lossless moving-bar test clips.
At 120 Hz, 24 fps should divide evenly (5 ticks). 25 fps should give
four longer and one shorter hold per five frames in the ideal fixed-refresh
model. In each pair, the altered control repeats frame 12 at frame 13
(1-based). Require exact timestamp spacing and detect duplicate decoded
frames independently of Spark. Never equate a repeated image with a fault
on arbitrary material. Never claim to measure the video player's output.

Score a single greedy Spark response per case. The visible answer must
select the first check, name the repeated frame or zero and classify the
nominal cadence. Compare with an independent deterministic gate. Refuse
invalid or conflicting output and show the measured fallback. Preserve
all five raw visible responses, including failures and timing.
## Second pass protocol, written after observing A–E

Spark 1.7B picked SOURCE for both clean clips despite returning frame 0.
Keep pass 1. Test a representation change on all five rows: send a short
card with explicit absence, first repeat index and the range of tick counts.
Ask for an action in an approved vocabulary. No action is supplied in a card.
Use small examples on 60 Hz. Keep the same model, generation settings and gate.

Reserve 30 fps and 50 fps (F and G, no repeats) as two fresh controls. Do not
retune after seeing their outputs. At 120 Hz their respective expected checks
are PLAYER and DISPLAY. These tests share a single measured display trace.
Technical correction: first F/G generation used a six-pixel step that
overflowed the 320-pixel row. FFmpeg reported a partial trailing packet.
Reject those clips, reduce the step to fit for rates above 25, require
exact byte counts, fail on decoding errors and verify each decoded
position. Recreate both controls under the same prompt and settings.
The card inputs to Spark do not contain pixels and remain unchanged.
