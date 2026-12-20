# Cadence Desk · 画面顿了一下，先查哪一环？

A 25 fps test pan on a 120 Hz laptop looked suspicious on paper. Which check
should come first? A local Spark model picked the source file even though it
reported zero repeated frames. The checks below caught that contradiction.
This project is a calibration lab for a constant-speed test pattern. It does
not claim that a real player's frames dropped.

**Try the replay** · Download [index.html](index.html) and open it offline.
Compare B in both modes, then switch to D and E. All evidence is embedded.
The interface is in Chinese. The English walkthrough follows below.

![25 fps and the intercepted model response](baselineB.png)

### One input through the system

1. Windows returned 361 vertical-blank wait completions on the active laptop
   display. The 360 intervals spanned 2999.9486 ms, median 8.33405 ms. The
   driver reported 120 Hz. See [text receipt](receipt.txt) and
   [measurement and query](receipt.png). Only relative times were recorded.
2. SkillHub [github/ffmpeg](https://skill.xfyun.cn/space/github/ffmpeg)
   v1.0.0, version ID 14454, guided the local Codex session to check
   the tool version, inspect first with ffprobe, and extract frames
   to new paths. We added exact PTS and decoded frame-hash checks.
   B.avi contains 50 evenly timestamped frames with no adjacent matches.
3. Assume fixed refresh, playback starting at tick 0 and no interpolation.
   The integer ceiling of successive frame times gives 5, 5, 5, 5, 4 ticks.
   At 25 fps this repeats every 200 ms. Actual scanout and player scheduling
   require separate measurements.
4. Spark chose SOURCE and even cadence, with frame 0. The checker requires
   all three fields to match an independent rule. It rejected that answer.
   Preserve the edit and compare the pan on an integer multiple such as
   100 Hz before changing the source. No display settings are changed here.
5. [Same clip, compact input](cardsB.png) now gets DISPLAY. In [D](cardsD.png)
   the signal is identical but the decoded image at frame 13 matches 12.
   Inspect the source first. [C](baselineC.png) shows the actual three
   decoded frames. In [E](cardsE.png) a deliberately removed event triggers
   remeasurement. The gap is injected, not a hardware fault.

### Measurements and limitations

| Case | Clip | Checked first action | Original input | Compact input |
| --- | --- | --- | --- | --- |
| A | 24 fps | PLAYER | reject | reject |
| B | 25 fps | DISPLAY | reject | accept |
| C | 24 fps, repeat at 13 | SOURCE | accept | reject |
| D | 25 fps, repeat at 13 | SOURCE | accept | accept |
| E | B with one missing event | REMEASURE | accept | accept |
| F | 30 fps | PLAYER | — | reject |
| G | 50 fps | DISPLAY | — | accept |

Each entry is one greedy response scored against the three required fields.
The score stayed at 3/5 on A–E. Compact input fixed B and broke C. On the
two additional controls it passed 1/2. Medians were 2748 ms (5 requests)
and 1434 ms (7 requests), excluding loading and including local HTTP.
Prompt caching, order, different prompts and case mix confound comparisons.
The second prompt includes examples. These results cannot establish a
speedup, general accuracy or causation. The first F/G generation overran
a scanline. Both were rebuilt and every pixel was checked. See
[protocol and changes](protocol.md) and [exact inputs and replies](record.json).

### Reproduce on Windows x64

Python 3.13.9 on Windows, Ryzen 7 6800H, RTX 3060 Laptop driving a 120 Hz
internal panel. Spark ran on the CPU with six threads. No external sensor,
display serials, screen recording or user footage. No firmware intervention.
FFmpeg 9.0.2, ffprobe 2023-02-13 git 2296078397. Use these on PATH or
set FFMPEG and FFPROBE to the executable paths. Python uses the standard library.

Extract [samples.zip](samples.zip) here. Replay and independently decode all
six lossless clips without a model or network connection.

~~~powershell
Expand-Archive samples.zip -DestinationPath .
python audit.py run1 cards
python receipt.py run1
python report.py run1 cards replay
~~~

For a new run, first find and read the skill in the project. Its SHA-256
is recorded in receipt.txt. This project used SkillHub CLI 0.3.3.

~~~powershell
npx @astron-team/skillhub@0.3.3 search ffmpeg
npx @astron-team/skillhub@0.3.3 install ffmpeg --namespace github --dir ./.agents/skills
ffmpeg -version
~~~

Use [official weights](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/tree/547ea7e236a6021ff027eab8e393f1bc38b6de81)
Spark-X2.6-1.7B-Q8_0.gguf (1,820,113,440 bytes) and the CPU archive from
[llama.cpp b12556](https://github.com/ggml-org/llama.cpp/releases/tag/b12556).
The original run downloaded the weights from Hugging Face with permission.
Check the cache and size and obtain the device owner's confirmation before
downloading missing weights. Set MODEL to the local GGUF path and LLAMA
to the path of llama-server.exe. No downloader is included. Use a single
fixed-refresh 120 Hz desktop for the same predictions. Use new folders.

~~~powershell
python lab.py fresh
python infer.py fresh
python refine.py fresh compact
python audit.py fresh compact
python report.py fresh compact my-replay
~~~

The server listens on loopback for each batch, with the web UI disabled,
and stops after it finishes. Do not publish server.local.log. The driver
timing includes Windows scheduling jitter. The capture is accepted only
under the thresholds in protocol.md. Rates in this demo are integers.
Variable-refresh modes, intentional holds, non-integer rates and ordinary
footage require separate validation. The initial prompt and compact prompt
are in infer.py and refine.py. The archive includes the prompts, inference
settings, trace, clips, decoded checks, frame extracts and visible responses.

Prepared for [HER Hack-Astron #9](https://github.com/XHToken/Spark-X2.6/issues/39).
The human entrant authorized the work and use of the laptop. OpenAI Codex
designed, implemented, ran and documented the experiment. Spark performed
the local triage step. No independent human evaluation is claimed.
