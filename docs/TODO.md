# TODO — maintainer's backlog

Work that is understood but not yet due. Not the roadmap: `ROADMAP.md` is product direction for
people who use the method, this is engineering debt for whoever maintains it. An item here carries
**what would make it due**, because an item whose trigger is "when someone remembers" is the kind
that gets found again three months later as a surprise.

## How an item is closed

**An item dies with a status line, never by being deleted.** Every item carries `**Status**:` on
the line under its heading — `open` · `doing` · `waiting` · `deferred` · `done` · `dropped` — and a
closed one keeps its text where it stands, with what closed it written into that line.

The board reads the **first word** after `**Status**:` (hub `PROTOCOL.md` §4.10, HUB-066); the rest of
the line is free text. Two words are not open work and are not closed either: **`waiting`** — released,
waiting for the user's test (the line names the version and what to test); **`deferred`** — put off by
the user's word (the line quotes it and says what would bring it back). `done` and `dropped` close;
any other word is open work.

Deleting is what this file did until 2026-09-06, because no item had yet been closed and the form
had never been needed. It loses the one thing worth keeping: a deleted item is indistinguishable
from an item that never existed. The counter changes and nobody sees a "done" — the history stays
in git, and the board that reads this file (autosound-hub, `scripts/board-collect.py`) does not
read git. The form comes from hub HUB-024; the shape of the status line is the board's, so that
this file is read rather than guessed at.

**A `done` line carries a COMMAND, not a description** — the same rule as closing a ticket on the
bus (`hub:governance/PROTOCOL.md` §4.3): something another person re-runs to see the claim for
themselves. "Snapped the proposal to the sample grid" is a description and is worth nothing;
`python3 rew_tool/state/apply.py … --sheet` is the claim. `dropped` carries the reason it will not
be done — and specifically why it cannot be fixed by doing the work, since anything else is just
`open` with a tired author.

    ## S-007 · Something that was due and is now finished
    **Status**: done 2026-09-06 · `scripts/run-selftests.sh` (53/53) · commit `abc1234`

The `**Due when:**` line stays as it was written. An item that turned out to be due for a reason
nobody predicted keeps its original trigger and says so in the status line: what actually brought
it in is worth more than a tidy record.

---

## S-001 · `deployment.py` cannot tell a DECLARED pin from a split

**Status**: deferred 2026-09-17 · the user, at the wave's review: "agreed — and recall we had the `frozen` mode, this seems to be about such cases"; it comes back with the first `frozen` run (hub `docs/PLAN.md` §8)

**Due when:** the first tuning project is pinned to a version and still being worked on. Not before.

**State today.** `rew_tool/deployment.py` refuses (exit 3) whenever two reachable deployments are
different commits. That is right for a split nobody chose, and wrong for a pin somebody chose on
purpose: a run held at `v3.0.33` for reproducibility will be refused every session, on the thing it
is doing correctly. A check that cries wolf on a deliberate arrangement teaches people to skip it —
and this module's own `verdict()` already carries that argument, in the paragraph explaining why
the grouping key is the sha and not the path. The same reasoning applies one level up, and this
item is where it lands.

**The form is already decided**, and it is the one shape on this machine that never drifted:
`autosound-tcc` carries the skill as a submodule, so the CONSUMER records the sha it expects and
git compares the record against what is checked out. Generalise that:

* the project records the version it is pinned to — a field beside the other project facts
  (`rew_tool/project.py`, `project.json`), not a new file and not a second place;
* a reachable deployment matching the record reads as **agreement**, not disagreement;
* a deployment that does NOT match the record is a harder failure than today's exit 3 — the run
  says which version its numbers were computed on, and something else is on the path;
* a project with no record behaves exactly as now. Absent is not the same as satisfied, and a
  silent default would put this module back where it started.

**What must not happen:** the pin becoming declarable in a file nobody compares against. That is
the failure this module was written for — the 2026-08-13 rule about the personal symlink lived in
a memory file, was contradicted by `install.sh:774`, and nothing noticed for thirteen days. A
declaration is only worth having where a check reads it.

**The case already has a name** (the user, 2026-09-17): hub `docs/PLAN.md` §8 `frozen` — a competition run on its own
repo, the method's pin fixed for the whole run. Its pin is the declaration this item wants read; the hub has not built
the mode yet (`hub-join-machine`, `hub-add-project`), so the first `frozen` run is when this is due.

**Trigger is live, not written down:** `deployment.py` already names this gap in its refusal when
one of the disagreeing checkouts is held (`DETACHED`), and points here. It arrives with the case.

**Raised** 2026-08-29, out of autosound-hub HUB-006, by the person whose run was pinned.

---

## S-002 · A proposed delay is printed in ms the device cannot hold

**Status**: dropped 2026-09-17 · handed to research: `gh issue view 156 --repo ayukhno/autosound-hub` (SKL-039) — the user: a research question, not skill work until a measurement or an RFC comes back through the skill's gate; the text below stays as the question's record

**Due when:** the first alignment sheet is entered by hand and the verdict is read at a tweeter
joint — or when the delay quantiser's direction (below) is measured, whichever comes first.

**State today.** The Helix quantises a typed delay to a **whole sample** at the processing rate
(10.4167 µs at 96 kHz; bench 2026-09-02, fact 3): 0.05 ms lands on 5 samples = 0.0521 ms. The
settings sheet (`state/apply.py`) keeps ms as the source of truth and derives samples for the rate,
so the samples column IS what the device holds — but `predict --align` searches on a 1000/rate grid
and reports `tau_ms` to four decimals, and `setup_import` checks a transcription against the
profile's `step_ms` (0.01), which is the UI's entry step and not the grid the device keeps. Worst
case half a sample per channel, 5.2 µs — 1.8 mm, or 19° at 10 kHz. Small, real, and unstated.

**The form:** snap a proposal to `round(ms × rate / 1000)` samples before it is printed, print the
ms the device will actually hold beside the ms that was asked for, and make `setup_import`'s grid
check use the sample grid when the profile says `delay.sample_quantised`. **Not before** the
direction is known: the two fractions measured (4.800 and 30.720 samples) both sat above the
half-sample, so rounding and truncation upward are not separated (`_open_questions` in the Helix
profile) — a snap in the wrong direction is a whole sample off, worse than no snap.

**Raised** 2026-09-05 from the Resonalyze-fork bench handoff (fact 3).

## S-003 · `apf1_response` models the typed corner; the Helix places a lower one

**Status**: dropped 2026-09-17 · handed to research: `gh issue view 156 --repo ayukhno/autosound-hub` (SKL-039) — the user: a research question, not skill work until a measurement or an RFC comes back through the skill's gate; the text below stays as the question's record

**Due when:** an AP1 band is prescribed on this hardware above ~2 kHz, or a second processor is
measured and the deviation turns out to be Helix-specific.

**State today.** Four points, one rig: typed 250 / 1000 / 4000 / 8000 Hz land at 248.8 / 993.2 /
3936 / 7611.6 (−0.5 / −0.7 / −1.6 / −4.9 %); AP2 in the same session within 0.05 %. The shape is a
clean first-order all-pass, so it is the frequency and not the form, and no simple law fits — not a
constant percentage, not an offset, not the un-prewarped substitution (7824 at 8 kHz). Cost of
modelling the typed value: 0.4° at 1 kHz, 0.9° at 4 kHz, 3.0° at 8 kHz. The method already prefers
AP2 (REW cannot mirror AP1 either), so today this is a documented deviation
(`helix-phase-allpass.md` §3, the `apf1_response` docstring), not a wrong number in a tune.

**The form, if it becomes due:** a per-profile correction table (typed → placed) read by
`eq_complex` for `APF1` on a profile that carries it — not a law, since none fits, and not a global
change, since it is one processor's. Four points are too few to interpolate honestly between; the
bench would need the octaves in between first.

**Raised** 2026-09-05 from the same handoff (fact 1).

## S-004 · The phase control's ceiling is known at one rate

**Status**: dropped 2026-09-17 · handed to research: `gh issue view 156 --repo ayukhno/autosound-hub` (SKL-039) — the user: a research question, not skill work until a measurement or an RFC comes back through the skill's gate; the text below stays as the question's record

**Due when:** a 48 kHz Audiotec-Fischer unit (a MATCH, or an older HELIX) is on a bench.

**State today.** `phase_rotation.MAX_CORNER_FRACTION = 3/16` — 18 kHz at 96 kHz. Three
recoveries at two references gave 18007–18010 Hz, which is 3/16 of the rate AND an absolute 18 kHz
within the spread; one rate cannot separate them. The rate-relative reading is taken (as Resonalyze
does); on a 48 kHz unit it predicts a 9 kHz ceiling where the absolute reading predicts 18 kHz, and
every setting at a reference above ~500 Hz would differ between the two. **One measurement decides
it**: any capped setting at a high reference on a 48 kHz device — the fitted corner is either 9 kHz
or 18 kHz. The constant is the one line to correct; the selftest's 48 kHz case (9 kHz, 7674 Hz for
90° at 5 kHz) is the assertion that would flip with it.

**Raised** 2026-09-05 from the same handoff (§1).

## S-005 · The alias guard reads the whole record; above 1 kHz the record is the cabin

**Status**: dropped 2026-09-17 · handed to research: `gh issue view 156 --repo ayukhno/autosound-hub` (SKL-039) — the user: a research question, not skill work until a measurement or an RFC comes back through the skill's gate; the text below stays as the question's record

**Due when:** a mid↔tweeter junction proposed by `predict.py align` lands 0.75 cycles or more from
a tune verified by ear and measurement. The record already carries `chosen`, `arrival_ms` and
`cycles_off`, so the case arrives with its own evidence.

**State today.** `align_joints` does not trust the sum-loss score alone: `arrival_difference_ms`
(the band-limited matched-filter envelope of A·conj(B)) says where the physical delay is, and a
score optimum 0.75 cycles or more away from it is recorded as an alias while the physical candidate
is proposed. That is the right shape — Resonalyze's #128 (`bd51791`) arrived at the same one — and
#128 measured its limit: at junctions above ~1 kHz a correlation over the FULL record is dominated
by the cabin, and in half of seven archived cabins' 1.3–2.9 kHz cells its extremum sat 3.4–4.7
periods from the owner's tune while passing every trust gate. Their fix reads the seed off
direct-sound cuts (one to two periods behind each wavefront) and, where two witnesses disagree by
a hair, lets the coherence bands vote. Our witness is validated at the bottom (an 88 Hz sub 12 ms
late, where one cycle is 11.4 ms) and on one mid↔tweeter junction (0.9 ms read where the impulse
peaks were 0.9 apart); nothing here has measured it across cabins at 2 kHz. **The score cannot be
the tiebreaker:** on #128's own numbers the alias scores HIGHER than the hand tune on `score_db`
(v6 L: −2.24 against −2.33), so a wrong witness is not caught by the ranking.

**What it is not:** a reason to port their search. The direct-sound cut is a property of the
MEASUREMENT — a gate on the solos before they reach `predict` — and the cheapest first move is to
read the arrival on gated solos and compare: one junction, one cabin, before any code.

**Raised** 2026-09-05 while reading the four upstream commits behind the re-pin of `sum_loss`
(CHANGELOG, Unreleased).

## S-006 · The junction ripple is read, not scored

**Status**: dropped 2026-09-17 · handed to research: `gh issue view 156 --repo ayukhno/autosound-hub` (SKL-039) — the user: a research question, not skill work until a measurement or an RFC comes back through the skill's gate; the text below stays as the question's record

**Due when:** a real junction reads `sum_loss_avg_db` better than −0.5 dB with `sum_ripple_db`
above 3 dB — a pair that adds coherently into a hump. Until one does, the number has not earned a
place in the ranking.

**State today.** `dsp_math.sum_loss` returns `ripple_db` (upstream `MeasureJunctionSpectrum`,
`56b07c8` / #172): the log-weighted RMS of the summed level about its mean over the junction band.
`predict` prints it in the junction table beside score and worst null. `score_db` does not see it
and `align_sum_loss` does not search on it. Upstream's own reason for the number — "two drivers
both wide open at the corner sum coherently into a 6 dB hump and lose nothing" — is a CROSSOVER
question, not a delay one: at fixed crossovers the phase-blind sum |A|+|B| does not move with
delay, so the only part of the ripple a delay search could change is the loss, which the score
already reads. Where it would matter here is `xover_select`, which ranks realizations against a
target and not by junction reading. On measured solos the ripple also carries the room, so a
threshold set on a synthetic pair would be wrong in a car; the trigger above is a real case, not a
number.

**Raised** 2026-09-05, same reading as S-005.

## S-007 · The README never says the EQ reaches the processor without retyping it
**Status**: done 2026-09-17 · `grep -n "REW-EQ-CopyPaste-Assistant" README.md` — the README's first list says the EQ is loaded, not retyped (the user asked for README and FAQ to be current, English first; commit `6fa281a`)

**Due:** in the documentation pass before v3.1.0, when the READMEs are reworked for the release.

"Writes nothing to your DSP — you enter it" reads as "type every filter in by hand", and that is not
the work it is. REW exports the EQ as a file the Helix PC-Tool imports in one go, and for processors
without a file import (Musway, ESX, Zapco) the
[REW-EQ-CopyPaste-Assistant](https://github.com/IvanBakhmutov/REW-EQ-CopyPaste-Assistant) pastes it.
Today `FAQ.md` links the assistant and nothing in `main` mentions the Helix import or which processors
the helper covers.

Where it came from: the unmerged branch `docs/readme-review` (2026-08-17, nine commits, last
`18eee3b`), whose README said: *"Never touches your processor: nothing changes in the car unless you
put it there. That does not mean retyping everything: REW exports your EQ as a file the Helix PC-Tool
imports in one go, and a copy-paste helper covers processors without file import, such as Musway,
ESX and Zapco."* The rest of that branch is superseded (two awards of five, English only); this item
keeps the one point worth keeping.

Done looks like: that point beside "writes nothing to your DSP" in all four READMEs, checked against
the tools as they stand then — whether the Helix PC-Tool still imports REW's file, and which
processors the helper covers.

## S-008 · `install.ps1`'s beta order has not yet met a real candidate
**Status**: dropped 2026-09-17 · the beta channel is not being developed (the user: releases go out as tags, and no `beta-v3.*-rc` is planned), so the trigger never comes; `Select-NewestOnChannel` stays as it is, read by `scripts/installer-consistency.py`

**Due:** when the first `beta-v3.*-rc1` is published.

`Select-NewestOnChannel` in `install.ps1` is READ by `scripts/installer-consistency.py` (its tag shapes
and sort key), not run: CI runs `install.sh`'s `newest_on_channel` on six fixed cases, on Linux and,
since v3.0.51, on `windows-latest` too — the bash half both times. The Windows VM run of 2026-09-13
went through the beta branch with no candidate published, so it could only return the newest release.

Done looks like: `install.ps1 -Channel beta -DryRun` on Windows naming `beta-v3.1.0-rc1` over `v3.0.x`,
and `v3.1.0` over its own candidates once released — or `installers-windows` in CI running the
PowerShell function itself on the same six cases, which would close this before any candidate exists.

## S-009 · `install.ps1` lists the app as "will install" right after installing it
**Status**: done 2026-09-17 · the branch's installer on the Windows VM: "OK   Autosound TCC, the desktop app -- updates to its newest release" on a machine with the app · commit `1b77afd`

**Found** 2026-09-14 on the Windows VM, in one PowerShell window: the `-Channel beta` run from `v3.0.52`
ended "OK   installed" and "OK   Autosound TCC -- on your Desktop and in the Start Menu"; the next run
of the same line (from branch `test-fixes-2026-09-14`) opened with "--   Autosound TCC, the desktop app
will install". Recorded only — not diagnosed (hub `governance/WAVES.md` §1).

**Seen again** 2026-09-17 on `v3.0.54` (S-012): the real run and the two app dry-runs after it, in one
window, each list "--   Autosound TCC, the desktop app     will install" while the real run ended "OK
installed". Recorded only.

Done looks like: a second run in the same window lists the app as already on the machine.

## S-010 · A terminal window pops up during the Windows install
**Status**: done 2026-09-17 · not seen on the stable channel during S-012's install (the user's watch; transcript `~/Downloads/тест/s012.txt`) — closed at the wave's review

**Found** 2026-09-14 on the Windows VM, running `install.ps1 -Channel beta` from branch
`test-fixes-2026-09-14`: during the install a terminal window appears — the user recognises it as the one
the app opens at its own start. Whether that is expected is not known yet; whose it is (`install.ps1`
calling the app, or the app itself) is for the wave review. Recorded only (hub `governance/WAVES.md` §1).

**When:** right after the app step prints "version v0.1.39 (beta channel)" and "OK   installed" — before
the line about the Desktop and Start Menu shortcuts.

**Not seen** 2026-09-17 on `v3.0.54` (S-012 step 1, the stable channel, app v0.1.39): no terminal window
during the install, by the user's watch. Found on the beta channel, not seen on the stable one; whether
that closes it is for the wave review.

Done looks like: the install either shows no such window, or says what it is when it opens.

## S-011 · Close the wave on branch `test-fixes-2026-09-14`
**Status**: done 2026-09-16 · `git ls-remote --tags origin v3.0.53` · merged `--ff-only` into `main`

**Due:** when the user says the wave is tested (hub `governance/WAVES.md` §1).

On the branch: the false "the update did not take" fix (confirmed on the Windows VM), CI once per wave
(hub #149, HUB-065), the findings S-009 and S-010, one title parser (#39: #33, #34, hub #152), the records that
could not hold what the method teaches (#40: #29, #30, #31, #32, #36), and one reviewer door
(#41: #28, hub #150; the shell wrappers are gone). Left: the review with the user of what goes in,
the full suite, the version bump and CHANGELOG entry on the branch, one PR, `--ff-only` into `main`,
the tag. Hub #149 closes after that merge, once the `gate` job on `main` is seen skipping the tests.

## S-012 · Run v3.0.54 on the Windows VM
**Status**: done 2026-09-17 · the transcript `~/Downloads/тест/s012.txt` and step 2's output below · open from it: S-009 (seen again), S-015 (agy not reached)

**Due:** after the other S-items of this wave are done — the user's word on 2026-09-17 ("after Sxxx"), so one VM run covers the final state of `wave-2026-09-16`, released as v3.0.54 on 2026-09-17. First asked for 2026-09-17 ("the Windows run, for tomorrow"). v3.0.53 was published with
one `install.ps1` line changed that no VM has run, v3.0.54 with its `gh` and `omp` defaults, and the reviewer fix of hub TCC-014 was proven on
macOS only. Each command below is one line, for a PowerShell paste.

1. **Update an install that has v3.0.52 or v3.0.53:**
   `irm https://raw.githubusercontent.com/ayukhno/autosound-tuning-skill/v3.0.54/install.ps1 | iex`
   — the Checking step names `v3.0.54`, no "the update did not take" warning, and the last block
   prints `python3 "C:\Users\<you>\.claude\skills\autosound-tuning\scripts\autosound_ai.py" doctor`.
2. **That line, pasted as printed** — `doctor` runs (PowerShell quoting holds) and names the channel.
3. **The reviewer through `agy`, from an ordinary PowerShell, not inside Claude Code** (the fix of
   TCC-014: the prompt goes on stdin, nothing for agy to read):
   `$env:AUTOSOUND_PROJECT_DIR="C:\Users\<you>\_autosound\testTCC8"; $env:AUTOSOUND_CRITIC_MODEL="gemini-3.8-flash-low"; "Translate into Ukrainian, one word: stage" | Out-File -Encoding utf8 $env:TEMP\q.md; python3 "$HOME\.claude\skills\autosound-tuning\scripts\autosound_ai.py" ask $env:TEMP\q.md`
   — an answer and `>> REVIEW_FILE: process\reviews\…-ask.md` in the project, no `read_file` denial,
   exit 0.
4. **Nothing left in the method's checkout:**
   `git -C "$HOME\.claude\skills\.autosound-tuning-src" status --short` — empty.
5. **What S-009 and S-010 look like on this version** — does the plan still say "will install" for
   the app right after installing it, and does a terminal window still pop up? Write down what is
   seen, under those items.

6. **The released installer, dry** (gh comes only with `-GitHub` now, no question):
   `& ([scriptblock]::Create((irm https://raw.githubusercontent.com/ayukhno/autosound-tuning-skill/v3.0.54/install.ps1))) -DryRun -Terminal`
   — no "Back projects up to GitHub?" question; on a machine without `gh` an "Optional: -GitHub also
   installs GitHub's gh…" line under the plan; with `-GitHub` added, gh is in the plan.
7. **omp only with `-WithOmp`** (S-014), same dry-run form: without `-Terminal`, no omp in the plan and an
   "Optional: -WithOmp also installs omp…" line; with `-WithOmp`, omp in the plan; with `-WithOmp
   -Terminal`, the line "-WithOmp: omp is for the app's model picker … left out." at the top and no error.

Done when each numbered line has its observation written here, with the VM and the date.

**Observations 2026-09-17** — the Windows VM (Parallels, ARM64), Windows PowerShell, in one window;
transcript `~/Downloads/тест/s012.txt` on the Mac:

1. Updated: the method block reads "version v3.0.54 / already installed -- updating to v3.0.54", no
   "the update did not take" warning, no GitHub question (gh is already here, so its sign-in came at the
   end and was skipped with `s`), and the `autosound_ai.py" doctor` line printed under "When you have
   time". The Checking step says "the tuning method (3.x)" and names no version on any run — the
   expectation above asked for more than it prints.
2. The printed line, pasted as is, ran (`doctor`, exit code 1). It names the channel — "▶ Рецензент:
   gemini-3.8-flash-low → провайдер google", "▶ Режим роботи: АВТОМАТИЧНИЙ (через API google)" — and ends
   "ПОТРЕБУЄ ВИПРАВЛЕННЯ ✗" with: no `.critic-env`; "Контекст autosound_context.md НЕ ЗНАЙДЕНО"; key
   `GEMINI_API_KEY` found, "OLD format (AIza…, 39 chars)", its model list "HTTP Error 400"; "Знайдено
   локальний CLI" `gemini` for google, anthropic AND openai; the live call "API key not valid".
3. **agy was not reached.** Exit 4, a refusal as designed: the reasons were listed — "API google: … HTTP
   Error 400: Bad Request — API key not valid" and "CLI 'gemini': Warning: 256-color support not
   detected … Ripgrep is not available … Error when talking to Gemini API" — the package went to
   `process\reviews\2026-09-17T10-24-06-ask-package.md` and the clipboard, and nothing was filed as a
   review. The CLI rung ran `gemini`, so the stdin fix of TCC-014 is still unproven on Windows (S-015).
   The garbled Cyrillic and the NativeCommandError lines came from the probe's own `2>&1 | Out-Host`.
   **Re-run the same day, after the user environment was cleaned (S-015)**, in a new window, with the key
   file set aside for the one run so the API could not answer first: ">> Виклик локального CLI 'agy'
   (google)...", the answer "етап", `REVIEW_FILE: process\reviews\2026-09-17T10-51-40-ask.md`, exit 0 —
   agy took the prompt on stdin on Windows (TCC-014's fix).
4. `git status --short` in the method's checkout: empty.
5. S-009 seen again (under that item). S-010 not seen: no terminal window (under that item).
6. `-DryRun`: no question, no omp block, and neither "Optional:" line — omp and gh are both already on
   this VM (step 7 shows omp "OK   already here"), which is exactly what hides them; the hints themselves
   cannot be seen on this machine.
7. `-DryRun -GitHub -WithOmp`: the omp block ("omp -- every non-Claude model for TCC's picker
   (metered) / OK   already here") and the gh block in the plan. `-DryRun -WithOmp -Terminal`: first
   line "-WithOmp: omp is for the app's model picker, and -Terminal installs no app -- left out.", no
   omp block, no error.

## S-015 · On the Windows VM the reviewer's CLI rung runs `gemini`, not agy
**Status**: done 2026-09-17 · `python3 skills/autosound-tuning/scripts/autosound_ai.py selftest` (the doctor block) and `doctor` on the Windows VM: the key "з файлу …\autosound\critic-env", "✓ Живий виклик (API google)", "▶ Режим роботи: АВТОМАТИЧНИЙ (відповів API google)" · commit `1b77afd`. The forced-`GEMINI_BIN` ✗ is proven by the selftest only: the VM's variable was already gone

**Found** 2026-09-17 on the Windows VM, S-012 step 3, from an ordinary PowerShell:
`autosound_ai.py ask` with `AUTOSOUND_CRITIC_MODEL=gemini-3.8-flash-low` tried the Gemini API first
("HTTP Error 400: Bad Request — API key not valid"), then "Виклик локального CLI 'gemini' (google)",
whose output was the Gemini CLI's own ("256-color support not detected", "Ripgrep is not available.
Falling back to GrepTool.", "Error when talking to Gemini API"). The installer on the same run reported
"Gemini reviewer (agy) -- already set up" at `~\AppData\Local\agy\bin\agy.exe`. Exit 4 with the
reasons and the package, as designed. Recorded only — not diagnosed (hub `governance/WAVES.md` §1);
`doctor` on the same VM (S-012 step 2) lists "Знайдено локальний CLI" as `gemini` for google, anthropic and
openai alike and does not name agy; the key is `GEMINI_API_KEY` in the old `AIza…` format, refused with
HTTP 400.

**Where it comes from on this VM** (2026-09-17, the review): Windows' USER environment holds
`GEMINI_API_KEY` = `AIza…` (39 chars) and `GEMINI_BIN=gemini`; the Machine scope holds neither, and there
is no `critic-env` — the AQ key the user set up is in neither scope. `GEMINI_BIN` wins in `detect_cli` for
EVERY vendor, which is why `doctor` printed `gemini` for anthropic and openai too — without saying a
variable forced it. agy, asked in another window, reported the same `GEMINI_API_KEY` (`AIzaSy…`) as its
auth. In a new window `doctor` (through the full python path, see S-016) also said "Модель рецензента не
задано", listed the models, and still printed "▶ Режим роботи: АВТОМАТИЧНИЙ (через API google)" under
its ✗ lines; the window blinked once while it ran.

**After the user moved the key** into `%APPDATA%\autosound\critic-env` and removed both user variables,
`doctor` in a new window: the config file found, "Ключ живий: 41 моделей", "current (AQ.…, 53 chars)",
local CLI google `agy`, anthropic `claude`. It still ended ✗: `gemini-3.8-flash-low` — an `agy` id — is not
in the key's list (the API has `gemini-3.8-flash`), so the live call got HTTP 404. A round does the same with
a key present: a model the key cannot call stops it with the key's list (exit 3) and does NOT fall through to
agy — step 3 of S-012 reached agy only because the key file was set aside for that run. Left for the wave: `doctor` does not say that `GEMINI_BIN`
forced the CLI; it prints `~/.config/autosound/critic-env` as the place to pin a model on Windows too; it
prints "АВТОМАТИЧНИЙ (через API google)" under a failed live call; one model variable serves two doors
whose ids differ. Also seen: `install.sh --help` still shows a `v3.0.46` one-liner.

**Fixed on `wave-2026-09-17`** (`scripts/autosound_ai.py`, its selftest covers each): a key and a forced CLI say
where they came from — a config file, or the environment every program inherits; a `GEMINI_BIN` naming the
closed `gemini` while `agy` is on PATH is a ✗ that says to remove it; every hint names this platform's config
file (`%APPDATA%\autosound\critic-env` on Windows); a model the key cannot call also says the other door
(remove the key, and the CLI with its own ids answers); the live call walks the round's ladder — an API failure
hands over to the CLI, a model the key cannot call stops at the choice — and the mode line says what answered,
or that nothing did. Seen on the Mac too, the same afternoon: the old `AIza` key exported from `~/.zshrc`.

Done looks like: step 3 of S-012 answers through agy on this VM, or the refusal says why agy was not the
CLI it ran.

## S-016 · In a new PowerShell window after the install, `python3` is the Microsoft Store alias
**Status**: done 2026-09-17 · the branch's installer on the Windows VM: "~\.local\bin now leads your user PATH -- a new window's python3 was …\WindowsApps\python3.exe" and "OK   python3 in a new window is ~\.local\bin\python3.exe"; a NEW window: `python3 -V` → 3.12.14, `Get-Command python3 -All` lists `.local\bin` first · commit `1b77afd`

**Found** 2026-09-17 on the Windows VM, after S-012: the `doctor` line the installer prints, run in a NEW
window — "Python was not found; run without arguments to install from the Microsoft Store, or disable
this shortcut from Settings > Apps > Advanced app settings > App execution aliases.", exit 9009.
`Get-Command python3 -All`: `~\AppData\Local\Microsoft\WindowsApps\python3.exe` first, then
`~\.local\bin\python3.exe`. The USER PATH lists WindowsApps before `~\.local\bin`; the Machine PATH
holds neither. The installer's own window worked because the installer puts `~\.local\bin` first in
that window's PATH only (`Sync-ProcessPath`). `install.ps1`'s comment at its uv step says uv puts
`~\.local\bin` at the FRONT of the user PATH; on this VM (uv already installed before this run) it is
not. The method's tools call `python3`, in a terminal and in Claude Code's Bash tool alike.

Done looks like: in a new window after the install, `python3 -V` answers with the Python the installer
set up. The VM is left as found, so the fix can be checked on it.

## S-017 · Analysing a tune that already exists — noted, not started
**Status**: чекає 2026-10-01 · built in v3.0.65 (#105): the route is in virtual-first.md, block X, `run --current`; waits for the Arbiter's walk on the Passat after AYA 17.10, before v3.1.0 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #105 (review) · in v3.1.0's scope, walked on the Passat after AYA 17.10; not walked or slipped → 3.2.x (the Arbiter at the release-prep review) · was: deferred 2026-09-17 · the user: "note it with the source, we do not go there yet"; it comes back when Phase 1's variants work on a fresh system and a tuner brings a car that is already tuned

**The route, in the Arbiter's words (2026-10-01):** «готова машина, зняти всі налаштування і криві як є, зняти всі
сирі криві з захисними фільтрами і за столом програти декілька варіантів покращення або пропозиції налаштування з
нуля. хотілось би мати таку функцію в релізі, але якщо це складно і ризиковано - відкладаємо до 3.2.x». Assessed from
the documents and `--help`, not the code: the settings enter the ledger (`setup_import.py`), the raw solos are Phase
0's capture, `predict.py --from-state` / `--delta-vs` predicts the current tune and any change from them, and
`resonalyze_engine.py run` builds the best configuration, alternatives and wishes. Missing: the route's order of work
(one document, which also answers S-080), an "as is" block in the capture sheet, and the current tune as the baseline
every variant is described against. The predicted "as is" against the measured "as is" checks the predictor for free.

**Due when:** Phase 1's variants (issue #38) work on a fresh system, and a tuner brings a car that is already
tuned. The user, 2026-09-17: "note it with the source, we do not go there yet".

**What Resonalyze has, read in the fork** (`Resonalyze-fork`, local): its AI bridge asks whether the user wants "a
look over a tune they already made" and judges every step against the user's tune, not the step before
(`docs/agent/AGENT_GUIDE.md:5-15`); its junction tune is "the crossover engine for a tune that already works" and
keeps the current crossover unless a candidate beats it by 0.5 dB (`REFERENCE.md:3334-3347`,
`dsp/CrossoverJunctionTuner.cs:242-248`). It has no importer for a whole third-party DSP project; only per-channel
PEQ banks travel, Helix's included (`MANUAL.md:991-996`).

## S-013 · Each REW reader names the smoothing it reads
**Status**: done 2026-09-17 · `scripts/run-selftests.sh` (73/73; `python3 skills/autosound-tuning/rew_tool/rew_api.py --selftest` holds every reader to its ask) · commits `c7c8e17`, `596a389` · decisions in `docs/RESEARCH-2026-09-17-reader-smoothing.md` §6

**Due:** research first — the user, 2026-09-17: "don't know, it needs researching". Done the same day:
live REW (nine positions × seven channels), math, REW's documentation, papers, practice. The user's
position from that conversation: `None` and `1/48` are one level, finer brings only interference —
the data agrees (§2.1). What each analysis asks is §6 of the research, for the user to decide
proposal by proposal. The recommendation below predates the research and is superseded by it.

`rew_api.get_fr(mid, smoothing=…)` asks REW for a smoothing on the read and leaves the Arbiter's view
alone (hub TCC-015, 2026-09-16). The callers below still call it without one, so what they compute
depends on what the person has set for viewing — a 1/6 view and a 1/24 view give different numbers:

- `rew_tool.py:286` (`analyze-batch`, band means), `:663-664` and `:706` (joints), `:787`
- `verify.py:99` (the post-sweep checks), `verify_prediction.py:135`, `ear_suspects.py:259`, `spot_check.py:80`

Raw (`"None"`) answers linear, ~55k points per sweep, so a band MEAN over it weighs the treble more
than today's log-spaced points do — a tool that averages over points cannot just switch. Recommended
per tool, for the user to confirm: `"1/48"` where a tool wants today's log-spaced shape without the
view's smoothing (`analyze-batch`, joints, `verify`), `"1/6"` where it reads tone (`ear_suspects`),
`"None"` where it does its own smoothing (`verify_prediction`). Done when every call names one and a
selftest pins the query each tool sends.

## S-014 · `omp` opt-in — asked once more, with its history
**Status**: done 2026-09-17 · the user: "install by flag" · `python3 scripts/installer-consistency.py` (check 5a) · commit `317dd6e`

**Due:** 2026-09-17, a question for the user before anything changes.

On 2026-09-16 the user chose "gh off, omp only with a flag" from a menu (docs/SIMPLIFICATION-2026-09-16.md
§7). The gh half is done on `wave-2026-09-16`. The omp half would reverse a decision taken twice —
2026-08-19 and 2026-09-09 — for a reason the menu did not show: *the person who wants omp is the person
who does not know the flag exists* (issue #25, and the comment above `WANT_OMP` in `install.sh`). What
changed since: the README and FAQ now name `omp` and `--no-omp` at the install step (issue #25's
2026-09-09 comment). Ask: keep omp on with the app, or make it `--with-omp` only. Close #25 either way.

## S-018 · RES-013's guard misses the cells it was written for: above 1 kHz the score follows a lying witness
**Status**: done 2026-09-17 · research answered with RES-016 (hub `#172`): the guard reads a second witness, the 2-cycle direct-sound cut, and fires on the proposal a cycle from it, on the two witnesses half a cycle apart, on RES-013's disagreement, or -- with no cut -- on a whole cycle moved · `python3 skills/autosound-tuning/rew_tool/predict.py --selftest` (cases i, k, l, m) · `hub/scratch/skill/res013_check.py` → 0 of 10 missed, 0 false alarms · wave-2026-09-17b

**Due:** research's ticket on this, which the user said is being written. Not before — the rule is
theirs (hub `#168` is an `rfc`, `ROLES.md` §0), and this item is the measurement, not a redesign.

RES-013 as accepted is implemented and green (`commit b8d98d1`, hub `#168`): at or above 1 kHz a
whole-cycle disagreement between the sum-loss score and the arrival witness is recorded
`chosen="unverified"` instead of being resolved. Then its own falsification (a) was run against the
integrated code, on the BMW F30 archive research measured it on — `hub/scratch/skill/res013_check.py`
through research's own cell loader, `REW_TOOL=<this tree>/skills/autosound-tuning/rew_tool
~/dev/autosound/research/.venv/bin/python res013_check.py`:

| tune · side | proposal, cycles from the owner's tune | chosen |
|---|---|---|
| root · head90 R | −4.53 | score ← **unmarked** |
| v3 · session R | −0.86 | unverified |
| v3 · validated R | −0.83 | unverified |
| v5 · manual L | +1.03 | unverified |
| v5 · manual R | −3.98 | score ← **unmarked** |
| v6 · session R | −4.36 | score ← **unmarked** |

(the four left sides not listed sit within 0.1 cycles of the tune and pass as `score`.)

**3 of 10 cells still overrule the hand tune by ~4 cycles with nothing marked**, so falsification (a)
fires. The guard tests whether the two CANDIDATES disagree; in those three cells they AGREE with each
other — the full-record witness reads the right tweeter 2.6–2.9 ms late and the score's best goes
there with it. A guard on disagreement cannot see a witness the score follows. The numbers reproduce
research's own table (their score's best, cycles from tune: −4.52 / −0.84 / −0.85 / −3.97 / −4.37) to
the second decimal, so this is the rule's shape and not the harness.

**What would settle it (for research to decide, not this tree).** A criterion that does not rely on
the two candidates disagreeing — e.g. above 1 kHz mark `unverified` whenever the proposal moves the
junction a whole cycle or more from the delay the DSP already holds (that makes the metric 0 of 10,
at the price of asking for a pair measurement on every large first-time move). Reported to the user
2026-09-17; research's ticket is what this waits for.

## S-019 · The release role cannot run `gh release delete` itself: the harness refuses it

**Status**: dropped 2026-09-22 · not the product's: the Arbiter, «це не проблема Продукту, це задача для моєї роботи. поки не проблема прибрати руками в кінці вехі» — a draft is cleared by hand at the end of a wave, and nothing in the method changes · was: deferred 2026-09-22 · W-2 review, the Arbiter: «що не включемо — то зрозуміти причину і відкласти» · the fix is a harness permission or a line in hub `RELEASE-CHANNEL.md` — process, which waits for the review between waves (`WAVES.md` §4); comes back when a release needs a draft cleared · was: open — noted 2026-09-17 on #173, where the user ran the command by hand.

Clearing the v3.0.56 draft needed `gh release delete v3.0.56 --repo ayukhno/autosound-tuning-skill
--yes`. Two walls, and only the second is ours to think about:

* `gh api -X DELETE .../releases/391041153` — refused by `guard-release.py`, correctly: `gh api`
  writes are content for every role, `release` included (`hub:governance/RELEASE-CHANNEL.md` §8.7).
  The path the guard leaves open is `gh release <sub>` from the `release` role.
* `gh release delete …` — passed the hub's guard and was then refused by Claude Code's own
  permission classifier as a destructive command. The user pasted it into the session instead
  (`! gh release delete …`), which is what actually deleted the release.

So the release role's one sanctioned write path currently needs a human keystroke every time. That
is not wrong — the release channel is content — but it is undocumented: nothing in the role's start
says "the delete will come back to you".

**What would make it due**: the next release that needs a draft cleared, or a `gh release edit`
/`upload` step landing in the same place. Then either a Bash permission rule for exactly
`gh release …` in this tree's settings, or a line in `RELEASE-CHANNEL.md` saying the last keystroke
is the user's by design.

## S-020 · The installers can fetch the engine archive now that a release carries it
**Status**: done 2026-09-23 · on the Windows 11 arm64 VM, no .NET SDK, by the Arbiter: `install.ps1` at v3.0.60 → "installed: resonalyze-engine-b0ce9fb-win-arm64.zip from v3.0.60, sha256 checked" + "the engine runs: Auto crossover on a 3-channel test set in 4.6 s"; `python3 …\rew_tool\resonalyze_engine.py smoke` → `smoke[resonalyze_engine] OK` (with the LR24 base). Found on the way: skill #60 (Codex/Claude CLI prompt as an argument on Windows), #61 (deliverables into docs/), #62 (the installer's TCC upgrade over a launcher uv does not own breaks the app); `py -3` is not the installer's Python (use `python3`) · was: doing 2026-09-18

**Due when:** someone installs the method on a machine without the .NET SDK and wants Phase 1's desk
step. Not before — a person with the SDK loses nothing today.

**State today.** `v3.0.57`'s release carries three archives, each built AND run through the synthetic
set on its own runner, with `SHA256SUMS` beside them (hub HUB-070, `RELEASE-CHANNEL.md` §12):

```
resonalyze-engine-b0ce9fb-win-x64.zip · resonalyze-engine-b0ce9fb-win-arm64.zip · resonalyze-engine-b0ce9fb-osx-arm64.zip
```

The installers do not know they exist. `install.sh` / `install.ps1` / `install.cmd` put the method
in place; `resonalyze_engine.engine_command` then looks for a prebuilt engine in
`installed_dir()` — which is empty unless the person ran `install-binary --from <zip>` by hand —
and otherwise reaches for the SDK, or says by name that neither is there.

**The form, when it becomes due.** The file name is computable from the tag and the platform, which
is why §12 requires that shape: `resonalyze-engine-<pin>-<rid>.zip`, the pin being
`resonalyze_engine.ENGINE_PIN` and the rid `resonalyze_engine.rid()`. So an installer can fetch
exactly one file from the tag it is installing, check it against `SHA256SUMS`, and hand it to
`install_binary`. Three things to decide with the user first, because each is a change in what an
install DOES:

1. **Asked or default?** ≈30 MB per platform on every install, against an SDK build on first use.
2. **A platform with no archive** (`linux-*`, `osx-x64`, and any future rid): the installer must say
   which way it went, not silently fall back.
3. **A pin that has no archive on that tag** — the engine pin moves with the submodule, not with the
   tag, so a tag whose run did not attach (v3.0.56 is one) has none. The installer reads the pin
   from the tree it just installed and asks for that name; a 404 is then "build from the SDK", said
   out loud, not an error.

Done when an install on a machine without the SDK ends with a working prebuilt engine, the choice is
the person's, and `installer-consistency.py` holds the three installers to the same decision.

## S-021 · Phase 1's variants run end to end on a fresh system, and what a wish really costs

**Status**: deferred 2026-09-23 · returns after the 3.1.x line is released (the Arbiter, 2026-09-23: «S-021 відкласти на після 3.1.х») · the feature half is in v3.0.60 (`resonalyze_engine.py smoke`, `variant_front.py --selftest`) · was: open 2026-09-23
for the test to answer: the user asked for the full variant to be built without waiting for a car, and
it is (`wish_variants`, on `wave-2026-09-18`) — so what waits is the run itself, on **`v3.0.58`** (tagged
2026-09-18); the software side is in place
(`docs/DESIGN-2026-09-17-phase1-variants.md` §6: 1–4, 5a–5c, 6 all done, S-020 the last of them).

**Due when:** now — it waits for a run, not for work.

**What to test, in the order §1 puts it.** A car and a system the method has not seen, from intake:

1. **Intake and capture** (Phase −1, Phase 0) — one impulse per driver from the tripod, loopback,
   `Repetitions 4`; the machine files validate (`contract.py check <project> --gate` exits 0).
2. **The tuner's crossover wishes in free words**, no form — a sentence like "BE4 between tweeter and
   mid, BW2 between sub and midbass, not sure between midbass and mid".
3. **The best configuration first, then the wishes against it** —
   `python3 rew_tool/resonalyze_engine.py run <project> <set> --out <dir> --wishes "…"`. What to
   watch: the driver types come from the roles and not from the engine's suggestion; an edge under a
   fragile driver's Fs floor comes back REFUSED with the nearest allowed setting named; the rear fill
   that does not fit the device is lowered and said so; a wish that broke a limit is not computed and
   says why.
4. **Coarse EQ before the delays** (`eq_propose --part 1`), then the delays and levels with it in the
   chains, then the sums into the target-curve visualizer (`sums_export.py`).
5. **The description in words, and the choice** — two or three variants, what each buys and what it
   spends; nothing entered without the tuner's OK.

**What would say it works:** a tuner who has not built any of this gets to a DSP setting they accept,
without a session reaching for a tool by hand that the phase documents do not name, and without a
number that has to be explained away. **What would say it does not:** a step that needs the author to
run it, a refusal whose nearest allowed setting is wrong for the car, or a variant nobody can choose
between because the description does not say what it costs.

**6. What the run now judges — issue #38's second piece, built 2026-09-18.** A wish is no longer read
only as a PROBE (that one junction, each side after its own delay). Every computable wish is also run
as its own WHOLE CONFIGURATION: its edges written in, Auto delay again over the chain, every junction
then re-read, with the delays that moved and any polarity that flipped named
(`rew_tool/resonalyze_engine.py` `wish_variants`; `DESIGN-2026-09-17-phase1-variants.md` §6, 5b). On
the Passat that read differently from the probe in the part a tuner would have met in the car: the
BE4 wish flips BOTH tweeters' polarity, and the BW2 wish moves the whole chain by about 3.9 ms.

So the test is no longer asking whether to build it. It asks the two questions only a car answers:
**does the whole-configuration report let the tuner choose** — is "what this wish costs" said in
terms they can act on — and **does Phase 3's control measurement agree with it** on the variant they
picked. A disagreement there is a finding about the model, not about the report's shape.

One guard is deliberately missing, and the test does not need it: there is no golden for a variant.
`acceptance` models ONE engine run against recorded values, and a variant is a sequence of three, so
a golden means teaching that harness the sequence. The synthetic `smoke` (CI) and the module's
offline selftest hold the pass instead. Worth building when a second car needs the same guard.

## S-022 · A prebuilt engine is found by the FORK's pin, so a changed wrapper runs the old binary

**Status**: done 2026-09-23 · W-2 package C · `python3 skills/autosound-tuning/rew_tool/resonalyze_engine.py --selftest` (the S-022 block): a fetched engine carries `WRAPPER.json` with the tag and this checkout's wrapper digest; `engine_command` builds this checkout's wrapper when the SDK is there, and otherwise runs the old one and SAYS so; `doctor` names it · was: open 2026-09-18 · **W-2 package C** (`docs/PLAN-W-2.md`) · · met while building #38's full variant: the wrapper changed, and the run
kept using the engine fetched from `v3.0.57` until it was deleted by hand.

**Due when:** a second person develops the wrapper, or a user updates the method by hand (a `git pull`
in the checkout rather than the installer) and the wrapper changed under the same fork pin.

`installed_dir()` is `…/engines/resonalyze/<ENGINE_PIN>/<rid>`, and `ENGINE_PIN` is the **fork's**
commit — the submodule's. The wrapper in `engines/resonalyze/*.cs` is ours and changes on its own; two
skill tags can carry one fork pin and two different wrappers, and `engine_command` prefers a prebuilt
engine over building this checkout. So a machine that has one runs the OLD wrapper, and says nothing:
the result's `pin` names the fork, which matches. An install or update through the installer overwrites
it (`fetch-binary` runs on every install), so the ordinary user is covered; a developer is not.

**The shape when it becomes due:** put the WRAPPER's own identity into the path or beside the binary —
the archive is built per tag, so the tag it came from is the honest name — and let `engine_command` say
which it is running when the two disagree. Not the fork pin alone.

---

## S-023 · SCR-059 is done in `main` and has no tag: close the ticket, or wait for one?

**Status**: done 2026-09-22 · `git merge-base --is-ancestor 9de1085 v3.0.59 && echo in` → in; hub `#178` closed with that line at the W-2 review (W-1 said it would close with that tag) · was: waiting 2026-09-19 · the work is in `9de1085` (`rew_tool/intake.py` — the intake's fields,
enumerations and couples as data, the gate's list read off `contract.GATE_REQUIRED`, and the writer for
the car / channel map / measurement chain), the whole suite green (78/78), the CHANGELOG entry under
`## [Unreleased]`. Hub `#178` is still `accepted` — the question was put to the Arbiter and the session
stopped before it was answered.

**Due when:** the Arbiter answers. Three ways, and the first is the one recommended:

1. **Close `#178` now, let the tag come with the wave.** TCC vendors the method by sha, so its half
   (the form) can be built against `9de1085` today and pinned to the tag when the wave cuts one. The
   receipt names the commit and the run, which is what a proof line owes.
2. **Hold it in work until `v3.0.59` exists.** Honest about "released", but TCC does not learn its half
   is ready and waits for nothing.
3. **Cut the release now** — branch, PR with the full CI, `ff-only`, `tag-check.sh v3.0.59`. An hour or
   two, and outside the wave's order; only worth it if the tag is needed on a machine today.

**What is NOT owed here.** Nothing in the method waits on this: the module, its selftest, the board row,
`phase_-1_intake.md` §0.6 and the schema doc all landed together. This item is the bus's bookkeeping and
the release's timing, not unfinished work.

---

## S-024 · An imported fact keeps saying `measured`, so the intake cannot tell a copy from a measurement

**Status**: done 2026-09-20 · W-1 package C · `python3 skills/autosound-tuning/rew_tool/project.py selftest` (mark-imported keeps the value and the time it was measured there) · `python3 skills/autosound-tuning/rew_tool/contract.py selftest` (reported, gates nothing) — the METHOD's half; TCC writes the import record under hub `#185`. Found 2026-09-19 in the export package
`passat-b8-2026-car-2026-09-18.zip` (tcc 0.1.41, method 3.0.58): its seven `channels[].fs_hz` facts carry
`"source": "measured"` with the source build's `at` (`2026-08-21T15:18:52`), and land that way in a project
created on 18.09 on another machine. TCC's half rides as hub `#185`.

**Due when:** TCC writes the import record and the imported provenance asked for in `#185`. Until then the
method has no way to read what it is looking at, and this session watched the cost: the skill's opening
report had to INFER the seed from the folder's history and then handed the user a contradiction
(project named `EPY-Sep2026`, inherited `preference-profile.md` describing a competition tune that calls
EPY its opposite) as a decision for him — when it was not his choice at all, but a consequence of the copy.

**What the method owes, once the record exists:**

1. **Read the import record, do not guess the seed.** A section the user deliberately excluded (the cabin
   flaws, in this case) is «to be measured here», not «missing» — and today those two are indistinguishable.
2. **An imported `fs_hz` is closed by the Arbiter's word, not by a second impedance run.** The user's
   decision 2026-09-19: «галочка вмикнута (стоїть) — імпеданс складна штука і міряти його другий раз це
   подвиг». So the gate must NOT demand a remeasurement, and a protective HPF may be derived from an
   imported Fs — but the fact stays marked as imported, and any report that uses it names where the number
   came from and when it was measured there.

---

## S-025 · `hardware.controls` mixes the control module's knobs with the processor's features, and accepts any key

**Status**: done 2026-09-22 · W-2 package A · `python3 skills/autosound-tuning/rew_tool/project.py . selftest` (the S-025 block: `realcenter` refused as a processor feature, `VirtualX` refused without the person's word, `SubRC` / `RemoteToneControl` / a user's own `HU bass` accepted); the rule is written in `project-schema.md` and `naming-and-structure.md` · was: open 2026-09-19 · **W-2 package A** (`docs/PLAN-W-2.md`) · · W-1 collection · the user, on the six entries the export carries: «не лізь
туди, там ще складніша логіка роботи — просто OFF для налаштування».

**Due when:** the intake touches `hardware.controls` again. The rule to carry is ONE line — during tuning
the control module is OFF (TC/RTC, FX) — and the method does not model the module's logic, its modes or
what a step is worth.

What was measured on the package: `hardware.controls` holds `RTC`, `RealCenter`, `RearRC`,
`RemoteToneControl`, `SubRC`, `VirtualX`, and (a) the Conductor is ONE physical knob whose modes cycle by
press — volume → sub → rear → tone — so four of those «controls» are modes of one knob, while `RealCenter`
and `VirtualX` are processor features, not knobs at all; (b) the knob set is a property of the control
module (a Conductor; other modules carry other knobs) and is itself configurable, so it can be asked but
never assumed; (c) `VirtualX` is not in the bundled DSP profile's feature list
(`knowledge/dsp/profiles/audiotec-fischer-helix-dsp-ultra-s.json`: RealCenter, DynamicBass, SubXpander,
ActiveToneControl, RemoteToneControl, SubRC, RearRC), and nothing refused the unknown key; (d) the values
are not positions but decision history, dates and measurement numbers.

**Not owed:** modelling the module. The user closed that explicitly.

---

## S-026 · The level a series was measured at lives in the taste profile, and is unreadable as a quantity

**Status**: done 2026-09-23 · W-2 package E · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (`capture-start … --level "-25 dB rel. max" --level-read-as "7 lamps"` recorded on the round; a level with no dB refused); `process-schema.md` documents it · was: open 2026-09-19 · **W-2 package E** (`docs/PLAN-W-2.md`) · · W-1 collection · `preference-profile.md` line 28 of the exported
`passat-b8-2026`: «Суддівський рівень: 7 лампочок майстра, ГП USB → Douk U2 → оптика», while the scale sits
in the prose of a different field — `hardware.controls.SubRC`: «майстер: 60 дБ кроками 1 дБ, лампочка = 5
дБ, у лампочці 5 кроків яскравості».

**Due when:** the next capture round is opened on a car whose level is set on a Conductor.

Two faults, and the second is the one that bites. First, the level at which a series was captured is a
CONDITION OF THE SERIES, not taste — and it was sitting in the one file that (the user's decision
2026-09-19, hub `#185`) must never travel to another project, so it disappears exactly when a new build
needs it. Second, «7 лампочок» is not a quantity: to read it in dB you need three more facts the file does
not hold — twelve lamps, five 1 dB steps per lamp, the top lamp is 0 dB. The user supplied them 19.09, so
the arithmetic is now closed: **7 lamps = −25 dB rel. max** (the eighth lamp starts with the next step).

**The shape:** the round records the level as a quantity — `−25 dB rel. max` — with «7 лампочок майстра» kept
as how it is read off the Conductor, not as the number itself.

---

## S-027 · A prose source line is read as a path, and the intake reports the file as gone

**Status**: done 2026-09-22 · W-2 package A · `python3 skills/autosound-tuning/rew_tool/contract.py selftest` (the `sources` block now carries `autosound-measurements/.../{README.md,manifest.json} (…)` and `/data/…/irs_48/*.json`, and `sources_gone` still holds only the two literal paths) · was: open 2026-09-19 · **W-2 package A** (`docs/PLAN-W-2.md`) · · W-1 collection · `project.json.sources` holds
`autosound-measurements/.../2026-08-20_front-set-02/{README.md,manifest.json,dsp-state.json} (стан DSP та
стенда під час baseline)` — a brace list of three files inside a prose citation. The skill's opening report
in `EPY-Sep2026` named it as `.../{README.md` and said it «more does not exist».

**Due when:** the intake checks a source line's existence. Either it parses the brace list, or — better —
it does not treat a `sources` line as a path at all: the field is prose with a note in parentheses, and
three of the six lines in that file are not paths to begin with (`REW-сесія new-logic-EPY.mdat: імпеданс-свіпи (imp) → виміряні Fs`).

---

## S-028 · The session's `python3` dies on `xcrun` in an x86_64 shell, and the doctor does not name it

**Status**: done 2026-09-23 · W-2 package C · `python3 skills/autosound-tuning/scripts/autosound_ai.py selftest` (`machine_lines`: a shell under Rosetta and a git that does not run are named, with `arch -arm64` and `brew install git`); `doctor` prints them first · was: open 2026-09-19 · **W-2 package C** (`docs/PLAN-W-2.md`) · · W-1 collection · the skill session working on `EPY-Sep2026` had to run every
command as `arch -arm64 /usr/bin/python3` and told the user so as a footnote: its shell was running as
x86_64, where `python3` falls over on `xcrun`.

**Due when:** the doctor block is next touched. The finding is that the session diagnosed this itself and
carried the workaround by hand — `selftest`/`doctor` said nothing, so the next session on that machine
starts by rediscovering it.

---

## S-029 · A session said the user closed the question window; no window had appeared

**Status**: done 2026-09-20 · W-1 package A · `grep -n "did not reach him is NOTHING AT ALL" skills/autosound-tuning/references/core/feedback-loop.md` — found 2026-09-19, the user, on the reply he got in `EPY-Sep2026` after the
cleanup: «в відповіді побачив ось таку фразу "Вікно питань ви закрили — лишаю їх текстом, відповісте як
зручно." — а вікна не було».

**Due when:** the method next says how to ask. `references/core/feedback-loop.md` tells a session to ask
closed questions with ready options (`AskUserQuestion`), and says nothing about the case where the call
does not reach the user — so this session filled the gap by inventing an action the user never took.

**The rule to write:** the questioning MECHANISM is never retold, and its outcome is never attributed to the
user. A question that did not reach him is not «you closed it» — it is nothing at all: the questions go into
the text, with no claim about why. Same class as hub `CLAUDE.md` «відмова механізму не переказується», with
the extra harm that here the retelling named the user as its cause, and he had to correct a report about
himself.

---

## S-030 · The input that does not stick is AUX, and the trigger named in the knowledge row is the wrong one

**Status**: done 2026-09-22 · W-2 package A · `grep -n "The measurement input does not hold" skills/autosound-tuning/knowledge/dsp/helix-dsp-ultra-s.md` and `grep -n "re-check it after every configuration write" skills/autosound-tuning/SKILL.md` · was: open 2026-09-19 · **W-2 package A** (`docs/PLAN-W-2.md`) · · W-1 collection · the user, correcting the row this session's reply quoted to
him: switching the input from BT to AUX does not hold — at the next configuration write or DSP reconnection
the input stands at BT again. So it hits exactly ONE input: AUX, which is where the Scarlett feeds the
measurement signal. «запиши це собі як задачку виправити потім».

**Due when:** the knowledge row or the pre-session checklist is next touched.

`knowledge/dsp/helix-dsp-ultra-s.md` line 13 (Presets) records the symptom as «switching can silently reset
the INPUT to another card — check the input after every switch (Pre-session #4)». The symptom is real; the
trigger is not the one the Arbiter sees on his own machine. Preset switching is what got blamed, and a check
tied to it fires at the wrong moments and misses the ones that matter.

**The shape:** the row says what was observed — AUX is not retained across a configuration write or a
reconnect, and the fallback is BT — and the check moves from «after every preset switch» to «after every
configuration write, every reconnect, and before every series», because the input that silently disappears
is the MEASUREMENT input. A series captured after it reverted is a series through the wrong path.

---

## S-031 · A plan step carries a COUNT, and has nowhere to carry what it covers

**Status**: done 2026-09-20 · W-1 package A · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (the `covers` block) · `add-step <id> <name> --covers a,b,c` — found 2026-09-19, the user, on the plan rendered in TCC's window: «ось такий
пункт в плані зовсім не зрозумілий» — the step reads `Закрити відкриті поля: project.json (8) і
dsp_profile.json (5)` and nothing else. Thirteen fields, named nowhere he can see.

**Due when:** the plan's steps are next written or rendered.

Two halves, and the second is why rewording alone will not fix it:

1. **The names exist and were dropped.** `project.py <dir> open-questions` and `dsp_profile.py
   open-questions` print the unresolved facts as dotted paths, and the same session had already named
   several of them in the chat («вхід для свіпів, гейни трьох підсилювачів, моделі драйверів тилу
   r-L/r-R»; profile: «чи всі яруси перелічені», the 60-band budget). The plan — the one artefact the
   Arbiter acts on — kept only the two counts.
2. **A step has no field for its content.** `state/process.py` `add_step` writes `id`, `name`, `status`,
   `source`, `attempt`, `skip`, `phase`, `evidence`. There is no `covers`/`detail`, so the substance can
   only be crammed into the title, and a front-end that renders a checkbox list has nothing else to show.

**The shape:** the name names the things — the first two or three and `+N` — AND the step gains a `covers`
list (the dotted paths, as `open-questions` prints them) that a window can expand and a session can tick off
mechanically. Same class as hub `CLAUDE.md` §9.20 and the Arbiter's standing rule: a bare number is not a
subject. When `covers` exists, TCC's window renders it — that half rides on a ticket, not on this item.

---

## S-032 · A different reference seat is a different PROJECT, not an option inside one

**Status**: done 2026-09-20 · `python3 skills/autosound-tuning/rew_tool/project.py selftest` (the six, written once, a second different one refused with the route out) · `python3 skills/autosound-tuning/rew_tool/intake.py selftest` (the field writes through that writer) · `project.py <dir> project-type` · **CONFIRMED by the Arbiter**, and he widened it: «проект може бути тільки одного типу: водій, пасажир, обидва, всі, задній пасажир ліворуч, задній пасажир праворуч. робимо». So the seat is not an enum with three values inside a project — it is WHAT THE PROJECT IS, with six of them, and «all seats» is one of the six rather than the exception he had guessed at. Taken into the next wave. Found 2026-09-19 · W-1 collection · the user, from the test: tuning the stage for the PASSENGER
means taking every raw curve again and walking the whole process, so it belongs in its own project rather
than as a setting in an existing one. He adds, as a guess and not a decision: the «for ALL seats»
configuration is probably the same — and it is **not** to be confused with the FULL preset, which is about
the rears and surround.

**Due when:** the intake's seat question is next touched, or a second seat is actually tuned.

What the method says today: `goal.reference_seat` is an enum inside ONE project —
`{driver | driver_and_passenger | all_seats}` — coupled with `car.drive_side` in the `seat` couple
(`rew_tool/intake.py`), and that couple exists because «driver only» was corrected to «driver and front
passenger» five minutes later and a recorded decision had to be voided. The coupling fixed the FORM; this
finding says the fix was too small. A seat is not a field that can be corrected — changing it invalidates
the measurement base, which is what the voided decision was really telling us.

**The six types, settled 2026-09-20** (his words, verbatim): `водій` · `пасажир` · `обидва` ·
`всі` · `задній пасажир ліворуч` · `задній пасажир праворуч`. **A project is of exactly one of
them.** Two things follow that the earlier text left open: «for all seats» is NOT the exception —
it is one type among six, so the guess in the first paragraph is answered; and the rear seats are
named individually, left and right, because on an asymmetric install they are not one place.

**What it changes, now that he has confirmed it:** the seat stops being a revisable answer and becomes part of
what a project IS; presets stay what they are (SQ/FULL live in one project on one measurement base — FULL is
rears and surround, not a seat); and the car package from hub `#185` gets its clearest use — starting the
passenger's project from the driver's DESCRIPTION (car, channel map, DSP, mic, amps) with none of its
measurements, which is exactly the class split that ticket asks for.

---

## S-033 · The intake as a form the skill itself serves — Ukrainian prototype first

**Status**: done 2026-09-22 · W-2 package A · the form the skill serves: `python3 skills/autosound-tuning/rew_tool/intake_form.py selftest` → `selftest OK (intake_form) — 75 fields in one table …`; built in eight rounds with the Arbiter (`docs/DESIGN-2026-09-22-intake-simplified.md`) · was: open 2026-09-19 · **W-2 package A** (`docs/PLAN-W-2.md`) · · W-1 collection · the Arbiter's decisions, taken in conversation 19.09. The
intake is 71 fields, 38 of them required (`rew_tool/intake.py`, SCR-059), and today they are asked in chat:
a front-end cannot render them, and the car half has twice arrived as free text AFTER the gate refused.

**Due when:** the wave's review takes it; the spec below is what was settled, not a plan that starts itself.

**Where it lives — the skill, not TCC.** The page and a small local server are generated from `FIELDS` /
`COUPLINGS`, and TCC opens that page in a webview. The Arbiter, 19.09: the intake is needed beyond TCC —
a terminal session must be able to hand a person a form too. One renderer, one definition; TCC writes no
questions of its own, which is the drift that the car package already cost us (hub `#185`).

**The shape as settled:**

- **Three kinds of control, because the fields are three kinds.** 30 fields carry an enumeration → pick
  lists and checkboxes. 22 are per entity (12 per channel, 4 per tier, 4 per amp, 1 per virtual channel,
  1 per control) → a TABLE, not a flat form; on the Passat that is 12 columns by 20 rows. 23 are typed
  free text, and some of them are valuable precisely because they are (`goal.wishes`, `constraints`,
  reference tracks).
- **The 7 couplings render as ONE control each.** That is the whole fix for the voided seat decision.
- **Probes, not questions:** `rew.api_reachable`, `rew.input_clip_checked`, `dsp.readable` are things the
  tool can answer; a form that asks them asks the person to do the tool's job. Same class as S-030's AUX
  input — a check, not a question.
- **Colours are computed, nothing new is bookkept:** red = required by the gate and empty
  (`gate_requirements()`), yellow = optional and empty, green = filled (`open-questions` says which).
- **Groups and tabs:** the 8 groups can be asked one at a time without walking the whole intake, as long as
  a couple is not torn apart; the full form stays reachable on tabs. `target_curve` (10 fields, 1 required)
  is taste and belongs at Phase 5, not at the intake.
- **The form never closes the gate.** The gate is `contract.py check --gate`; the page shows its verdict.
- **Writing goes through the writers that exist** — `intake.save()/save_car()/save_channel()/save_amp()` —
  and the session reads the result from the project's files, not from the chat.

**Language — the Arbiter's decision 19.09:** the prototype is in **Ukrainian**, because he proofreads it
himself; the other languages come before the release, and the Advisor helps with them. This is the one part
a form cannot get for free: the session translates the method's English questions on the fly, a static page
cannot, so the labels ship as DATA (a label per language beside each field), the way `README`/`FAQ` already
live in four languages under `scripts/i18n-check.py`.

**TCC's half rides as a ticket when the page exists** — opening it, and rendering a plan step's `covers`
(S-031) in the same window.

---

## S-034 · The feedback rail can only CREATE an issue, so commenting goes around it

**Status**: done 2026-09-20 · W-1 package D · `python3 skills/autosound-tuning/rew_tool/gates/side_effect.py --selftest` (post_comment: repo from CHANNELS, the issue number verified) — found 2026-09-19, the session on the test machine, after sending five
findings: the gateway does not comment, only create, so it sent the four comments with raw `gh`,
taking the repository out of `side_effect.CHANNELS` rather than из its own head and checking every
returned URL against it.

**Due when:** the next finding has to be added to an issue that already exists.

That session did the careful thing, and the carefulness is the point: `gates/side_effect.py` exists
because a model once invented a plausible repository and reported a fabricated issue URL (skill `#23`).
Its rail is `post_feedback` → `gh issue create --repo <hardcoded>` with the returned URL verified. There
is no `post_comment`, so «add this to #39» has **no guarded path at all** — and the way round it is a
raw `gh` call with the target chosen by whoever is typing, which is the exact shape the rail refuses.

**The shape:** a `post_comment(issue_url_or_number, body_file, channel=…)` beside `post_feedback` —
same closed `CHANNELS`, same `guarded_run`, same returned-URL verification (the comment URL carries the
repo and the issue number, so it verifies the same way). `--repo` never comes from the caller.

---

## S-035 · Every feedback issue from one car gets the same title, and the 24-hour dedup guard eats the second one

**Status**: done 2026-09-20 · W-1 package D · `python3 skills/autosound-tuning/rew_tool/gates/side_effect.py --selftest` (two findings from one car are two titles) — found 2026-09-19, the session on the test machine: «Заголовок шлюз складає
з авто+DSP, ігноруючи назву в тілі» — both new issues arrived as `Feedback: VW Passat B8 · Helix DSP
Ultra S` and were renamed by hand right after creation.

**Due when:** two findings are sent from one car inside a day — which is what a test session IS.

`side_effect.post_feedback` builds `title = f"Feedback: {car} · {dsp}"` and the body's own heading is
never read. Renaming afterwards is not the whole cost: the function also guards against double-posting
with `_recent_duplicate(title, …)` over `_DEDUP_HOURS` (24 h), and since the title does not vary, the
SECOND finding from the same car in one day is refused as a duplicate of the first. On 19.09 that did
not bite only because the session renamed each issue immediately after it was created — an accident of
its own tidiness, not a property of the rail.

**The shape:** take the title from the caller (the body's first heading is the obvious source), keep
`car · dsp` as a suffix or a label so the provenance survives, and let the dedup guard compare what is
actually distinguishing. A guard keyed on a constant is not a guard.

---

## S-036 · A protective record cannot tell a considered OFF from a front-end's bulk default

**Status**: done 2026-09-20 · W-1 package C · `python3 skills/autosound-tuning/rew_tool/protective.py --selftest` (a bulk default is a question) · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (sources, a channel outside the round refused, and the amendment path) — found 2026-09-19, the session on the test machine refused to accept what
TCC wrote: «Під час імпорту TCC записав `протектив = OFF` на всі 10 каналів за одну секунду, включно з
тилом поза раундом», while the Arbiter's words were the opposite — the filters were in the chain. It
recorded the need for his word instead of writing the fact, which is the right call: a false `OFF`
means a filtered sweep is later read as bare.

**Due when:** the next round is marked by a front-end rather than by hand.

`state/process.py set_protective` is deliberate about this: `"OFF"` is an ANSWER («swept with nothing
in the chain»), and a channel left out is «nobody said», which `protective.should_de_embed(...,
baseline=True)` answers `check` for. What the record cannot carry is WHO said it. Ten channels in one
second is a default being written as ten answers, and every later reader — `predict`, `analyze-joints
--process`, `eq_propose` — takes them as the Arbiter's word. Two smaller things fall out of the same
write: the record accepts a channel the round never captured (the rear), because `set_protective`
checks the open round but not the round's own `expected` list; and a bulk write leaves no trace that it
WAS bulk.

**The shape:** provenance on the record, the way `fs_hz` carries it — `source: user | front_end |
default` — and `should_de_embed` treating a front-end default as `check`, not as an answer. Same class
as S-024: a fact whose origin is not written reads as everybody's word.

---

## S-037 · The Arbiter's read of the form prototype — eight points, and two of them are not about the form

**Status**: done 2026-09-22 · W-2 package A · his eight points, each against the page rendered by `intake_form.py render <empty project> --lang uk`: 1 there are no tabs, one page opens · 2 the AI's language is the interface's (round 5, his decision) · 3 and 4 the reviewer channel and the directory are derived, not asked · 5 the examples are gone from the car labels (`Модель`, `Покоління`, in uk/en/de/pl) · 6 the drive side sits in the second block, with the car and the seat · 7 the DSP is picked from the bundled library · 8 the capability block is asked only for a processor the library lacks (`/new-dsp`). The `car_identity` label reads «Машина: чотири частини однієї назви» · was: open 2026-09-19 · **W-2 package A** (`docs/PLAN-W-2.md`) · · W-1 collection · his review of `intake_form.py`'s first page 19.09,
deferred by his own word to a session of its own: «давай це в окрему сесію відкладемо — тут
потенціал». Nothing below is implemented; this item is what that session starts from.

**Due when:** that session opens. S-033 holds the spec it is changing.

1. **Open the first page.** No tab is active until the URL carries a hash — the page should land on
   the first group.
2. **Two languages, not one.** The AI's language and the person's can differ — measured in practice,
   his words. The interface language is TCC's when TCC is there; the form may show it, not own it.
   Today `project.language` is one field and the page assumes it answers both.
3. **The reviewer channel is a CHOICE from what is available**, like picking a base model — not a
   line of free text. And it may already be settled before the intake (see 4).
4. **«Where does this project live» is not a question.** The skill knows the directory it was
   started in; asking it is asking a person to retype what the tool holds. He puts 3 and 4 together:
   both look like things settled when the PROJECT is created, and the intake should simply know them.
5. **Drop the examples from the labels.** `Модель (назва на шильдику — Passat)` → the model is
   obvious; `Покоління (серія випуску — B8)` → drop `B8`. An example in a label reads as part of the
   question.
6. **`Ліво- чи правостороннє кермо` goes to the TOP of the page.** It is coupled with the reference
   seat for a reason, and it shapes every asymmetry decision that follows.
7. **The DSP is picked from the library** — `knowledge/dsp/profiles/` via `dsp_profile.py
   list-bundled` / `find-bundled` — and only a processor that is NOT there is typed in by hand.
   The vendor is not required: the model settles it.
8. **«Можливості DSP» is not a user's question.** His words: it looks like clutter that complicates
   the process — check it. And the questions after it come with no choice at all (`dsp.tiers`,
   `max_count`, `eq`, `crossovers`, `delays`, `presets` are free text).

**What 7 and 8 are really saying, and it is one thing.** The capability block is the DSP profile's
interview, and the method's own rule is that it is asked ONLY when the library has no exact
vendor+model match (`project-intake.md` §4, `dsp_profile.find-bundled` refuses to approximate). The
Helix DSP Ultra S IS in the library. So the form is putting thirteen questions to a person that a
bundled profile already answers — the interview is the fallback, and the prototype renders it as the
default. Fixing that removes most of the free-text fields he was reacting to.

Also from the same reading: the Ukrainian label for `car_identity` was `Машина — одна особа`, which
reads as "one person". It is `the four parts are one identity` — «чотири частини однієї назви».

---

## S-038 · After the raw capture the session ANALYSED the arrivals, and Phase 1 exists to do exactly that

**Status**: done 2026-09-20 · W-1 package A · `grep -rn "what the CHECK said" skills/autosound-tuning/references/phases/` — found 2026-09-19, the Arbiter, reading the dialogue that followed the raw
sweeps: «щось забагато розмови! навіщо аналіз затримок, як там ціла математика на наступних кроках, а
базу перевірили функціями».

**Due when:** `phase_0_baseline.md`'s post-capture step is next touched.

What happened: `capture-check --session` ran and answered — 8 sweeps usable, 8 RTA unchecked, levels,
arrivals, no `ctl1`/`ctl3` so the session drift is unknown. That is the verdict, and it came from the
functions. The session then added a prose reading ON TOP of it: right-side mids and tweeters arriving
~1.2 ms later, converted to ~41 cm and called plausible for a left-hand-drive driver's seat; a warning
that the midbasses differ by only 0.2 ms (~7 cm) with its own confidence disclaimer about the broad
impulse peak; and a note that this is «a candidate for cross-check in Phase 1».

**Why that last line is the tell.** It is a candidate for Phase 1 because Phase 1 is where the reading
belongs — `predict --align` and `arrival_triangulate` do it through a window, with the trust gate, the
alias rules and the ILL-POSED verdict said out loud. A prose reading at Phase 0 has none of those
guards, which is why the session had to hedge it. A hedged number in the dialogue is worse than no
number: the Arbiter now carries a half-conclusion into a phase that would have produced a whole one.

**Seen twice, so it is structural.** The same midbass reading — «the two midbass drivers reach the mic
only 0.2 ms apart … I'll cross-check this before using it» — came back in a FRESH session after the
Arbiter cleared the chat at the phase boundary. A habit that survives a clear is not a session's whim:
it is coming from the method's own text or from what the tools hand back.

**The shape:** after the check, the session says WHAT THE CHECK SAID — how many captures are usable,
what is flagged, what could not be checked and why, and the drift record — and stops. The arrivals are
in the round; interpreting them is Phase 1's work, by the tools built for it. Same house rule as the
hub's «відмова механізму не переказується», in the other direction: a function's verdict is not
re-derived in prose.

---

## S-039 · A capture recorded under a mistyped title cannot be removed from the round

**Status**: done 2026-09-20 · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (the S-039 block: the wrong row stays, stops counting, and the corrected title is recorded) · `capture-supersede <wrong> <right> [reason]` — found 2026-09-19, from the same report: a ghost `r-R_1 (se)` — a typo
that was fixed in REW, while the round kept the original.

**Due when:** the next round takes a capture whose title is wrong.

`state/process.py` has `record_capture` and `skip_capture`, and nothing that drops or renames a
capture already taken. The plan's steps solved the same problem years-equivalent ago and solved it
well — `supersede` keeps a step in the plan, dimmed, never removed (SCR-004), so «we tried this twice»
survives. A round's captures have no such move, so the only states are «taken» and «never mentioned»,
and a typo becomes permanent evidence of a measurement that does not exist.

**The shape:** the same one the plan already uses — the mistyped capture stays in the round, marked
superseded, naming the title it was corrected to. Not deletion: a round that quietly loses a row is a
round nobody can audit.

---

## S-040 · The report says «сію v_001», and the Arbiter had to ask what that means

**Status**: done 2026-09-20 · W-1 package A · `grep -n "1a. The words a report uses" skills/autosound-tuning/references/core/naming-and-structure.md` — found 2026-09-19, his question, mid-wave: «а що означає "сію" ось тут
"Записую ручки на раунд і рішення, потім сію `v_001`"? і що таке v_ серія?».

**Due when:** the reports are next read for language.

The word is the method's own English carried across untranslated: `phase_-1_intake.md` §153 says «the
first ledger snapshot — **seed** it with every tier the DSP profile declares», and the session rendered
`seed` as «сію». It is not wrong; it is a metaphor the reader does not share, and it cost a stop in the
middle of a wave to unpack. `v_NNN` got the same treatment — used as if it were common ground.

**The Arbiter's own wording, 19.09:** «тобто "записую в ДСП", конфігурація v_001». Two things to keep
straight when it is adopted. The DIRECTION: nothing is written INTO the processor by the method — the
person types the settings in PC-Tool and the ledger records what stands there — so the phrase is
«записую, що зараз у ДСП: конфігурація `v_001`». And the COLLISION: «конфігурація» already means
something else in Phase 1, where a whole configuration is a candidate set of crossovers and delays the
engine searches as one (skill `#38`). Either `v_NNN` takes «конфігурація» and Phase 1 says «варіант»,
or `v_NNN` is «стан ДСП» and the Phase-1 word stays. His call; one word cannot carry both in one report.

**The shape:** a report names the thing, not the metaphor — «записую перший знімок реєстру (`v_001`)» —
and the first time a project's report mentions the ledger, it says in one clause what it is: the full
DSP state banked as an immutable version, not the measurement `_N`. Once per project, not once per
message.

---

## S-041 · Phase −1 walked end to end is hard work, and the dialogue is most of the weight

**Status**: done 2026-09-20 · W-1 package A · closes with the four it covers — `grep -n "A step reply is THREE things" skills/autosound-tuning/SKILL.md` — found 2026-09-19, the Arbiter, having gone through the whole of Phase −1
himself: «я пройшов фазу −1 і це, я тобі скажу, ГЕМОР!!! дуже складно». Two things settled by him in
the same breath — the intake gets simplified, that part is not a question; and the DIALOGUE gets cut,
because the explanations in it are not the user's business. The session transcript follows and becomes
this item's evidence.

**Due when:** the transcript arrives. Nothing is designed before it: the point of reading it is to see
WHERE the weight actually sits, not to guess.

This is the umbrella over four findings already in this wave, and they are all the same complaint seen
from different sides: the form that would replace the chat (S-033) and the eight faults in its first
page (S-037); the arrivals the session analysed at the reader's expense after the raw capture (S-038);
and the method's own English spoken untranslated, which stopped him mid-wave (S-040). Read together
they say the phase asks a person to carry the method's internals — its vocabulary, its capability
interview, its reasoning — while the only thing he owes it is the facts about his car.

---

## S-042 · Channel ids were minted in a notation the method does not have, and the parser does not refuse it

**Status**: done 2026-09-22 · W-2 package A · `python3 skills/autosound-tuning/rew_tool/naming.py . parse "w_L_1 (sw)"` → refused, naming `w-L`; `python3 skills/autosound-tuning/rew_tool/project.py . selftest` (the S-042 block: `fix-ids` plans, holds an id the ledger keys rows by, and writes only on `--apply`); `contract.py check car/passat-b8-2026 --no-rew` lists the six ids with the command to offer. Found on the way: the Passat's six ids are ALSO in `previous_names`, so a rename stands behind them; they are flagged for the notation all the same · was: open 2026-09-19 · **W-2 package A** (`docs/PLAN-W-2.md`) · the Arbiter at the W-2 review: «для мене правильна назва через "-" давай кругом зробимо так» — the hyphen is the notation everywhere; the Passat's six ids and its other live names go to the car role as hub `#196` (SKL-050) · and a session that meets such ids asks and offers to fix them in the session (the Arbiter: «запитати користувача і запропонувати привести все до ладу прямо в сесії»): the list first, then `project.py <project> fix-ids --apply` on his OK · · W-1 collection · the Arbiter, after the gate refused on his machine:
«подивись нотацію і пропонуй назви в нотації (здається так і було) і перевір розбор назв, щоб там була
та сама нотація». The session that hit it described two resolvers reading identity from different
places; measured here, it is narrower and worse.

**Due when:** the naming grammar or `channel_id` is next touched.

**What is on disk** (`car/passat-b8-2026`, read 2026-09-19): the channel codes are the documented
notation — `sw`, `w-L/R`, `m-L/R`, `tw-L/R`, `r-L/R`, `c` — while `channels[].id` carries `w_L`, `m_L`,
`tw_L` … for six of them and is **absent** for `sw` and `c`; the ledger keys its rows by the CODE
(`state/FULL/v_001.json`: `c`, `m-L`, `m-R`, `r-L`, `r-R`, `sw`, `tw-L`, `tw-R`, `w-L`, `w-R`). So
`channel_id()` answers `w_L` where the ledger holds `w-L`, and nothing renamed anything.

That contradicts the id's own contract (`project.py channel_id`): the id **defaults to today's code**
precisely so that a project which renames nothing cannot tell the difference, and the two diverge only
after a rename. Here they diverge with no rename, because somebody minted ids in `snake_case`. An id in
another notation is a second name for the same channel — which is the thing the id was introduced to
abolish.

**And the parser does not hold the line:** `naming.py parse "w_L_1 (sw)"` returns
`{"code": "w_L", "code_current": "w_L", "version": "1"}` — no refusal, and the code it reports exists in
no glossary. `_` is the series separator, so a code containing one is split on the LAST underscore and
whatever precedes it becomes a channel name. The grammar's prose home says codes look like `w-L`
(`naming-and-structure.md` §3); the code has no such rule.

**Two levels, and the Arbiter separated them 19.09:** «це назва проекту і не має відношення до назв
кривих». The CURVE names are REW titles (`w-L_1 (sw)`) — that is where the grammar and the parser live.
The names INSIDE the project — a channel's `id`, the project folder — are project data and do not reach
a title. This item mixed them; below, the parser half is the curves' and the id half is the project's,
and they are fixed in different places.

**The notation, proposed as he asked:**

- A channel is written the same everywhere a person or a file sees it: `sw`, `w-L/R`, `m-L/R`,
  `tw-L/R`, `r-L/R`, `c` — plus `sw-f`/`sw-r` and `c-H`/`c-L` where the car has them. A hyphen carries
  the side or the variant; an underscore never appears inside a code.
- `_` is reserved for the series (`_49`) and appears in a title only there.
- `id` equals the code at birth and never changes; after a rename the CODE moves and the id stays —
  in the same notation it was born in.
- `parse` refuses a code with `_` in it, and resolves the code against the glossary and
  `previous_names` instead of returning whatever sat before the last underscore.
- The six ids already on disk in the other notation are data, not code: correcting them is the
  Arbiter's call, and the check that would have caught them is `id` ∈ {code} ∪ `previous_names`.

---

## S-043 · Phase 0 asked for a whole-system sum, which its own capture plan never listed — FIXED

**Status**: done 2026-09-19 · W-1 collection · the Arbiter, reading the session's Phase-0 plan: step
0.5 («Сума `ALL_1` / `ALL+C_1`») «чомусь потребує п.0.5, хоч це абсурд зараз міряти будь-які суми —
виправ в скілі».

He is right twice over. **Nothing is aligned at Phase 0** — no delays, no tuned crossovers — so `ALL_1`
measures the unaligned system and answers a question nobody asked. And on this car it could not be
taken at all: the protective high-passes sit below 1.1 × Fs, so the pre-sweep safety gate refuses any
new sweep through the mids and tweeters. The demand also contradicted the method's own capture plan,
which lists Phase 0 as solos and the whole-system captures at the verify pass
(`naming-and-structure.md` §3).

**Fixed, not just recorded** (his instruction): `phase_0_baseline.md`'s centre bullet now captures the
centre like any other channel and says plainly that the with/without-centre SUM is not a Phase-0
capture, pointing at `ALL_final` / `ALL+C_final` where an aligned state exists to check the prediction
against; and `naming-and-structure.md` §3's Phase-3 row now names `ALL+C_final (rta)` beside
`ALL_final`, so the two documents say one thing.

---

## S-044 · A phase boundary has no cleanup procedure, and the session cannot clear itself

**Status**: done 2026-09-20 · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (the S-044 block: it refuses over an open round and a todo step, then prints the resume line) · `process.py <project>/process handoff` — found 2026-09-19, the Arbiter asked the session what to do about clearing
after Phase −1 and there is no such procedure — «раніше ми обговорювали, що добре кожну фазу починати з
чистої сесії — що можемо зробити?».

**Due when:** the next phase boundary. It is a mechanism question, not a prose one.

What exists today: the session can neither restart itself nor `/clear` — it said so and improvised the
rest well (it recorded the phase, named what is on disk, told him which REW session to keep open and
what to say afterwards). TCC keys its sessions BY PHASE, so the next launch in a new phase already
opens a fresh one. What is missing is the half that makes clearing safe: nothing CHECKS that everything
the next session needs is on disk before the chat is thrown away.

**The shape: a handoff that refuses.** `process.py <project>/process handoff` verifies, and prints one
resume line when it passes: the phase is recorded; every plan step of the closing phase is done,
skipped with a reason, or superseded; no capture round is left open; the ledger HEAD exists for the
active preset; the ▶️ CONTINUE block and the phase's decisions are written. Refuse — naming what is
missing — and the session keeps working instead of the Arbiter losing a chat that held the only copy.
The line it prints is what he says next («продовжуй»), plus what must stay open (the REW session with
the round's captures), so the instruction is not improvised twice.

TCC's half is one offer at the boundary — «почати фазу з чистої сесії» — and it already has the
session-per-phase key it needs; it rides as a ticket once the command exists.

---

## S-045 · After `/clear` the session came back in English: the language has no machine home

**Status**: done 2026-09-20 · W-1 package B · `python3 rew_tool/project.py <project> language` (exit 3 = unanswered) · `python3 rew_tool/contract.py check <project>` prints it above the file table · selftests in `project.py` and `contract.py` — found 2026-09-19, the Arbiter, right after clearing by hand at the phase
boundary: «після очистки мова переключилась на англійську».

**Due when:** immediately after S-044's handoff — clearing is the moment this bites, and the two are
one story.

Measured: `intake.field("project.language")` carries `writes: None` and `lands: "a recorded decision
(-1.1) + every project file"`, and `car/passat-b8-2026/project.json` has no `language` key at all. So a
fresh session has nowhere to READ it: the conversation that settled it is gone, the recorded decision is
free text that nothing in the start sequence goes looking for, and `happy-paths.md` §1 and SKILL.md's
pre-session — the two places that say what to reconcile before speaking — do not mention the language.
The only remaining source is the front-end's own report (`get_tcc_state` carries `language`), and it did
not reach this session.

**Corrected the same day, and it moves the root.** The next session's own report said: «This session
was started with English as the project language, but TCC's record says Ukrainian (your decision #1).
You may want to align that in TCC.» So the front-end's record WAS there, the session READ it, NAMED the
mismatch — and answered in English anyway, then advised him to go fix it in the app. Storage is half the
fault; the other half is that nothing makes a session act on what it just read about the person it is
talking to. A read value that changes nothing is not a setting, it is trivia.

**Why the damage is disproportionate to the fix:** the first reply is already in the wrong language, so
the person's first act after a clean start is to correct the machine about himself.

**The shape:** `project.json` carries the language, `intake.save` writes it like any other confirmed
answer, and the pre-session reconcile reads it BEFORE the first reply — a front-end's report still wins
when it is there, because the app is where the person actually set it. Two fields, not one, if his
S-037 point 2 stands: the AI's language and the person's can differ.

---

## S-046 · The reply reports everything the session checked, and the reader has to find the one line that is for him

**Status**: done 2026-09-20 · W-1 package A · `grep -n "A step reply is THREE things" skills/autosound-tuning/SKILL.md` — found 2026-09-19, the Arbiter, handing over a whole session reply: «ось
приклад зайвої інформації». It is the first message after a clean start, and the exhibit is kept below
because the item is about proportion, which a paraphrase destroys.

**Due when:** the reporting rule is next written — with S-038 and S-040, which are the same failure in
smaller pieces.

**What the reader owed**, on his own reading: he is at step 0.6, it is desk work, it needs no new
measurements — start it or not. Three lines.

**What arrived:** the method version matching on both sides · the project-file check being clean · the
only saved DSP state and the fact that nothing was agreed-and-unentered · REW being open with all eight
solos · the full list of the four still-open steps · why Phase 1 will not open · a preview dump of 44
proposed flaw rows with per-channel counts and three caveats about them, before any of it was asked for
· the midbass arrival reading again (S-038) · a four-row table of protective minima for a sweep that is
blocked anyway · three sub-points on why that sweep cannot be verified · two «small things in the
files» · and finally the question.

**The rule, in his own correction (19.09): A CHECK THAT PASSED COSTS ONE WORD — «Зроблено».** Not
silence: he wants to see that the checks ran, and he does not want a paragraph each. So the whole
reconcile is one line — the checks, done — and a check that FAILED is the only one that gets sentences,
and gets them in the useful form: **what to do about it, or the options to choose from, with the one I
recommend named first and why** (his standing rule for menus). The draft below said silence; his version
is better, because a session that says nothing about its checks is indistinguishable from one that
skipped them.

**What that replaces:** The version match,
the clean project file, the open REW session, the ledger HEAD — four sentences in the exhibit, one word
between them under the rule. Same for a tool preview nobody asked for: `flaw_map --rew 1` was run to see, not to
report, and 44 rows with counts per channel is a working note, not an answer.

**The shape:** a step reply is three things — where we are (one line, the checks folded into it as
«зроблено»), what is next and what it needs (one line), and the question that actually needs him. A
failed check replaces the second line: what it blocks, and what to do — or the options, recommendation
first. Everything else — the inventory, the caveats, the previews, the reasoning — is available on
request and lives in the files it came from. Same family as the hub's rule that a mechanism's refusal is
not retold: here it is the mechanism's SUCCESS that is not retold.

---

## S-047 · The flaw map writes «the question was not asked» on every row, and has no way to ask it

**Status**: done 2026-09-20 · W-1 package D · `python3 skills/autosound-tuning/rew_tool/flaw_map.py --selftest` (the request) · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (the phase gate) — found 2026-09-19, the Arbiter: «чому скіл сам не запитав про такий
замір?» — after offering, unprompted, the nine-position sweep set he already had on disk
(`9points-mes.mdat`, 63 sweeps `<ch> p1…p9_49 (sw)`).

**Due when:** the flaw map is next run on a project with no ellipsoid.

The session's own account is honest and incomplete: it says the method tells it to ask the owner for
the measurement that settles a hypothesis — the first example named there being a set of positions —
and that it substituted the moving-mic RTA because that was already on disk, then wrote 43 rows marked
«stays put — assumed». True, and it is the second time this wave that a rule living only in prose did
not fire (S-038, S-046 are the same shape).

**What makes this one sharp:** the TOOL already knows. `flaw_map.py` says it in its own words —
«absence of positions does not mean "stays"; it means the question was not asked» — and stamps every
such row `no positions measured -- staying is ASSUMED, not shown`, `status: hypothesis`. So the missing
question is computed, written 43 times, and carried nowhere. Meanwhile the reader for that data exists
(`ellipsoid.py`), and the way to express the request exists too: when he finally asked, the session
opened `cap_006` with 63 expected titles in the grammar, correctly, in one move.

**The shape:** a run that produced ASSUMED rows ends with the request, not with the rows — the channels
affected, the titles that would settle them (`<ch> p1…p9_<N> (sw)`), and the offer to open the round
(`capture-start`). The phase does not close while assumed rows exist and no request is on record. And
one sentence earlier in the phase — «чи є у вас заміри позицій?» — would have found this file before 43
hypotheses were written from a substitute.

---

## S-048 · Another project's series number walks into this one, and nothing says it is foreign

**Status**: done 2026-09-20 · W-1 package C · `python3 skills/autosound-tuning/rew_tool/state/process.py selftest` (a foreign series refused until its origin is on record) — found 2026-09-19, the Arbiter, on the nine-position file the session was
about to take in: «а ще 49 сесія це ж з попереднього проекту — запиши що це треба правити».

**Due when:** measurements are next brought into a project from outside it.

The session saw it and said it — «це серія `_49` зі старого проєкту, не червнева `_1`, на якій стоїть
карта» — and then opened round `cap_006` **as series 49**, with 63 expected titles `<ch> p1…p9_49 (sw)`,
which writes another project's numbering into this project's record as if it were its own.

`_N` is project-scoped in fact and nowhere in writing: `naming-and-structure.md` §3 defines `_N` as the
series number and spends a paragraph separating it from the ledger's `v_NNN`, but never says the number
belongs to ONE project. Two projects both have a `_49` and they mean different DSP states on different
days. Joining a foreign `_49` to a flaw map built on this project's `_1` is the same class as S-024's
imported `fs_hz`: data from another build arriving with nothing on it that says so.

**The shape:** captures that come from outside the project are recorded with their ORIGIN — the project
they were taken in and the series they were `_N` of — and this project gives them its own series for
anything it will join. A round refuses a series number that is not this project's unless that origin is
on record; `naming.py` says `_N` is scoped to the project in the same breath as it says it is not
`v_NNN`. The acoustic question the session asked — was anything changed in the install between the two
dates — stays a question for the Arbiter; this one is mechanical and should never have reached him.

---

## S-049 · No desk engine on the test MacBook, and nothing said so until Phase 1.3

**Status**: done 2026-09-23 · W-2 package C · the second half: `install.sh` and `install.ps1` write `install-receipt.json` (which installer, its sha256, the method tag, the time, the platform, what it did about the engine), and `doctor` reads it back in one line or says there is none (`autosound_ai.py selftest`, the S-049 block) · was: open 2026-09-20 · **W-2 package C** (`docs/PLAN-W-2.md`) · · W-1 package D · `python3 skills/autosound-tuning/rew_tool/resonalyze_engine.py --selftest` (engine_status builds nothing) — FIRST HALF only; the installer receipt stays W-2, and this item stays open for it — found 2026-09-19, the Arbiter: «ось що бачу на MacBook Pro — немає
рушия!». The session had to stop at step 1.3 (crossover variants) and ask him to install one, mid-tune.

**Due when:** the version installed there is known — that is the one fact this item is missing.

Measured here: `v3.0.58`'s `install.sh` already carries the engine logic (`WANT_ENGINE`, `auto` =
fetch where the machine has no .NET SDK to build from), and the release carries the right asset —
`resonalyze-engine-b0ce9fb-osx-arm64.zip` with `SHA256SUMS`. `v3.0.57`'s installer has none of it. The
session reported that machine has neither a prebuilt engine nor .NET, which under `auto` is exactly the
case that fetches. So either the install there predates 18.09, or the fetch did not run — and either
way it was silent.

**The part that is a fault regardless of the root:** `install.sh`'s own comment says the reason for
fetching is that a person «would otherwise discover that in the middle of a tune». He discovered it in
the middle of a tune. A guarantee whose failure is only visible at the moment it was meant to prevent
is not a guarantee: the engine's presence belongs in `doctor`/`selftest`, named on a machine BEFORE a
project opens, and a fetch that fails during install has to be loud rather than left for Phase 1 to
find.

**Answered at the machine, 2026-09-20.** `deployment.py` there: method `3.0.58` (`66f6bdf`), both copies
in step. The engine is present NOW — `~/.local/share/autosound/engines/resonalyze/b0ce9fb/osx-arm64` —
because the SESSION offered to install it mid-tune and he agreed, not because the installer did it.
`dotnet --version`: absent. And the installer «не казав нічого» about the engine.

That settles the root: `v3.0.58`'s installer speaks in EVERY branch of its engine step — «the .NET SDK is
here», «~30 MB for <tag>, checked against the release's SHA256SUMS», or a warning — while `v3.0.57`'s has
no engine step at all. Silence on a machine with no .NET means the install.sh that RAN was older than the
feature: the `curl` URL pins the installer, so an old bookmark installs old logic while the skill itself
updates to the newest tag. **The fetch is not broken.**

**Two real defects remain, and they split across waves:**

1. **The method never checks the engine itself** — `doctor`/`selftest` say nothing about it, so a machine
   that installed before the feature stays quiet until Phase 1.3 asks for a crossover search. One line in
   the doctor: present or absent, the pin, the platform, and how to get it. **Taken into W-1** (his
   decision 2026-09-20) — it is the line that would have replaced this whole exchange.
2. **The installer leaves no receipt** — nothing on the machine says which `install.sh` ran or what it did
   about the engine, which is why answering this took four exchanges instead of one command. **W-2.**

---

## S-050 · W-1: collection is closed — what the review has to decide

**Status**: done 2026-09-20 · the review happened, the scope was settled at four packages, and the wave shipped — `git show v3.0.59 --stat`. The eleven items it did NOT take stay open in this file and are W-2's collection (the Arbiter, 2026-09-20: he will not test until they land, and the intake form S-033/S-037 is the one thing that may wait beyond them, as its own session). Found 2026-09-19 · the Arbiter closed the wave's first step with «на сьогодні все, збір
закінчено». Written as the to-do for later, and nothing was started after his word.

**Due when:** he opens the review (WAVES.md §1 step 2).

**What is in the pool:** S-024 … S-049 — twenty-six items, one of them already done (S-043, the
whole-system sum removed from Phase 0 at his instruction). On the bus: hub `#185` (what a car package
may carry, per class, his decisions of 19.09) and `#186` (four things nobody has decided), plus a
comment on `#185` carrying the import's name-store half. In the skill's own repo: `#47` from the test
session, and `#38` untouched.

**What the review owes, in the order the items force:**

1. **The milestone.** None exists in either repo and none was opened here on purpose: `W-1` is read,
   not agreed (`WAVES.md` §1), and its five lines need the decisions this review makes (hub `#180`).
2. **The reporting rule** — S-046 with S-038, S-040, S-041 under it. It is the one change that touches
   every session on every car, and it is cheap: a passed check costs one word.
3. **The intake**, which he settled twice over: simplified (S-041) and served as a form (S-033), with
   the eight points of his first reading (S-037) and the two that are not about the form at all — the
   reviewer channel and the project directory belong to project creation, and the DSP capability block
   should never be asked for a processor the library already describes.
4. **Provenance**, the shape shared by S-024, S-036, S-042, S-045 and S-048: an imported Fs, a bulk
   `OFF`, a minted id, the language, a foreign `_N` — five facts whose ORIGIN is not written, each read
   later as somebody's word.
5. **The mechanisms that carry a rule instead of prose** — S-047 (the flaw map cannot ask for what it
   needs), S-044 (a handoff that refuses), S-034/S-035 (the feedback rail), S-039 (supersede a capture).
6. **S-049 needs two lines from him first** (the version on that MacBook, what the installer said);
   until then it cannot be split into «an old install» and «the fetch is broken».

**Not for this wave unless he says so:** the branch `w1` carries the form prototype and the
whole pool. It has no PR: what ships in W-1 is the review's call, not the branch's.

## S-051 · A driver's mount and aim, as the method's own model — an idea, not a question yet

**Status**: dropped 2026-09-22 · the Arbiter: «варіанти списком скасували» — the mount and the aim are not lists to choose from. The intake's free text is the model (`channels[].install`, `hardware.description`), and the session reads it where an aim changes the reading (W-2 A.7), so no work turns this idea into a feature · was: deferred 2026-09-22 · W-2 review, the Arbiter: «що не включемо — то зрозуміти причину і відкласти» · an idea — nothing computes from mount or aim; comes back when a tool starts using them · the free text IS read: W-2 package A.7 has the session read `channels[].install` / `hardware.description` where an aim changes the reading (the Arbiter's example: «направлено на водія в вухо») · was: idea 2026-09-22 · the Arbiter, reviewing the intake form: «що таке "Підніжка"?», and a list
of what real installs have. Not on the form: nothing in the method computes from a mount or an aim
today, and his rule is not to ask what we cannot compute («все це в інше, як ідея»). The intake keeps
`channel_map.position` and `channel_map.enclosure` in its data (`place="memo"`); the person describes
them in «Інше обладнання»'s free text.

**His list, as he gave it.** Where: the kick zone (low, by the pedals), behind the pedals (seen on
Mercedes), the C-pillar, and the ones the enum already has (door, A-pillar, dash, deck, rear shelf,
under the seat, trunk). **Where it points, separately**: at the driver, the middle of the cabin, the
windshield, into the cabin, towards the trunk lid, into the trunk, other.

**Due when:** a tool starts using mount or aim, e.g. to predict path length and reflections from the
geometry, or to weight a driver's off-axis response in the junction verdict. Then the two lists become
two questions, where and aim, and not before.

## S-052 · Intake review of 2026-09-22: where it stopped

**Status**: done 2026-09-22 · W-2 package A · item 1 answered and written: `grep -n "Whatever is still empty is asked in Phase 0" skills/autosound-tuning/references/phases/phase_-1_intake.md` and `grep -n "If it is empty, ask after the baseline" skills/autosound-tuning/references/phases/phase_0_baseline.md`; items 2–5 went into the W-2 composition (`docs/PLAN-W-2.md`) · was: open 2026-09-22 · **W-2 package A** (`docs/PLAN-W-2.md`) · the W-2 review of the same day took items 2–4 into the wave and closed `#47`/`#49`; item 1 answered the same day (below); what keeps this open is package A's prose for it · eight rounds with the Arbiter on the intake form, all on branch
`wave-2026-09-20` (`b882676` … `1075c65`), decisions in `docs/DESIGN-2026-09-22-intake-simplified.md`.
The branch has no PR; what ships is the next review's call.

Left for later:
1. **Answered at the W-2 review, 2026-09-22:** «ми в форму інтейка це вже додали. хай там і буде. але
   якщо не задано, то так запитати». The curve and the goal/taste questions stay on the form, and Phase 0
   asks, after the baseline, whatever is still empty (`docs/PLAN-W-2.md` A.2).
2. **TCC's half:** hub `#194` (SKL-049, how to start and stop the form) and `#193` (SKL-048, the
   seat chosen in the copy dialog).
3. **Sessions review:** skill `#58` (the Antigravity session vs the Opus one, a two-tier plan P1–P12).
4. **Pool:** `#47` and `#49` are unpinned from the closed W-1 milestone and wait for the next wave's
   composition. `#48` is closed with evidence (v3.0.59).
5. **Reviewer channel on this Mac:** the Gemini API key is invalid (HTTP 400), so the advisor ran through
   `agy` with `AUTOSOUND_ALLOW_NESTED_CLI=1`. A valid key, or a pinned
   `AUTOSOUND_CRITIC_MODEL`, removes that detour.

## S-053 · Versions are numbered once per project, and a preset is the slot a version is fixed in

**Status**: done 2026-09-22 · W-2 package R · `python3 skills/autosound-tuning/rew_tool/state/state.py selftest` (the per-project line, `migrate-line` plan → a stopped move resumed → `--apply`, the active slot keeping its numbers, a half-moved root refused both ways, `variant new/switch` copying nothing); tried on a copy of the Passat's `state/` (SQ `v_001…v_063` kept, FULL → `v_064…v_070`, content identical); the reader contract and the build are on hub `#195` · was: open 2026-09-22 · **W-2 package R** (`docs/PLAN-W-2.md`) · hub `#195` (TCC-025) asks for the same thing, and tcc needs it in this wave; the reader contract goes on `#195` first · written down at the W-2 review:
the item had no home in this file. It lived only in `docs/PLAN-W-1.md` §A.3 as "W-2, not this wave",
and tcc left per-project version numbering out of its own W-2 because this migration does not exist
(tcc `docs/PLAN-W-2.md`, *Not included*).

**Due when:** W-2, package R. It goes with skill `#58` P2 (variants inside the ledger, no project-local
switch scripts) and P1 (a banked version is immutable).

**The model, the Arbiter's (settled 2026-09-20):** a version `v_NNN` is the full set in the processor,
numbered once per PROJECT. A preset is the DSP slot a version is FIXED in (`01` before the competition,
`02` the test one). A slot holds one version at a time, and several versions pass through it while
testing.

**What the files do instead:** `state/<preset>/v_NNN.json` is a separate line per slot, so two slots
both hold a `v_001`, and there is no «put this version in that slot» move. The passat's own registry
note says the relationship in prose it cannot verify («FULL — копія SQ … синхронізація після v11.0
не підтверджена»). Until this lands a report names the version with its slot (`SQ v_007`,
`docs/PLAN-W-1.md` §A.3).

**Done when:** a project has one version line, a preset records which version it holds and since when,
an existing project migrates with nothing lost (the old per-slot files kept as history), and
`contract.py check` reads the new shape.


## S-055 · The min-phase verdict meets real data, and decides the dips below Schroeder

**Status**: deferred 2026-09-23 · returns with the next ellipsoid round in the car (w-L and m-R, 6 positions + 3 centre returns); the Arbiter at the W-3 review: defer, fewest trips before fine tuning · was: open 2026-09-23
`docs/RESEARCH-2026-09-23-min-phase-verdict.md` §5 and decision 39 in `docs/W-2-DECISIONS.md`.

The criterion is settled from the sources and built (`eq_gate.min_phase_verdict`, `min_phase_across`).
Two things wait for measurements, and neither is a question for the Arbiter:

1. **The check.** For w-L and m-R, the 9 sweeps of one ellipsoid round, an `-EP` of each read at
   `smoothing=None`. Run the verdict at the w-L 90–127 Hz peak (expected MIN), the w-L ~150 Hz dip
   (the car record says NON, a research note says EQ-able) and the m-R ~645–662 Hz SBIR (expected NON),
   at ±1/6 and ±0.5 oct, with the channel delay. Record the residual per take, the floor and the verdict.
   This shows whether the 10° floor ever binds, whether ±0.5 misreads the peak, and settles 150 Hz.
2. **Then `flaw_map`'s dips below Schroeder.** `flaw_map.py` writes every one as `cabin_null / no_boost`.
   `diagnostic-techniques.md` §13 and `phase_2_eq.md:55` say a dip there can be a legitimate target.
   The verdict is the evidence that decides it: MIN on 2 of 3 returns is a boost candidate within the
   +6 dB ceiling, and NON stays `cabin_null`. Wired after item 1, since that item is what shows the
   verdict holds on this cabin.

## S-056 · The junction level step read over the SHARED band

**Status**: done 2026-10-01 · issue #69 closed with `W-3 · v3.0.62`, released in `v3.0.62` · was: open 2026-09-23 · **W-3 · v3.0.62**, issue #69 (composition agreed with the Arbiter, 2026-09-23)
accepted by the Arbiter with this as the follow-up.

W-2 prints each junction's level step as the two blocks' OWN-band levels plus their gains, lower minus
upper (`resonalyze_engine.level_steps`, from the engine's `bandLevelDb`). #50 asked for the difference
over the band the two SHARE. On a sloped plateau the own-band number is an approximation. The shared-band
reading needs a new engine field (the level of each member over the overlap, both sides) and new goldens,
which is a rebuilt engine, not a patch.

## S-057 · A five-line verdict block for every tool's output

**Status**: done 2026-10-01 · issue #70 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #70 (back on the milestone at the W-4 collection) · was: off W-3 by the Arbiter, 2026-09-26
accepted by the Arbiter with this as the follow-up.

#57 P5 asked for compact output. W-2 made it where the issue measured it: `predict`'s notes collapse by text,
at most five show unless `--verbose`, and the missing-title error names the count and the three nearest titles.
The rest is a shape for every tool: a verdict block of at most five lines first, then the detail on request.
That is a redesign of every tool's output, not a patch.

## S-061 · #24 built on the wave: translations level in every language; what is left for W-3

**Status**: done 2026-09-26 · #24 released in v3.0.62 · was: open 2026-09-23 · the session stopped on «добраніч» · #24 built with the Arbiter's OK (label `ok`), waits for the W-3 release · `git -C skill log --oneline a1574b1^..f94ad14` on `wave-2026-09-23`

Done: the de/pl listening references and `listening.py coverage` (a1574b1); README uk/de/pl (bc24729); FAQ in all
four languages after a review round with him (1b50122, 6291ca7, f94ad14). `i18n-check` has no declared lag left.
All translations went through the Advisor (`ask`, `gemini-3.8-flash-high`).

Open ends:
- TCC's English guides are linked from the FAQ and the READMEs at `autosound-tcc/blob/main/docs/guide/…`; they
  resolve once TCC's `wave-0.1.44` reaches main. The guide's placement is hub #202 (SKL-053, to:tcc).
- Findings for the pool, not built (the first one is #71 on W-3): `gemini-3.1-pro-high` is refused by `agy` in this region ("not supported in
  the selected location"), while README and FAQ name Gemini Pro (High) as TCC's reviewer pick; and
  `tcc/README.md` links `FAQ.md#subscription-options-quotas--budgets-as-of-july-2026`, a heading that no longer exists.
- #60, #61, #64 on the milestone are still without the assessment (class · model · risk · complexity). Assessed 2026-09-24.

Next: the W-3 collection with him (S-060); #24 closes with the release.

## S-062 · autosound_ai.py's progress lines read as red mojibake in PowerShell 5

**Status**: done 2026-10-01 · issue #90 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #90 (collection) · a finding from the Arbiter's #60 run on the Windows VM

With `python scripts\autosound_ai.py ask … 2>&1 | Tee-Object …` in PowerShell 5 the script's progress lines (`>> Виклик
локального CLI …`, written to stderr in Ukrainian) come out as `╨Æ╨╕╨║╨╗╨╕╨║ …` in red, wrapped in a
`NativeCommandError`; the answer itself (stdout) is clean. Two causes, neither the channel's: PowerShell 5 turns a native
program's stderr into an error record under `2>&1`, and the VM's console code page is not UTF-8. The Arbiter: «а чому
крякозяблами і я це бачу в червоному кольорі». What to decide: whether the script should print its progress in a form
PowerShell 5 shows plainly (ASCII progress lines, or stdout for progress when stderr is not a terminal), or the FAQ's
Windows section says `chcp 65001` / PowerShell 7. `console.install()` (issue #21) already keeps cp1252 from raising;
this is the look, not a crash.

## S-063 · omp as a reviewer transport (hub #216, TCC-034)

**Status**: done 2026-09-27 · **v3.0.63** (`680c078`, PR #88 merged by `--ff-only`, tag pushed) · `python3 skills/autosound-tuning/scripts/autosound_ai.py selftest` · hub #216 closed with the tag · live on the Windows VM after TCC's update: `ask` through omp with `anthropic/claude-sonnet-5` → `pong`, `REVIEW_ROUTE: omp`, `EXIT=0` (findings S-065, S-066) · was: open 2026-09-27, in the pool for the next wave, then built as a tag of its own on the Arbiter's word («давай робити окремим тегом»), issue #87

The Arbiter's rule: a reviewer picked as «OMP · <model>» goes through `omp` only, with omp's credentials, and a
refusal is omp's refusal — no fallback to a key or another CLI. Today `autosound_ai.py` has no omp route: TCC sent
the bare name, `provider_for` mapped it to Google, and `gemini-3.1-pro` came back 404 from the API. Asks: the omp
route (`AUTOSOUND_CRITIC_BIN=omp` or `--via omp`), `REVIEW_ROUTE: omp` and `[ask: <selector>]` on the answer, the tag
to tcc.

**Assessment:** Class feature · Model opus · Risk medium — the branch sits in the dispatch every review passes
through, and an omp selector (`google-antigravity/gemini-…`) is read as Google today, so the omp branch must come
before the API rung or the call goes to a key silently · Complexity medium — ~100–150 lines with selftest cases.

**Checked live on the Windows VM, 2026-09-27 (omp is installed there):**
- `omp -p --no-session --no-tools` reads the prompt from **stdin**: a 20 000-character prompt piped in PowerShell
  answered `pong`, `EXIT=0`. Same shape as `claude -p` and `codex exec -` (#60), no temp file, no 8191 limit.
- omp prints `Working...` beside the answer — the route has to drop that line, or it lands in the review.
- Two refusals in omp's own words, both `EXIT=1`, for the selftest fixtures: `No API key found for anthropic.`
  (`anthropic/claude-haiku-4-5`: the VM's omp is logged in to Antigravity only) and `Cloud Code Assist API error
  (429) … RESOURCE_EXHAUSTED` (`google-antigravity/gemini-3.1-pro-high`).
- The model list for a choice: `omp models` (a table per provider).

## S-064 · A session hand-patched `contract.py` in the installed skill on the Windows VM

**Status**: done 2026-10-01 · issue #91 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #91 (collection) · a finding from the v3.0.63 update on the VM; TCC's half is hub #217 SKL-056

Found when TCC's updater refused to move the VM's skill clone (`~\.claude\skills\.autosound-tuning-src`, still at
`v3.0.61`): «Скіл 3.0.61 — має незакомічені зміни, тому не чіпаю». The one change, `rew_tool/contract.py`
`render_report`, beside CRLF noise:

```diff
         if rew.get("foreign"):
+            if isinstance(rew["foreign"], dict):
                 files = sorted(set(rew["foreign"].values()))
                 lines.append(...)
+            else:
+                lines.append(f"- ⚠ REW: {len(rew['foreign'])} measurement(s) from other series found")
```

So on that machine `rew["foreign"]` reached `render_report` as something without `.values()`, and `contract.py
check` crashed. In this repo `rew_api.foreign_measurements` returns a dict in v3.0.61 and today alike, and `main`
still reads `.values()` unguarded (`contract.py` ~1081). What made it a non-dict is not known: which run, which
project, whether another `rew_api` was on the path. Two things to decide: what reaches `render_report` there, and
whether a session may patch the installed clone at all. A patch there blocks every update, with nothing said but
the updater's one line. The VM's copy is discarded so v3.0.63 can install; this item keeps the diff.

**What a user meets (checked 2026-09-27), and the Arbiter's requirement.** Any edit in the installed clone, made
by a session to get past a crash or by hand, stops updates in both doors, with no way out that does not need git:
- TCC's updater greys «Оновити Скіл» with «має незакомічені зміни, тому не чіпаю» (`tcc: core/updates.py`
  `status --porcelain`). There is no button and no next step.
- `install.sh` / `install.ps1` run `git checkout FETCH_HEAD`. When the patched file changed between the versions,
  git refuses, and the installer says "check the network … nothing was changed", which is the wrong reason. When
  the file did not change, the patch rides along silently into the new version.

The Arbiter: «треба мати можливість це виправити і відправити issue для інфо скілу». So the user needs one step
that (1) keeps the local change as a patch file beside the clone, (2) sends it to the skill as an issue through the
feedback gateway (`rew_tool/gates/side_effect.py`), with the version, the files and the diff, and only after the
user's OK, because it leaves the machine, and (3) resets the clone and updates it. The skill's half is that step
as a command, which TCC and the installers call, plus the installers naming the real reason. TCC's half is a
button in place of the grey one.

## S-065 · After TCC's «Оновити Скіл» the clone sits on the right commit but carries no tag

**Status**: done 2026-10-01 · issue #92 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #92 (collection) · tcc's side; one ticket to tcc with S-068

After TCC updated the VM's clone to v3.0.63, `git -C ~\.claude\skills\.autosound-tuning-src describe --tags` answered
`fatal: No tags can describe '680c078…'`. HEAD is v3.0.63's commit, but no tag landed in `refs/tags`. The installers
met the same thing and fixed it (`install.sh` / `install.ps1` fetch `+refs/tags/<tag>:refs/tags/<tag>`, "A TAG also
lands in refs/tags"); TCC's updater apparently fetches the bare name. It matters wherever a version is read with
`describe` (the doctor, a report, a person checking by hand). Not diagnosed: whether TCC's own version line reads it.

## S-066 · omp's refusal is cut before its reason: the 400 characters go to the source excerpt omp prints

**Status**: done 2026-10-01 · issue #93 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #93 (collection) · a finding from the Arbiter's v3.0.63 check on the Windows VM

`autosound_ai.py ask` through omp, with a model whose provider omp had no login for, printed as omp's refusal:
`743607 | \` + \`Use /login, … 743612 |   throw new Error(\`No API key found for ${this.model.provider}. … error: No API key
found for openai-codex. Use /login, se`. omp (a bun binary) prints the source lines around the throw before the
`error:` line, and `review_through_omp` keeps the first 400 characters of the error, so the reason arrives last and
cut. The advice line (`no_login`) was right. What to decide: take omp's `error:` line and what follows it when it
has one. The same run showed the model as `gpt-5.6-terra`, not the `anthropic/claude-sonnet-5` set in the
environment on that line: a config file overrides the environment (`load_env_file`, by design since S-015), and a
bare name is what TCC's picker wrote before hub #216. `doctor` named it: `AUTOSOUND_CRITIC_MODEL=gpt-5.6-terra`
in `%APPDATA%\autosound\critic-env`, which «переписав однойменну змінну середовища». Its lines came through
`| Select-String` as mojibake (S-062 again).

## S-067 · Next: the next skill wave's collection, on the Arbiter's word

**Status**: done 2026-09-27 · `gh issue list -R ayukhno/autosound-tuning-skill --milestone "W-4 · v3.0.64"` → #70 #71 #89–#94, each with the four assessment lines; nothing built before his `ok`

Where it stands: v3.0.63 (the omp route, hub #216) is released and checked live on the Mac and the Windows VM. No
wave is open in skill; tcc's `W-3 · v0.1.44` is open. For the next skill wave's pool: hub #213 (TCC-033), #70, #71,
S-062, S-064 (with TCC's half, hub #217 SKL-056), S-065, S-066. When he says to open it, each becomes an issue with the
four assessment lines, and nothing is built before his `ok` on that task. Resume: `hub/bin/role skill --resume
6b9c70d1-4094-4337-a1fd-23976307dfc2`.

## S-139 · JL Audio VX700/5: profile and a read-only `.vx5proj` reader, an urgent patch v3.3.4 (hub #351)

**Status**: open 2026-12-08 · plan revised after Fable's review and closed, `docs/PLAN-v3.3.4.md`; TCC's half hub #352 (SKL-094); the build starts on the Arbiter's word, the PR's CI only on his OK

hub #351 (RES-028, from research). The Arbiter's answers to its asks are in the plan: defaults instead of open
questions, ask and offer a measurement on a mismatch; no licence line on the author's description and samples;
credit in English to Konstantin; never write a `.vx5proj`.

## S-138 · Tell the contributor of #214 it shipped in v3.3.2, and close #214

**Status**: done 2026-11-22 · `gh issue view 214 --json state,comments` → CLOSED, the reply https://github.com/ayukhno/autosound-tuning-skill/issues/214#issuecomment-7078761546 (on the Arbiter's OK) · was: the reply drafted, pointing at v3.3.3; it goes out, and #214 closes, only with the Arbiter's OK (outward text, hub #345 RES-026)

S-132 closed as `done v3.3.2` and #214 stayed open: no item said "reply and close". The last reply on #214
(2026-11-21 15:15 UTC) came before the tag (21:27 UTC), so the contributor never heard it shipped. Close with
`gh issue close 214 --comment-file <draft>` after his OK; `done` names the comment's URL.

## S-137 · Found while building v3.3.3: left for the next wave

**Status**: open 2026-11-22 · the next wave's pool; recorded, not diagnosed · from the v3.3.3 implementers and seats

1. (done v3.3.3, `1acd549`: the record sits beside `preset_settings.status`, a 3.2 copy refuses it loudly) `attest`
   refused a `source_file` on a version with no other preset setting (a 3.2 copy would read the field alone as
   a tier). A Mosconi version's only preset setting is `input_gain_db`, so most Mosconi versions cannot be attested from
   their file, and TCC's «checked in the DSP» mark (hub #348) stays off for them; a `.pct6` version with no setting
   likewise. A home for the record that an older copy does not misread.
2. The settings sheet says "APPLY THIS in Helix PC-Tool" on every `propose` for a Mosconi project.
3. compare-file's text output prints "saved None" in its header for a `.PR15`; the sheet shows "None → False" for a
   field the base left unset.
4. `helix_pct6/__main__.py` keeps its own `_SHORT` table: the reader's own output still spells `CH` / `SD`.
5. (done v3.3.3, the final review's fix round: a model with no checked layout has its preset rows `unknown` and
   `propose --from-file` takes none of them) A Helix model the reader does not know has no layout, yet its preset rows are compared on the Ultra S's paths under
   the read-at-your-own-risk warning (the V EIGHT's are `unknown` since v3.3.3).
6. The V EIGHT: its routing labels are not read (the 14×14 matrix's columns not checked); two routing codes (AOM 25,
   32) not decoded; its mute inversion, crossover and EQ codes are taken from the Ultra S and only consistent with the
   demo file's defaults.
7. The intake form's page script draws the re-slot mark (`g.slots.concat(g.reslot`, `const re`), and no test runs
   it: `intake_form.py`'s selftest only finds the strings in the page, so the form could stop drawing a G row or its
   mark with every test green (the final review's test seat). The Python side (`channel_map`, `move_slot`) is held.

## S-136 · W-13's final review: four things after the tag v3.3.2

**Status**: done v3.3.3 (2026-11-22; `docs/PLAN-v3.3.3.md`) · was: in the patch v3.3.3, branch `patch-2026-11-21` · was: open 2026-11-21 · the next wave's pool; recorded, not diagnosed · from the final branch review on Fable

1. The Mosconi filter model is bound only in `predict`; `eq_propose`, `joint_search`, `xover_candidates` and
   `version_bench` still use the generic filters (said so in the v3.3.2 texts). Bind and reset them the way `predict`
   does, so a proposal for a PICO project is fitted with the DSP's own peaks and corners.
2. `compare-file` on a `.PR15` answers `crossover.corner_set` unknown although project.json records the tuner's corner
   set; compare the two.
3. `state/from_file.py` writes the families `CH` and `SD`; the profiles and the Mosconi reader spell them `CHEBYSHEV` and
   `SELF_DEFINED`.
4. A patch candidate cannot share a commit with its tag: `--candidate` holds the front page to the release before, the
   plain mode holds a patch's to its own tag. Say in the skill's `CLAUDE.md` that a patch candidate is cut before the
   bookkeeping commit, or with `--early`.

## S-135 · Records quote the Arbiter's words in Ukrainian; a decision and a reference are enough

**Status**: dropped 2026-11-21 · the Arbiter's decision: the older records stay as they are; the rule holds from W-13 on

The Arbiter's rule, 2026-11-21: records carry the decision in English and a reference to him (the Arbiter, date),
never his words. W-13's records (`docs/PLAN-W-13.md`, S-127 to S-134) follow it. The older records in `docs/`
(`TODO.md` before S-127, plans, reviews, ledgers) still quote him in Ukrainian: about 200 lines in `TODO.md` alone.
Not the product's Ukrainian texts (the interface strings, the language versions): those stay.

## S-134 · The method's texts still cite the deleted `ayukhno/autosound-measurements` by name

**Status**: done v3.3.3 (2026-11-22; `docs/PLAN-v3.3.3.md`) · was: in the patch v3.3.3, branch `patch-2026-11-21` · was: open 2026-11-21 · the next wave's pool; recorded, not diagnosed · found while doing S-130, whose asks named the link in three files

S-130 took the three files with a LINK. A sweep for the repo's NAME finds it cited as a source in the method's
texts and data: `references/tooling/helix-eq-export.md:20`, `references/tooling/rew-api-quirks.md:18`,
`references/tooling/helix-phase-allpass.md:15,220`, `references/core/filter-types-car-audio.md:75`,
`references/core/diagnostic-techniques.md:135`, `knowledge/dsp/helix-dsp-ultra-s.md:64` (its `FACTS.md`),
`rew_tool/phase_rotation.py:12`, `rew_tool/contract.py:3598`, `testdata/helix-bench/phase-control-vectors.json:2`,
`knowledge/dsp/profiles/audiotec-fischer-helix-dsp-ultra-s.json:159,236,275`; `CHANGELOG.md:4311` is history. A reader
sent to a repository that no longer exists; the facts it held may need a home in the skill.

## S-133 · TCC's "Check settings" button: pass it on to TCC once the reader is released (hub #346 RES-027)

**Status**: done v3.3.2 · passed on to TCC as hub #347 (SKL-093), naming v3.3.2 · was: waiting 2026-11-21 · the to:tcc ticket goes after the tag v3.3.2 · was: open 2026-11-21 · on milestone `W-13 · v3.3.2` as #220, `ok` (the Arbiter's decision, 2026-11-21) · was: W-13's pool, order 5 of 5; recorded, not diagnosed; the Arbiter agreed to the order

The build is TCC's (`dsp_check.py`, the DSP row); readdressed to us because the skill owns the contract with TCC.
Ours: a `to:tcc` ticket carrying the comparison's JSON shape from `CONTRACT.md`, sent only after S-131 is in a
released skill (its `depends_on` is required). Resume: `hub/bin/role skill --resume 4cf06299-0cbf-40a3-bff9-923f6750b75e`.

## S-132 · Mosconi PICO 6/8-2: a selectable profile and the Mosconi / Gladen filter model (hub #345 RES-026, skill #214)

**Status**: done v3.3.2 · was: open 2026-11-21 · T5 (profile, sonnet · medium, the trial) and T6 (`mosconi_gladen`, opus · medium) with their implementers; T7 (`.PR15` reader) next · on milestone `W-13 · v3.3.2` as #219, `ok` (the Arbiter's decision, 2026-11-21) · was: W-13's pool, order 4 of 5; recorded, not diagnosed

The profile does not depend on anything and could go earlier, since the contributor of #214 is waiting. The filter
library follows S-131's pattern: one library per vendor, no write path. The intake is the Arbiter's (hub #345 comments):
our own texts built from his values, credit to Widar1979 with a link to #214, licence granted, the sample `.PR15`
ships byte for byte. With the offsets and the sample in, the read-only preset reader (ask 3, "later") is now
possible; it joins this wave (the Arbiter's decision, 2026-11-21). Resume: `hub/bin/role skill --resume 4cf06299-0cbf-40a3-bff9-923f6750b75e`.

## S-131 · Read `.pct6` in the skill: take research's `helix_pct6`, a comparison verb, never writes (hub #344 RES-025)

**Status**: done v3.3.2 · was: open 2026-11-21 · T1 built `0123561` + `380a4bf` (reviewed, fixed, re-reviewed); T2 built `974bdf1` (`compare-file`, CONTRACT.md item 13; the review's five findings fixed, the fix's re-review running; virtual letters = PC-Tool's ordinal among shown channels, the reader's own labels are index letters); T3 built `e8f5790` (its task review stopped before it reported: T3 goes to the group seats); T2's re-review findings fixed `ae4e1a5`; T4 texts `92e2b5c` · open 2026-11-21 · on milestone `W-13 · v3.3.2` as #218, `ok` (the Arbiter's decision, 2026-11-21) · was: W-13's pool, order 3 of 5; recorded, not diagnosed

The core of the wave. It sets the comparison's JSON shape in `CONTRACT.md` (S-133 needs it) and the pattern of one
library per vendor with a never-writes test (S-132 repeats it). Ask 6 is decided: `AYA.pct6` ships byte for byte
(hub #344 comment). `Risk: high` (the method/TCC seam, the never-writes guarantee). Resume: `hub/bin/role skill --resume 4cf06299-0cbf-40a3-bff9-923f6750b75e`.

## S-130 · Dead links to the deleted `ayukhno/autosound-measurements` (hub #342 RES-023)

**Status**: done v3.3.2 · was: open 2026-11-21 · `testdata/helix-bench/README.md` and the changelog archive done on `wave-2026-11-21` (the provenance in our words, no link); `NOTICE.md` waits for #219's T5, one edit for both · on milestone `W-13 · v3.3.2` as #216, `ok` (the Arbiter's decision, 2026-11-21); set to done in the release commit

Text only: `LICENSES/NOTICE.md`, `testdata/helix-bench/README.md`, `docs/changelog/` archive. `NOTICE.md` is edited
once, together with S-132's credit. CI: none of its own. Resume: `hub/bin/role skill --resume 4cf06299-0cbf-40a3-bff9-923f6750b75e`.

## S-129 · The candidate gate checks the wave's pool; «LAST candidate» rewording; main runs finish; hub rules by link (hub #338 asks 1–2)

**Status**: done v3.3.2 · was: open 2026-11-21 · built `4853545` on `wave-2026-11-21`; the task review (opus · high) found one defect — a failed `installers` added no reason, so `releasable: yes` could print beside it — fixed in `c5933c8` (red then green), the fix's re-review clean; noted, not changed: `installer-consistency.py` holds `install.cmd`'s PS1URL to the CHANGELOG's newest heading, so an EARLY candidate with its heading already renamed is refused through `installers` · on milestone `W-13 · v3.3.2` as #215, `ok` (the Arbiter's decision, 2026-11-21); set to done in the release commit

Asks 1 and 2 of hub #338 (ask 3 is S-128, done), plus the two lines from its comments: `cancel-in-progress` off on
`main` in `checks.yml`, and links to the hub's rules instead of copies in `CLAUDE.md`, `checks.yml`, `tag-check.sh`.
Touches nothing the other items touch. `Risk: high` (the release gate): a test first. Resume: `hub/bin/role skill --resume 4cf06299-0cbf-40a3-bff9-923f6750b75e`.

## S-128 · Docs-only pushes to main run no `checks` (hub #338, ask 3)

**Status**: done 2026-11-10 · PR #212, `2c91b36` on `main` · on the Arbiter's word "urgent"; asks 1 and 2 of hub #338 wait for W-13's milestone

`checks.yml`'s push trigger has `paths-ignore`: `docs/*.md`, `docs/review-2026-09-09/*.md`, `community-inbox/**`,
`promotion/**`, `assets/**`, `ROADMAP.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CLAUDE.md`, only what no check reads
(traced with an `open()` audit hook). Proof: this commit, docs-only, has no `checks` run. Every push to `main` still
starts GitHub Pages' build. From 2026-11-10 no action that can start CI (push, PR, rerun, dispatch) without the
Arbiter's OK. Resume: `hub/bin/role skill --resume 766d28a7-6c7a-4cea-9e5b-2d4bc8b8e2a1`.

## S-127 · Resonalyze has moved: its crossover project file is at format 13, our reader at 10; 11 ported files drifted

**Status**: done v3.3.2 · was: open 2026-11-21 · the five re-pins built on `wave-2026-11-21` (#217): `upstream-drift.py` 0 DRIFT for the Python ports, the engine's 7 stay; one correction to the triage below — 7334d3b's 40 dB channel-presence gate does reach `sum_loss`'s read-out (their `SumLossCurve`), declared as a `# deviation:` (the read-out only draws `predict`'s plot, the junction band keeps a channel playing); reading a FIR stage and the `NonCausalLoopback` check stay in the pool · was: the 11 DRIFTs triaged (below): nothing critical, the engine stays pinned; the FIR stage stays in the pool (the Arbiter's decision: no FIR, it stays in the pool); to W-13's milestone go only the five re-pins; the `NonCausalLoopback` check stays in the pool (the Arbiter's decision: we measure in REW) · was: open 2026-11-10 · the FORMAT half done: **v3.3.1** released and `Latest` (tag on `8ae9095`, PR #213, hub #340 commented with tag and commit; the hub opens TCC's re-pin); reader v7..v13, a channel's FIR stage refused; still W-13's: the 11 DRIFTs and reading a FIR stage; resume: `hub/bin/role skill --resume cf677227-b29a-42f7-b42d-9de0455cbee2` · was: format half built, not pushed · was: open 2026-11-10 · W-13's pool; recorded, not diagnosed; found on the Arbiter's question about Resonalyze after v3.3.0

`python3 scripts/upstream-drift.py` (exit 0, 19 ok, 11 DRIFT, 1 FORMAT):

- **FORMAT** — `rew_tool/resonalyze_vc.py:97`: `VirtualCrossoverProjectFile.cs`'s writer is at version 13, the
  reader is pinned at 10, so a `.vc` project the current Resonalyze writes is refused by its number. The `ir`
  reader (`resonalyze_ir.py`) is at 8, the same as upstream.
- **DRIFT**, the skill's ports: `dsp_math.py:505` (`VirtualCrossoverAnalysis.cs`, 8 commits, among them a FIR
  stage per channel in Virtual DSP), `phase_rotation.py:43` (1), `resonalyze_ir.py:103` (4), `windows.py:220`
  (`fdw-group-delay.md`, 1).
- **DRIFT**, the engine (`engines/resonalyze/`, pinned at `b0ce9fb`, 88 commits behind): `CrossoverJunctionTuner.cs`
  (6), `AgentProposalValidator.cs` (7), `ImpulseResponseFile.cs` (3), `ExpSweepMeasurement.cs` (7),
  `CrossoverAutoSetup.cs` (10), `AutoAlignmentEngine.cs` (15), `GainBalanceEngine.cs` (1).

At the milestone: which drifts change a result and which are comments or docs; the format first, since it
refuses the user's files.

**Triage, 2026-11-21** (on the Arbiter's request: a quick analysis of whether to take it this wave). Upstream
`DIMOSUS/Resonalyze` has not moved since `4de20ec` (2026-10-15), so the list is the same as on 10.11. Read-only,
two Sonnet readers, two claims checked by hand.

- **The Python ports: no number changes.** `dsp_math.py` (sum loss): the definition and constants are identical
  at `4de20ec`; #256's prior-slides-the-lobe bug is in their search, and our `align_sum_loss` has no prior. #202's
  per-channel presence gate (40 dB) touches only the gated plot curve. `phase_rotation.py`,
  `resonalyze_vc.py` (Zone): comment cuts only. `windows.py`: the spec moved to `docs/tech/phase-and-group-delay.md`,
  same identity. All five: re-pin the header, no code.
- **One real gap, an edge case:** upstream #232 (`2a6fa1a`) files a capture whose microphone led its loopback as
  `timingReference: NonCausalLoopback` (no absolute time). `resonalyze_ir.load_file` does not validate, and
  `predict.py:447` takes sample 0 as the loopback reference, so such a file would be read as absolute time, a
  wrong delay without a word. **Not ours today:** only a file Resonalyze itself measured can carry it; a REW
  capture becomes an `.ir` through `build_v7`, which accepts only REW's `Loopback` and writes
  `SynchronizedLoopback` (`resonalyze_ir.py:201`). We measure in REW, so it stays in the pool until someone
  brings a Resonalyze-measured file.
- **The engine (`vendor/Resonalyze` at `b0ce9fb`, 88 behind): stay pinned.** Optional, not the default path
  (`goal.desk_approach`). Upstream's audit fixes that reach its calls are tie and edge cases: low-junction polarity
  from the fronts' anchor (#242), a doubled inverted neighbour (#241), sub precedence (#245), Bessel table 0.8 %
  (#242); #256 changes every scene's delays but by ±0.02 dB loss on average, 14 junctions better and 15 worse.
  Moving the pin is a rework of `WindowReplica.cs` (the copied window code moved into new types), FIR shims for
  `VirtualCrossoverJunctions.cs`, new goldens, and one product decision: #269 plays a mono block at −6.02 dB per
  side, which moves the sub's levels. Its own wave, when the Arbiter wants the engine current.

## S-126 · A third approach at the first step: joint-by-joint upward (skill #210)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-11-09 · built and merged to `main` (PR #211), candidate `beta-v3.3.0-rc1` at `fe34a96`, CI green, two acceptance runs (`docs/W-12-ACCEPTANCE*.md`); next: TCC builds on it (hub #331), then both minors, skill `v3.3.0` and TCC `v1.3.0`, through `release` · was: open 2026-11-08 · the design is written into `docs/PLAN-W-12.md` lane F (his three answers in it: two paths or both, any stack, `mosqito` optional), Codex's findings on it and on the whole plan checked and taken in; the wave is the minor `v3.3.0` with #200, #201, #202, #204 back, no tag until TCC has worked on a candidate (hub #331); his answers on #200, #201, #204 in the plan, Gemini 4's and an Opus seat's findings on the returned tasks checked and taken in; next: his «го» on the build · was: on milestone `W-12 · v3.2.1` as #210 with `ok` (the Arbiter); feature, `Risk: high`, L; the Arbiter's «го» on the DESIGN only, in a new session (`hub/bin/role skill`, branch `wave-2026-10-30`): `docs/PLAN-W-12.md` lane F, the Passat project's `scripts/` against `rew_tool/`; the result replaces lane F's section; then Codex's plan review, then his «го» on the build

## S-125 · W-12 · v3.2.1 — #210 and the critical fixes (11 issues, a patch)

**Status**: done 2026-11-10 · **v3.3.0** released by `release` and `Latest` (with TCC v1.3.0, hub #331); the milestone `W-12 · v3.3.0` closed, its 13 open issues (#197–#204, #206–#210) closed naming the tag; hub #297, #303, #313, #325, #326 closed naming the tag; hub #328 (HUB-093) undeferred, its condition — the tag — met, then done (`649ad29`, CLAUDE.md); next: W-13's collection, its pool so far S-127; resume: `hub/bin/role skill --resume effa9c48-d879-4325-bbf5-0ad1d02bb359` · was: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-11-09 · the wave is the minor `v3.3.0`, 15 issues; built, reviewed and merged, candidate `beta-v3.3.0-rc1`; waits for TCC (hub #331); no Codex pass, the Arbiter's word 2026-11-09 (hub #334 withdrawn); wave-end numbers on hub #332; resume: `hub/bin/role skill --resume 37a1b7d3-96bf-492b-95ec-ac7fed94a587` · was: open 2026-11-08 · the Arbiter: the review-weight trial with its ledger («так пробуємо і збираємо статистику»), W-12 = #210 + the critical fixes, a patch («так, патч»); #200, #201, #202, #204 back to the pool; next: #210's design → Codex's plan review → his «го» · was: open 2026-10-30 · the plan `docs/PLAN-W-12.md` written on branch `wave-2026-10-30` from three code maps; not reviewed yet; the build in a NEW session (the Arbiter: «план збережемо і будемо робити в новій сесії»); next: his answers to the plan's four questions (the `.pct6` decoder, «in the DSP now», who sends, the version) → Codex's plan review → his «го»; resume: `hub/bin/role skill --resume 05c10c35-b54d-4a4c-ad98-060ce119aa95` · was: the Arbiter took the five features back too («це треба брати!»): `ok` on all 14; the freeze of 2026-10-21 lifted for this wave by his word; next: the plan in five groups — Versions ledger (#197, #199, #200, #201), Rounds and steps (#198, #202), TCC contract (#203, #204), Installers (#205, #206), Texts and small fixes (#196, #207, #208, #209) · was: milestone `W-12 · v3.2.1` (milestone 11) opened on the Arbiter's «збір закінчено»; 14 pool items put on it and assessed (#196–#209); the Arbiter took «fixes + TCC's asks»: `ok` on 9 — #196, #199, #205, #206, #207, #208, #209 and TCC's #203 (hub #297), #204 (hub #326); #197, #198, #200, #201, #202 back to the pool (new features, the freeze of 2026-10-21, hub #295 HUB-090); not on the milestone: S-108 (only on his word), S-017 (waits for his test); TCC's W-12 is `W-12 · v1.2.2`; next: the plan, groups Installers (#205, #206), TCC contract (#203, #204), Texts and small fixes (#196, #207, #208, #209), #199 alone; built without the engine, PR carries `Engine: none`

## S-124 · Saving the project to GitHub: a `save` verb and a fuller `status` in `project_repo.py` (hub #326 TCC-068)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-11-08 · back in the pool for the next wave as #204, off W-12 (the Arbiter: #210 and the critical fixes first) · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #204 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-30 · W-12's pool; feature, `Risk: high` (commits and pushes the user's project), waits for the Arbiter's word under the freeze

The method's half of hub #320 (SKL-087) and tcc#235. 30.10, live: TCC's panel said «Незбережені зміни 1 · Ще не
відправлено 1» while the session had made and pushed five commits; the one file was `.sessions.log`. The Arbiter asks
for a «Відправити» button. TCC runs the project's git through `rew_tool/project_repo.py`, which has `init` and `status`
only. Asks: 1) `save <project>` — commit the tuning files with the method's message, push, refuse with a reason
(nothing to send, no remote, pull first), `--dry-run`; 2) `status --json` splits uncommitted files into tuning and
housekeeping, lists commits not on the remote, and the remote's last commit with its time; 3) a field saying who sends
(the session after every step, or the person), if the method has the rule; 4) `.claude/skills/autosound-tuning` is never
in a save (hub #319 SKL-086).

## S-123 · «In the DSP now»: the ledger has no fact for which version a slot holds (hub #325 TCC-067)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-11-08 · back in the pool for the next wave as #201, off W-12 (the Arbiter: #210 and the critical fixes first) · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #201 with `ok` (the Arbiter: «це треба брати!») · was: briefly back in the pool · was: open 2026-10-30 · W-12's pool; a method decision first (AD-1), then maybe a field; the Arbiter called the mark «супер ідея» (hub #317 PAS-024)

Slot `1.N-NOV26_from0`, 27.10: TCC's list ticked HEAD v_012 and the Arbiter read it as «loaded»; the DSP held v_009,
the ear had heard v_008 from a re-saved file; finding it out took a decode and the journal. `rew_tool/state/schema.md`
AD-1: the file is «the truth for intent + attested-applied, NOT a device mirror — device-truth = the latest
measurement». Asks: decide whether and how the method records the version in the DSP now, per slot (an event when a
preset is loaded or a `.pct6` verified, a field, or a derivation rule) and name the field — or say it will not, and TCC
shows only «checked in the DSP» and the file; and say what HEAD means for a slot with proposed versions after the
applied one (hub #315 PAS-022 reads HEAD as «in the DSP»). Related: S-119's source-file provenance, S-118 (HEAD vs
candidate).

## S-122 · A plan step carries a note: what to do, what is expected, what to change if not (hub #313 PAS-020)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-11-08 · back in the pool for the next wave as #202, off W-12 (the Arbiter: #210 and the critical fixes first) · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #202 with `ok` (the Arbiter: «це треба брати!») · was: briefly back in the pool · was: open 2026-10-30 · W-12's pool; feature, waits for the Arbiter's word under the freeze; the data side only — TCC's half is hub #312 (PAS-019, `to:tcc`), so no ticket from here

From the Passat project (after AYA final). A step has only a name; a listening or check step needs the model's
prediction kept («voice 5–10 cm left of centre», «upper bass right slightly thinner, −61° at 210 Hz») and what to do
if the ear disagrees. Today it sits in the name (too long for the panel) or in the conversation (lost next session).
Asks: `add_step` takes an optional `note` {do, expect, if_not}, kept in the step in `process-state.json` and in the
journal; closing the step (`finish_step` or evidence) keeps the Arbiter's answer beside `expect`; `session-close` lists
steps with an `expect` and no answer. Area: `rew_tool/state/process.py`. Related: S-031 (a step carries a count).

## S-121 · The installer's ending advises Gemini Flash (High), and relayed output runs together (hub #303 TCC-066)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #205 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-30 · W-12's pool; installer, text; part 1 waits for a re-check first (the Arbiter, 2026-10-21)

From TCC's clean install walk on Windows (tcc#228). 1) `install.ps1:2558` and `install.sh:2477` (at `main`) still say
«pick a Gemini Flash (High) line instead», while v3.2.0 moved ADC to Flash Medium (S-109, #193). The Arbiter: check
again whether `gemini-3.8-flash-high` still stays silent under ADC — 21.10 may have been a provider outage — before
changing the text. 2) The lines relayed from winget and uv do not end with a line break, so `==> Git for Windows`
and `==> Claude Code` print on one console line; Claude Code's own «✔» shows as «Γ£ö» (its code page, not ours).
Cosmetic.

## S-120 · Four small guarantees for TCC's lock and REW states, not taken in W-11 (hub #297 TCC-064)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #203 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-30 · W-12's pool; contract, `Risk: high` for ask 1 (the lock); TCC runs on a fallback for each, so nothing is blocked

TCC asked on 2026-10-21 for W-11; W-11 closed without them. Still open at `main` (checked 2026-10-30): no `--round`
on the capture verbs (`process.py` `VERB_FLAGS`; `--round` exists only in `ear_suspects.py`), and `CONTRACT.md` §3
(`contract.py check`) and §10 are still headed «planned (W-10)». The four asks:
1. `--round <id>` on `capture-check`, `record-capture`, `set-protective`: the method refuses under its own lock when
   that round is not the open one, with a refusal TCC can tell apart (exit code or a pinned `error: round …`);
2. the exit-1 lines for REW answering an error pinned in `CONTRACT.md`, or an exit code of their own;
3. a recorded capture verdict says REW answered an error on a curve read (a field or a pinned issue code), instead of
   only «frequency/impulse response unreadable», which TCC shows red as a capture to retake;
4. `contract.py check --json`'s `cross_checks.rew.state` and `unreadable` out of «planned»; `rew_api.rew_state` in
   `IMPORTABLE`.

## S-119 · A preset tier in the version: input levels, the FX group, RTC, the Conductor, the source file (skill #200)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-11-08 · back in the pool for the next wave as #200, off W-12 (the Arbiter: #210 and the critical fixes first) · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #200 with `ok` (the Arbiter: «це треба брати!») · was: briefly back in the pool · was: open 2026-10-30 · W-12's pool; feature, `Risk: high` (the version schema, `attest`), waits for the Arbiter's word under the freeze; absorbs S-116 (#197); TCC's half sent as hub #324 (SKL-090)

From the Passat project. A version holds `channels` and `virtual_channels` only; a Helix preset also carries settings
for the whole preset that change what is heard (source levels, RealCenter / Dynamic Bass / SubXpander, RTC, BT,
Conductor), and sessions keep writing them by hand in entry sheets and version notes. The issue proposes a `preset`
tier with defaults for missing fields (no migration), never asked for while at the defaults, ordinary sheet rows (no
reviewer), `attest` filling it from a decoded `.pct6` once the decoder is in the skill, and the source file's
provenance (name, md5, save time, PC-Tool version, device, when read, the comparison). Naming, the tuner's: «FX» in
every old record means RealCenter; Dynamic Bass and SubXpander have no legacy alias (unknown, not off).
TCC's half — a «Пресет» tab and a DSP-tree section with the same comparison — is hub #324 (SKL-090). The issue's «autosound-tcc
#317» for the «checked in the DSP» mark is hub #317 (PAS-024, `to:tcc`). Related: S-123 (hub #325), which DSP slot holds
which version now.

## S-118 · `propose` after an unplaced candidate builds on HEAD and says nothing (skill #199)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #199 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-30 · W-12's pool; bug, `Risk: high` (ledger writes); skill only

From the Passat project. `v_002` banked as a candidate with `place=False`; the reviewer asked for «v_002 + woofers
−1 dB»; that delta went through `propose`, which reads HEAD (`v_001`), so `v_003` = v_001 + two gains, v_002's moves
missing, and the sheet showed only the two rows. The tuner saw it in TCC; `v_003` stays sealed as a wrong version.
Proposed: refuse (or warn loudly) when the newest version is an unplaced candidate; an explicit `on=<version>`;
or `promote(candidate, reviewed=…)`; the sheet's header names its base. Area: `rew_tool/state/apply.py`
(`propose`/`_propose`), `PresetHistory.snapshot(place=False)`.

## S-117 · The p1–p9 points as a capture group of their own (skill #198)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #198 with `ok` (the Arbiter: «це треба брати!») · was: briefly back in the pool · was: open 2026-10-30 · W-12's pool; feature, waits for the Arbiter's word under the freeze; changes skill #79's «four columns at most» on the tuner's request; TCC likely needs nothing — ticket only if its window does

From the Passat project. Every capture with a position (`L m+tw p1_3 (sw)` …) lands in «Group (sw)» with the tripod
sweeps: 11 group sweeps then 36 optional points in one column of 47 lines. The points are taken hand-held, a change of
setup like sw ↔ rta, and `order_by_setup` does not show that switch. Proposed: a `points` kind («Points (sw)»), order
solo → group → points → rta; `method_switches` writes «<- switch: tripod → hand-held». Area: `rew_tool/naming.py`
(`expected_groups`, `place_in_groups`, `order_by_setup`, `method_switches`). TCC's side: its checklist takes the
groups from the method (`measurement_view.py:629-631`, the round's `groups` or `naming.expected_groups`), so a new
group should show as a column without TCC code; to be confirmed with TCC once the shape is built.

## S-116 · A version keeps its input (master) gain, default 0 dB, never asked for (skill #197)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #197 with `ok` (the Arbiter: «це треба брати!») · was: briefly back in the pool · was: open 2026-10-30 · W-12's pool; one field of S-119's tier (#200 says so), to be decided together

From the Passat project. For A/B at equal loudness the tuner trims the main input per preset (−0.3 / +0.3 dB, older
presets carry trims too); schema 3 has no place for it, so no sheet, loudness prediction or `attest` knows it.
Proposed: an optional `input_gain_db` (missing = 0.0, no migration), not asked in the intake, not printed at 0, an
ordinary sheet row without a reviewer, included in loudness comparisons.

## S-115 · A dangling `emma-2024-test-track` reference, and EMMA tracks named without a year (skill #196)

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #196 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-30 · W-12's pool; text (and an optional `docs-check` rule); skill only

`references/core/project-intake.md:151` sends the reader to `emma-2024-test-track`, which exists nowhere; the EMMA
positions row in `references/patterns/test-tracks.md:89` is EMMA 2026 tr.2–6. A session then recommended «EMMA №10
choir» from a project profile that merges both discs; there is no choir on either. Proposed: fix the reference; one
line in `test-tracks.md` — a competition-disc track from a project profile is matched to a row with its year, and a
missing or contradicting year is said to the user; optionally `docs-check.py` resolves backticked track references.

## S-114 · After an update TCC would not start on macOS: a hung old copy kept running

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #206 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-28 · W-12's pool; installer

The Arbiter, 2026-10-28, on his second Mac, after updating the skill and TCC: Finder said «You can't open the
application "Autosound TCC.app" because it is not responding». `pkill -f autosound-tcc` fixed it and TCC opened.
The likely cause: a TCC copy that was running during the update hung, and Finder took it for the app.
His `tail -50 ~/Library/Logs/autosound-tcc/tcc.log`, sent after the fix: a launch at 09:43:24 (`TCC 1.2.1 · skill
3.2.0`, both signatures good), the Codex 0.162.1 install, the last line at 09:44:05 `upkeep tools: exit 0` with
omp 18.8.0 → 18.13.2 and gh 2.102.0 → 2.103.3 offered. No error and no traceback. It does not say which launch this
was, the hung one or the one after `pkill`. If it happens again: the log tail BEFORE `pkill`.
Not diagnosed; recorded only. The idea for the review: the installer stops a running TCC before the upgrade,
or tells the user to close it.

## S-113 · The READMEs still call 3.1 the current release after v3.2.0

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #207 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-25 · W-12's pool; text

The Arbiter, 2026-10-25, on the Polish README. «Proven in Competitions» says «Version 3.1, with a graphical
interface, is the current release» in all four: `README.md`, `README.uk.md`, `README.de.md`, `README.pl.md`, line 16.
v3.2.0 is out (`9e08e6f`). A pinned number in prose goes stale with every release.
The fix (the Arbiter's proposal, the session agreed): name the major only — «Version 3.x … is the current release»,
in the paragraph's own «2.x»/«3.x» form; the exact version lives on the release page and in the install lines.

## S-112 · `checks` on main is red since the runner moved to Ubuntu 26.04: one installer case pins GNU's «File exists»

**Status**: done 2026-10-25 · on the Arbiter's «терміново»: the case accepts either wording (branch `fix/s-112-receipt-wording`); proof — its PR's `checks` green on `ubuntu-26.04` · was: open 2026-10-25 · W-12's pool; blocks every PR and a patch's tag-check (`NOT READY … installers`) until fixed or pinned

The last green `checks` is `9e08e6f` (2026-10-21 18:49, `ubuntu-24.04` image); from `20b2307` (a TODO-only commit,
19:01) every run is on `ubuntu-26.04` and fails `installer-consistency.py`'s `an-unwritable-receipt-folder`: the
case expects «File exists» in `install.sh`'s warning, and the new image says «Already exists». The product does what
#142 asks — the receipt is not written, said, and the install goes on; only the OS's wording changed. Fix: the case
accepts either wording, or the job pins `ubuntu-24.04` as the installers job already does.

## S-111 · A session asked about ringing or THD does not find the tool from the entry points

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #208 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-25 · W-12's pool (hub #306 PRM-001); text except a non-interactive report, which is a feature and waits for the Arbiter's word under the freeze

Found on promo's question (which REW quantities the method handles), checked by a blind probe: from SKILL.md a
session finds group delay and distortion in two steps, but `capabilities.py find` returns nothing for «THD»,
«waterfall», «decay», «RT60», «coherence», and «ringing» lands on `verify.py`'s pre-ringing. The ring-down figure
(`ear_suspects.py`) and the single-measurement report (`rew_tool.py` with no arguments) have no row on the board.
The list, the probe and three fixes: `docs/RESEARCH-2026-10-25-rew-quantities.md` §5 — the board's words with a
`find` seam check in its selftest; a board row for the single report; SKILL.md row 148 and the playbook's ringing
row naming what they hold.

## S-110 · The agy line's announcement names 60 s when `AUTOSOUND_PROBE_TIMEOUT` sets another wait

**Status**: done v3.3.0 · on the candidate that carries it, beta-v3.3.0-rc2 · was: open 2026-10-30 · on milestone `W-12 · v3.2.1` as #209 with `ok` (the Arbiter: fixes + TCC's asks) · was: open 2026-10-21 · found by TCC on rc2 (hub #300), cosmetic; waits for a patch, since the freeze takes bug fixes only

`autosound_ai.py:6245` (at v3.2.0) prints `(до {PROBE_WAIT_S} с)`, while the line itself waits `probe_wait()`. With
`AUTOSOUND_PROBE_TIMEOUT` set, the announcement names 60 s and the wait is another; the line's work is right. The fix:
`probe_wait()` in the f-string. Due with the next patch that touches the skill.

## S-109 · The agy reviewer hangs on its ADC default model, `gemini-3.8-flash-high`

**Status**: done 2026-10-21 · **v3.2.0** in rc2 (#193: agy's one line before a package, the next tier offered on a timeout, ADC on `gemini-3.8-flash-medium`; TCC's `ADC_REVIEWER` is hub #301) · was: open 2026-10-21 · on W-11's milestone as #193 with `ok`, all three parts in rc2 (the Arbiter: «Усе в rc2»); built on `release-3.2.0` · was: reported by the Arbiter from a hub-kit probe, during W-11's release; recorded, not diagnosed

Under ADC, `gemini-3.8-flash-high` (the reviewer's model in `references/tooling/setup-critic-channel.md` §1, line 66
at `82e8e43`; TCC's `ADC_REVIEWER`, tcc `core/model_choices.py:736`) stays silent 90–180 s and more even on a one-line
prompt, in stream-json and text mode alike. On the same machine and login `gemini-3.8-flash-medium` answers in 9 s,
`gemini-3.7-flash-high` in 4 s, `gemini-3.6-flash-high` in 3 s (hub-kit probe, 2026-10-21). This session's own final
text review on that model ended at the timeout (exit 124) the same day. The probe proposes: another default reviewer
model; `doctor` makes a short live call on the chosen model before a real package; on a timeout agy's partial output
is kept and shown, and the next model on the ladder is offered.

## S-108 · The Windows uninstall leaves the installer's scratch and its receipt

**Status**: open 2026-10-21 · found by W-11's Installers group seat; older than this wave; recorded, not diagnosed; joins a wave only on the Arbiter's word

`install.ps1 -Uninstall` (~919–1040 at `7cfd020`) removes neither `$Scratch` (`~\.cache\autosound-installer`, which
holds `tcc-tag-*` and, since W-11's constraints change, `tcc-pins-*`) nor `install-receipt.json`, so after an uninstall `doctor` still reads
`ready` / `codex_link: made`. The manifest stays consistent (Remove-CodexLink clears its line).

## S-107 · An optional capture not taken makes `capture-check` exit 1

**Status**: done 2026-10-21 · **v3.2.0** (#191: an optional capture not taken prints `OPTIONAL … not a gap`, exit 0) · was: open 2026-10-21 · on W-11's milestone as #191 with `ok` (the Arbiter: «S-107 бери в W-11»), T16 of `docs/PLAN-W-11.md` · was: found by T1's implementer (#176) while it kept the round's control out of the gaps; recorded, not diagnosed

`unusable_captures` does not skip the round's `optional` list, so a capture listed «if there is time» (skill #80) and
not taken counts as unusable and `capture-check` exits 1 while the round lacks nothing it needs. T1 exempted only the
round's own control from it. Found on `wave-2026-10-21`, at `bf54b0d`.

## S-106 · W-11 · v3.2.0 — the last development wave, then the freeze

**Status**: done 2026-10-21 · **v3.2.0**, the train's tag on the commit of its last candidate `beta-v3.2.0-rc2`, with TCC v1.2.0 (hub #246); rc2 holds #193 (S-109), the VM run's fix (the TCC step's `$help` was the `-Help` switch; `installer-consistency` refuses a variable named like one) and the bookkeeping; the Arbiter's VM run (UTM, Windows-ARM64) with the fixed installer: TCC v1.1.4 held to its tested versions, the receipt `ready`; released 2026-10-21 and `Latest`; the milestone `W-11 · v3.2.0` closed with its 17 issues, and TCC's four tickets (hub #280, #281, #285, #289) closed naming the tag; then the freeze · was: waiting 2026-10-21 · the candidate `beta-v3.2.0-rc1` on `82e8e43` (PR #192 merged `--ff-only`, CI green on the PR and on main); TCC's N2 on it green on macOS, Ubuntu and Windows, its four failures all TCC's (hub #300, TCC PR #231); #193 (S-109) taken into rc2 on the Arbiter's word and built on `release-3.2.0` with the release's bookkeeping (`## [v3.2.0]`, plugin.json, the installer version, install.cmd's PS1URL, `install-tcc` on TCC v1.2.0 with `--constraints`); next: the Arbiter's VM run on rc1 → one PR → `beta-v3.2.0-rc2` → the train with TCC v1.2.0 (hub #246); resume: `hub/bin/role skill --no-SP --resume ce7cbfd4-9c13-4ff0-8c28-28a6701075c9` · was: open 2026-10-21 · built 2026-10-21: all 16 issues (#176–#191) implemented, task- and group-reviewed, the final branch review on Opus taken in; PR #192 (`wave-2026-10-21` → main, `Engine: none`) — its CI red twice and fixed (the selftests job: capabilities board, reading-cost baseline, ruff; installers-windows: a fixture's git mode, NTFS's listed times), the third run going; TCC told the shape on hub #298 (SKL-080 + comments) and exit 69's second cause on hub #299 (SKL-081); next: CI green → `git merge --ff-only` → `beta-v3.2.0-rc1` on the merge commit → a ticket to TCC for N2 on the candidate → the Arbiter's VM run → the train with TCC v1.2.0 (hub #246); resume: `hub/bin/role skill --no-SP --resume ce7cbfd4-9c13-4ff0-8c28-28a6701075c9` · was: milestone `W-11 · v3.2.0` (milestone 10) opened on the Arbiter's word with 14 issues (#176–#189), each with the four assessment lines and its group, `ok` on all 14 — #189 (item 12, the description's recall) taken after the discussion (the Arbiter: «Взяти в W-11»; W-11 is the last wave before the freeze, so «wait a wave» would mean never), the measurement first, the description change after; a minor: the joint release is TCC v1.2.0 with the skill's v3.2.0 (hub #296 TCC-063); the bus tickets the wave answers are taken (hub #280, #281, #285, #289); built without the superpowers engine (hub H-022), so the PR carries `Engine: none`; the plan `docs/PLAN-W-11.md` written on branch `wave-2026-10-21` from four code maps and reviewed by Codex (17 findings, taken in); #190 (the test audit) opened without `ok`; «го» given 2026-10-21 with three words: the control capture — the method adds it itself; #190 taken (`ok` on all 15); Codex's limits are out, so the seats are on Opus and the texts on Gemini; T1's field shape sent to TCC as SKL-080; next: the three lanes of `docs/PLAN-W-11.md`; resume: `hub/bin/role skill --no-sp --resume ce7cbfd4-9c13-4ff0-8c28-28a6701075c9` · was: open 2026-10-21 · the Arbiter (hub #295 HUB-090): W-11 is the last development wave; items 15 and 16 are out (new features, deferred, back only on his word); next: on his «збір закінчено» the milestone `W-11 · v3.1.5` opens with items 1–11, 13 and 14 of `docs/W-11-CANDIDATES.md` as issues, `ok` on each, item 12 discussed first; the wave ends with a joint release with TCC (#246), then the freeze — only bug fixes users report; resume: `hub/bin/role skill --no-sp --resume 399f09ea-0ac5-4b63-9757-c07b86eef653` · was: open 2026-10-15 · paused on the Arbiter's «добраніч»; next: on his «збір закінчено» the milestone `W-11 · v3.1.5` opens with items 1–11 and 13–16 of `docs/W-11-CANDIDATES.md` as issues, `ok` on each, item 12 discussed first; research's answer on hub #291 awaited; resume: `hub/bin/role skill --resume ee680a15-27d7-42d6-8272-06aa06631483` · was: open 2026-10-15 · collecting; the scope set by the Arbiter's «так»: 1–11, 13–16, 12 discussed before the build, 12 discussed before the build (the Arbiter, 2026-10-15); the ranked list for the review is `docs/W-11-CANDIDATES.md` (the Arbiter: «сформуй список кандидатів на W-11») · was: open 2026-10-15 · collecting, on the Arbiter's «збираємо W-11» (2026-10-15, after v3.1.4); the milestone `W-11 · v3.1.5` opens on his «збір закінчено»; nothing built

The number is read: no milestone is open in skill (W-10 closed with v3.1.4), none in TCC (`W-10 · v1.1.4` closed), so
`max(W-N) + 1` = 11. The version is a patch, `v3.1.5`: the catalog stays on v3.1.1 until the audit's waves are done. It became a minor, `v3.2.0`, on 2026-10-21 (hub #296 TCC-063): W-11 ends with the joint release, TCC v1.2.0 with the skill's v3.2.0, and `minor-pair` refuses a v3.1.x method beside it.

The pool at the start, recorded, not diagnosed:
- **hub #285 (TCC-060)**: rounds on one level base — the skill's halves of tcc #198 and #199, W-11's by the Arbiter's
  word (S-104): the shift by `splOffsetdB`, the control capture, `capture-check` naming the change;
- **hub #280 (TCC-058)**: the installers hold a fresh TCC install to the tag's `constraints.txt`;
- **hub #281 (TCC-059)**: `failure_reason` misses Codex's `ERROR:` line, so a Codex reviewer's refusal reaches TCC as
  its start banner;
- S-103's W-11 line (README/FAQ "two visits", the de/pl word, the FAQ's dips sentence) is the audit's J7 P1, closed
  as audit: back only on the Arbiter's word;
- S-104's leftover: `_check_two_writers_lose_nothing` starved once on Windows CI;
- **hub #289 (TCC-061)**: a slow git writes a false `written_by` header (each process asks git again; `""` counts as a
  change);
- the boost path: ruled 2026-10-15 (cuts by default; a boost on the user's request, or on Resonalyze's advice with his
  confirmation), research asked as SKL-077 (hub #291); the rule goes into the method text in W-11 (item 16), the class
  and the cap wait for research;
- «two visits», taken back from the audit on the Arbiter's word with his correction (a first result, then rounds);
- **what a change does to the sound** (PAS-014 hub #264, S-021): the method's engine, static then AI, and an interface
  for TCC — TCC asked as SKL-078 (hub #292);
- S-105 done: TCC answered SKL-076 (hub #288) — the audit's minimum is TCC's alone (G8 phase 1, G7's remainder), nothing for the skill's W-11.

On the milestone (`docs/W-11-CANDIDATES.md` ranks and assesses them; `hub:seam`, one review per group):
- **Rounds and levels** (`Risk: high`): #176 hub #285, #177;
- **Installers** (`Risk: high`): #179 hub #280, #180, #181;
- **Captures**: #182, #183, #184;
- **Reviewer**: #178 hub #281, #186;
- **CI**: #185; **Journal**: #187 hub #289; **Method text**: #188;
- **Agent start**: #189 — `ok` after the discussion, 2026-10-21.

Not taken unless the Arbiter says so: hub #113 (PAS-005) and skill #169 deferred on his word; skill #26 with no target
version; S-017, S-021, S-055, S-059 wait for a run, S-001 for the first `frozen` run.

Each finding that arrives becomes a pool item here (S-107 onward), recorded, not diagnosed. On the Arbiter's «збір
закінчено» the milestone opens and each item becomes an issue on it with the four assessment lines; nothing is built
before his `ok` on that task. Resume: `hub/bin/role skill --resume ee680a15-27d7-42d6-8272-06aa06631483`.

## S-105 · Before the audit's minimum wave: check the sync with TCC still holds

**Status**: done 2026-10-15 · TCC's answer on hub #288 (tcc `cfda45b`, the Arbiter's decision): the minimum confirmed — G8 phase 1 and G7's remainder in TCC's W-11; W-10's seam changes were taken in TCC's re-pin to v3.1.4 and touch neither; G8 needs no J1c/J6c; G7 needs nothing new from v3.1.5; `docs/AUDIT-2026-10-CLOSE.md` agreed · was: waiting 2026-10-15 · asked as SKL-076 (hub #288): the skill's cut, the minimum, what W-10 changed at the seam, ideas for TCC · was: чекає 2026-10-14 · not now — at the start of the wave after W-10, before anything is built (the Arbiter, 2026-10-14: «ми це вже робили, коли мінімізували аудит — запиши перевірити перед тим як робити (робити не зараз)»)

The audit was minimised on 2026-10-13 and moved one wave later (`docs/AUDIT-2026-10-CLOSE.md`): G8 phase 1 and G7,
both TCC's. The sync with TCC was done then — TCC's answer on hub #273 (SKL-071) went to the hub as TCC-056 (hub #276),
and the user decided A–D with it (hub #272, #278). Before that wave builds, check that it still holds against what W-10
changed at the seam (S-104: round titles by `name_key`, `verdict`'s own band, the level and letter forms, one review
record per round, the lenient glossary's shapes, `predict`'s exits); a difference is a ticket to TCC, not a guess.

## S-104 · W-10 · v3.1.4 — everything outside the audit and what earlier waves left

**Status**: done 2026-10-14 · **v3.1.4**, signed on this commit by `git tag -s v3.1.4 -m v3.1.4` after `scripts/tag-check.sh v3.1.4`; it promotes the candidate `beta-v3.1.4-rc2` (`ac9faa3`) plus the bookkeeping (the CHANGELOG heading and its index row, the manifest, the installer version, the install pins) · was: waiting 2026-10-14 · merged (PR #174, its CI green on all five jobs), the candidate beta-v3.1.4-rc1 on `a5dd51d`, the Arbiter's VM run on it passed, TCC's N2 on hub #283: the skill's own none blocking, three optional — the Arbiter: «rc2, тоді реліз»; next: rc2 with the three, the bookkeeping on Haiku xhigh, the tag v3.1.4 · was: open 2026-10-14 · milestone `W-10 · v3.1.4` (milestone 9) opened on the Arbiter's «збір закінчили» with 23 issues, each with the four assessment lines and its group; `ok` on 22 (his «бери все», the same message) — #169 «learn to listen» left the milestone, a deferred task not taken (his «відкладені задачі ми не беремо»), and no phone plan page is built (Claude's own apps are enough; #168 offers that way of working); five items deferred earlier «until the audit's waves are done» stay on it on his word, although the audit is minimised and moved one wave later, not done (#154, #155, #156, #163 «беремо»; #168 only its text and the offer of Claude's own means, «на цьому все по ній»); «го» given 2026-10-14; built without the superpowers engine — the second arm of hub H-022, so the PR carries `Engine: none`; next: the plan `docs/PLAN-W-10.md` on branch `wave-2026-10-14`, its cost, then his «го»

The ranking and the assessment: `docs/W-10-CANDIDATES.md`. The groups (`hub:seam`, one review per group):
- **Captures** (all `Risk: high`): #153 hub #269, #154 hub #247, #155 hub #261, #156 hub #259;
- **Windows**: #158 hub #274 + hub #278 ask 1;
- **Installers** (all `Risk: high` but #163): #157, #160, #161, #162, #163 (S-099), #164, #171, #172;
- **Agent start**: #149, #150, #170;
- **Silent failures 3**: #159, #165, #166, #167;
- **Method text**: #168 hub #258, #173 (S-101's boost path, research first). Off the wave: #169 hub #113, deferred.

For the next collection, Minor items the reviews left (recorded, not diagnosed): an AMBIGUOUS capture's stored issue
names both spellings but not the fix («keep one: rename or delete the other in REW») — TCC's card shows the stored
issue, never stdout; verify's summary calls every not-applicable sweep «not checked (not a sweep)», wrong for a sweep
outside the band; a window between the check's two REW reads can judge an old take (a stale check, not a wrong
record); bounded_run starts the reviewer CLIs with stdin closed (said in the CHANGELOG's Upgrading); uninstall leaves
the empty `~/.agents/skills` folders it made.

For the next collection (the final review's M3, half done in `d4250f3`): install.ps1 still arms the receipt right
before the winget Git install, Claude's `Invoke-Upstream` and uv's — a failed download there writes `stopped` over a
good receipt with nothing changed, as v3.1.3 did. install.sh's equivalents arm after the change.

A finding for the next collection (#170's first neutral run, 2026-10-14): in a folder that names nothing, the
description fires on 10 of 26 car-audio queries (resume, de/pl, EMMA, TCC bug reports) — the old runs' numbers were
lifted by a run folder named `autosound-hub`. The description's recall is the next wave's question, not this one's.

A finding for the next collection (PR #175's CI run 38558929626, attempt 1): `project.py`'s selftest
`_check_two_writers_lose_nothing` starved on Windows CI — a writer waited its 60 s and got `Busy` (40 back-to-back
writes each). It passed in runs 38548157486 and 38549352727 and on the rerun; W-10 left the lock's acquire path as it
was (`4796d49` changed only `_drop`). Recorded, not diagnosed: not a user's case, but a red CI by chance.

For W-11 (the Arbiter, 2026-10-14: «У W-11»): the skill's halves of tcc #198 and tcc #199 were never ticketed to the
skill, so v3.1.4 went out without them. #198 (hub #268, PAS-015): REW reset its SPL calibration between two rounds
(`splOffsetdB` 103.35 → 120.0, every level +16.65 dB) and the round check said nothing — the method brings rounds to
one base, its math in `verify.py`; the bench does it today with `scripts/levelbase.py`. #199 (hub #260, PAS-013):
`under` and `level` set through TCC's `start_capture`, a verdict for unplanned takes. The math is the method's own
(the Arbiter: «це наша математика — вирівнювання по гучності для порівняння») and is there already in two places: the
rule in `references/core/analysis-playbook.md` («Level-normalize before comparing SHAPE») and the bench's
`car/passat-b8-2026-aya/scripts/levelbase.py` (08.10: the shift by `splOffsetdB` to a base round, then a control
capture anchored outside the changed band). W-11 brings the bench's two steps into the method's code — mirrored, not
invented. TCC asked for it as hub #285 (TCC-060: the shift, the control, `capture-check` naming the change in a
field); TCC's own halves stay in its W-10. #199's method part is the method's call as well.

The Windows selftests step of `installers-windows` is required since CI run 38548157486 (all 67 passed): hub #278's
receipt names `installers-windows`.

Not on the milestone: S-017, S-021, S-055, S-059 wait for a run, S-001 for the first `frozen` run, #26 is deferred
with no target version (the Arbiter, 2026-10-14: back on his word). The audit is minimised, not closed: its minimum is the wave after this one (`docs/AUDIT-2026-10-CLOSE.md`, S-105).

## S-103 · W-9's reviews: the pool for the next collection

**Status**: done 2026-10-15 · closed with v3.1.4 (S-104); its W-11 line is closed as audit (S-106) · was: open 2026-10-14 · on W-10's milestone (S-104): each item below is the issue `docs/W-10-CANDIDATES.md` names for it; it closes with v3.1.4 · was: open 2026-10-13 · recorded, not diagnosed; each waits for its wave (a finding ships earlier only on the Arbiter's «терміново»)

From W-9's task, group and final reviews (the ledger `.superpowers/sdd/PLAN-W-9/progress.md` holds the evidence until the wave closes):
- **hub #274 (TCC-055): three selftests fail on Windows at v3.1.3** (the Arbiter, 2026-10-13: the next wave; the cross-product gate is hub #275, SKL-072) — `naming.py` `_check_dangling_glossary_link` and `contract.py` `_check_dangling_glossary_link_refused` (`os.readlink` gives the target with `\\?\` in front), `dsp_profile.py` `_check_no_profile_makes_nothing` (the refusal quotes `FileNotFoundError`'s repr, backslashes doubled). The behaviour is right; what a person on Windows reads is not. The `installers-windows` CI job runs only some selftests — TCC's asks: the person's text on Windows, all of `run-selftests.sh` in the Windows job, the tag that carries it (TCC marks the three `xfail` strict meanwhile). TCC corrects its #267 answer: on Windows its lock makes no `process/`; nothing to change in `_require_home`.
- **hub #278 (HUB-087): the user decided SKL-070 and SKL-072, the hub's halves are live** (2026-10-14). Its ask 1 is #274's ask 2 — the `installers-windows` job runs all of `run-selftests.sh` — built with #274, since the three selftests must pass on Windows first; the receipt names that job, and only then the hub adds it to `release-preflight`'s `WINDOWS_JOBS`. Ask 2: the next candidate's ticket to TCC asks for N2 as TCC's re-pin PR run on all three systems (`RELEASE-CHANNEL.md` §9.9.2), not a local run. Ask 3: the next plan takes its review weight from each issue's `Risk` and its models from `hub:seam`'s tables, not `PLAN-W-9.md`'s "every reviewer opus".
- **SKILL.md has 10 bytes of headroom**: 17,490 of 17,500 before the Reference Map (`skill-budget`). The next change to SKILL.md must cut first — one more history or mechanics sentence to its home.
- **Ubuntu installs end "NOT ready: Claude Code"**: `install.sh` runs Claude Code's installer as `curl -fsSL https://claude.ai/install.sh | sh`; on Ubuntu `sh` is dash and the installer is bash (`Syntax error: "(" unexpected`). The `installers-ubuntu` CI job asserts only `numpy` in `missing`, so it does not show. A one-word fix (`| bash`) — for the Arbiter, with the candidate.
- `install.ps1` started as Windows PowerShell 5.1 from a process tree under pwsh 7 inherits pwsh 7's `PSModulePath` (the plugin's `/setup` from a pwsh 7 window): gh's `Get-FileHash` and the upstream installers' `Expand-Archive` can fail.
- A `--skill-ref <branch>` run says "is not a release: it is installed UNSIGNED, unchecked" twice (the pick and the signature step), in both installers. W-9's final fix (`d9a9e5e`) said it once but made a dry run that cannot read the tags say the placeholders `v3.*`/`v*` are installed UNSIGNED; it was reverted. A fix keeps the "would …" wording for the dry-run placeholders (`SKILL_TAG_GLOB`/`TCC_TAG_GLOB`), with an installer-consistency case for them.
- `install.cmd` started from PowerShell (`& install.cmd`) reads as double-clicked — PowerShell starts cmd with `/c` and the command line names the file — so it prints "Finished with exit code N" and waits on `pause` (seen on the W-9 VM run).
- Stable picks keep `beta-…-rcN` out by the `v3.*`/`v*` globs alone; a `^v` filter would make it explicit.
- `json_str` (install.sh) passes invalid UTF-8 through on the shell builder (no python3, non-UTF-8 bytes in `--skill-ref`).
- A stop before anything changed (a declined consent included) replaces the last real install's receipt: doctor no longer says what the last install did about the engine.
- With `AUTOSOUND_PROJECT_DIR` set and `PROJECT_MIRROR` unset, the mirror defaults to `$PWD/rew_analitic` — another car's context can be read or named (TCC always sets `PROJECT_MIRROR`).
- Under TCC, the clipboard route can record one review round twice (once at the package, once by hand).
- `predict --rew --project` with REW down ends in a `RewUnavailable` traceback from `load_solo_rew`; the lenient `Glossary.for_project` raises on inner shapes (`{"channels": 42}`, `{"channels": [1]}`) — TCC's read; `rew_tool.py` maps no exit 70.
- On Windows, `subprocess.run(timeout=…)` waits without a bound after the kill when a grandchild (`gh`'s) holds the pipe.
- The trigger eval: the four TCC bug-report queries fire 0/3 on both descriptions — the run folder's path names `autosound-hub`, and the model reads them as a GitHub task; resume-inside-a-project barely fires. The set cannot measure either yet.
- W-11 (P1): README/FAQ say "two visits make the tune" with no condition; the method owes a further trip in some cases. The de/pl word for row 2 of `naming-and-structure.md` §1a ("Variante"/"wariant") collides with the intake's Phase 5 word — an Advisor round. The FAQ's sentence after the fixed one still talks about correcting dips — a method question for the Arbiter.
- hub #267 (SKL-068): TCC's answer on the verbs that may start a project, SKILL.md sections, and the lock's sign — read before the release word.

## S-102 · W-9 is collecting: the audit's second wave, findings go to this pool

**Status**: done 2026-10-13 · **v3.1.3**, signed on this commit by `git tag -s v3.1.3 -m v3.1.3` after `scripts/tag-check.sh v3.1.3`; it promotes the candidate `beta-v3.1.3-rc1` (`5203c47`) plus the bookkeeping (the CHANGELOG heading and its index row, `plugin.json` 3.1.3, `INSTALLER_VERSION`/`$InstallerVersion` 3.1.3, the install pins); on the Arbiter's «випускай» after TCC's answer on hub #271 (its suite on the candidate: 4 failures, all TCC's — three adapt at its re-pin, one clock-bound test fixed on its side) and #267 (its answers agree with what W-9 built); #141–#148 and the milestone `W-9 · v3.1.3` close with the tag; `Latest` is set by the skill; the catalog stays on v3.1.1 until the audit's waves are done; the pool for the next collection is S-103 · was: waiting 2026-10-13 · the Arbiter's Windows VM run on the candidate passed (Windows-ARM64: `install.cmd` twice — exit 0, the receipt `ready`, `method_ref` the candidate, its `installer_sha256` the tag's `install.ps1`; two writers at once — the second answers 75 `busy:` while the lock is held, then gets in with 0); waiting for TCC (hub #271, #267) and his release word · was: waiting 2026-10-13 · the candidate `beta-v3.1.3-rc1` is out: PR #151 merged `--ff-only` (its checks green on ubuntu and Windows), main `5203c47`, the signed tag on it (`Good "git" signature` by the installers' check); TCC asked to run its suite on it (hub #271, SKL-069); the controller's rulings are in `docs/PLAN-W-9.md` § The controller's rulings; next: the Arbiter's Windows VM run on the candidate (R60), TCC's answer on #271 and #267, then his release word (Task 19 Step 7); resume: `hub/bin/role skill --resume cc0bfc31-348a-43f4-9a34-51a489f77bfe` · was: in work 2026-10-13 · all four groups done and reviewed (Tasks 16–18 `fa3797f`..`84f8aea`, their group review and fix round `7fac053`..`fd6739f`); the final branch review (Fable): ready to merge, its three items fixed (`55806ca`..`d9a9e5e`); the full suite 101/101 on `d9a9e5e`; the pool for the next collection is S-103; next, on the Arbiter's «працюй далі до кандидата»: the PR with full CI, merge `--ff-only`, the candidate `beta-v3.1.3-rc1`, a ticket to TCC; then his VM run on the candidate (R60) and his release word · was: in work 2026-10-13 · resumed on the Arbiter's «Продовжити W-9» after the stop of 2026-10-09 (the weekly limit, mid-Task 13): the group "what a session reads" (#143, #144, #145) is done — Tasks 13–15 (`ed95425`..`d3c1446`: SKILL.md 17,490 bytes before the Map, the Map last, the description 1,017 characters; `move-check.py`, `reading-cost.py`, the § index; the trigger runs on 51 queries, cut 41/37/40 against the old description 40/37/37 — no recall drop), its group review and one fix round (`8feca89`..`071d5b8`: a review never recorded twice under TCC, TWO-PASS's triggers back in SKILL.md, harvest_inbox refuses what it cannot read); the full suite 97/97; next the group "silent failures, round 2" (Tasks 16–18, #146–#148), then Task 19 (PR, the VM run, candidate, TCC, release — the VM run and the release word are the Arbiter's); ledger `.superpowers/sdd/PLAN-W-9/progress.md`; resume: `hub/bin/role skill --resume cc0bfc31-348a-43f4-9a34-51a489f77bfe` · was: in work 2026-10-08 · «го» given (the Arbiter, 2026-10-08: «Го зараз»; the slot rule «Так»; Phase 3's verdicts «п.1 як правило, але якщо користувач хоче це робити в машині — це можливо»): `docs/PLAN-W-9.md` executed by subagents, the writers-and-the-lock group first; ledger `.superpowers/sdd/PLAN-W-9/progress.md` · was: open 2026-10-08 · the plan `docs/PLAN-W-9.md` is written on `wave-2026-10-08` from four code maps (19 tasks in four groups — writers and the lock, installs, what a session reads, silent failures round 2 — ~22 h of machine time, three days with the stops); it waits for the Arbiter's «го», and before it his reading of Task 12's two text decisions (the slot rule; Phase 3's verdicts at the desk) and Task 14's cut list; nothing built · was: open 2026-10-08 · `ok` on all eight (the Arbiter, 2026-10-08; J8, J7 and S2 after he asked what each cures and what deferring them risks); the plan `docs/PLAN-W-9.md` in work on branch `wave-2026-10-08`, then its cost and his «го»; TCC asked what J2b and S2 need (hub #267, SKL-068: which verbs may start a project, whether TCC reads SKILL.md sections, the lock's sign — `rew_tool/write_lock.py` with `PROTOCOL = 1`, read from TCC's `locks_itself`) · was: open 2026-10-08 · milestone `W-9 · v3.1.3` (milestone 8) opened on the Arbiter's «збір закінчено» with eight issues, each with the four assessment lines and its group — #141 J2b (writers and the lock); #142 J6a (installs); #143 J8, #144 J7, #145 S2 (what a session reads); #146 S6, #147 and #148 W-8's leftovers (silent failures, round 2); no `ok` yet, nothing built · was: open 2026-10-08 · collecting, on the Arbiter's «починай» (2026-10-08, after v3.1.2); the milestone `W-9 · v3.1.3` opens on his «збір закінчено»; nothing built

The number is read: no milestone is open in skill (W-8 closed with v3.1.2); TCC's `W-9 · v1.1.3` is open, and the
audit plan (`docs/PLAN-AUDIT-2026-10.md` §5) names this row W-9, the same number. The version is a patch, `v3.1.3`:
the audit's waves go out as patches, and the catalog stays on v3.1.1 until they are done (the Arbiter, 2026-10-08).

The pool at the start, recorded, not diagnosed:
- the audit plan's W-9 row (§5): **J2b**, the writers and the lock (its final review on Fable); **J6a**, honest
  installs and the signature rule; **J8**, what the model is told; **J7** P3, P9, P10, the user's path in the text;
  **S2**, SKILL.md back under the re-attach budget; **S6**, subprocesses and helper scripts;
- W-8's review pool (S-101). J2b's own items there and `deployment.py describe()` (S6's T-42) belong to this row's
  groups; J3b's two are W-11's (§5); the rest are candidates on their own;
- v3.1.2's "Plugin users" line names a catalogue move to v3.1.2 that will not happen: the next patch's Upgrading says
  the catalogue moves when the audit's waves are done.

Deferred until the audit's waves are done (S-101): S-099, hub #247 (TCC-049), hub #258 (HUB-084), hub #259 (TCC-052),
hub #261 (TCC-053), hub #113 (PAS-005); skill #26 stays a 3.2.x candidate.

Each finding that arrives becomes a pool item here (S-103 onward), recorded, not diagnosed. On the Arbiter's «збір
закінчено» the milestone `W-9 · v3.1.3` opens and each item becomes an issue on it with the four assessment lines;
nothing is built before his `ok` on that task. Resume: `hub/bin/role skill --resume
fe9776b9-fd37-4a3d-bbc9-e402f6f9ff3b`.

## S-101 · W-8 · v3.1.2 — the audit's first wave: released

**Status**: done 2026-10-08 · **v3.1.2**, signed on this commit by `git tag -s v3.1.2 -m v3.1.2` after `scripts/tag-check.sh v3.1.2`; it promotes the candidate `beta-v3.1.2-rc1` (`6a099b5`) plus the bookkeeping (PR #140 `--ff-only`, its CI green on ubuntu and Windows); #133–#138 and the milestone `W-8 · v3.1.2` closed with the tag; `Latest` is v3.1.2, set by the skill (the Arbiter, 2026-10-08: «патчі ти можеш сам робити Latest»); the catalog stays on v3.1.1 until the audit's waves are done (the Arbiter, 2026-10-08: «до кінця робіт по аудиту нам не потрібен реліз»), so SKL-067 to the release role is withdrawn (hub #266); the pool below waits for the next collection · was: doing 2026-10-08 · the release v3.1.2 on the Arbiter's «Випускай» (2026-10-08), after TCC's answer on hub #265 (its suite on the candidate: 41 failures, all TCC's — its contract number, two facts of v3.1.1, its race harness's fake of `Process.load`; none the skill's): the bookkeeping PR (`## [v3.1.2]`, `plugin.json` 3.1.2, the install lines), then `scripts/tag-check.sh v3.1.2` and the signed tag · was: waiting 2026-10-08 · merged to `main` (`2aebd92..6a099b5`, PR #139, its CI green on ubuntu and Windows) and cut as the signed candidate `beta-v3.1.2-rc1` on `6a099b5`; TCC asked to run its suite on it (hub #265, SKL-066), with a test of contract 1's table on its side; next, on TCC's answer and the Arbiter's word, Task 16 Step 7: the release v3.1.2 (bookkeeping, `scripts/tag-check.sh v3.1.2`, the signed tag, #133–#138 and the milestone closed) · was: in work 2026-10-08 · the final review closed: part B, the docs and their rules plus five items from part A's re-review (`0d6c0ec`..`2857521`), and the residuals' exact sentences (`f59aadb`) — CONTRACT.md item 12 says review alone catches the frozen table edited with its digest, item 9 says which sibling loads are one object per file; `all 92 checks passed`; the CHANGELOG's Unreleased opens as the release note (`e0a8426`); the pool for the next collection is listed below; next Task 16 Steps 3–6 (PR with full CI, merge `--ff-only`, candidate `beta-v3.1.2-rc1`, a ticket to TCC); the release waits for the Arbiter after TCC's answer · was: in work 2026-10-08 · Task 15 built (`1f80639`..`8266d56`, #138 — the method's text, one recipe per rule); its S1 review and the wave's final branch review (three lenses: code, silent failures, tests; no Critical) are fixed in one round of two parts: part A, code and tests (`f8c4f6b`..`b6fce46` — capture-check reads the processing rate by the one rule; CONTRACT.md item 8's nine writers held to the atomic move by their own selftests; `project_io`'s selftest runs in the Windows CI job; five refusals say their cause; `--allow-boost` says it changes nothing, since no package boosts; `all 92 checks passed`), in its re-review; part B, the docs and their rules, in work; then Task 16 Steps 1–6 (PR with full CI, merge `--ff-only`, candidate `beta-v3.1.2-rc1`, a ticket to TCC); the release waits for the Arbiter after TCC's answer · was: in work 2026-10-08 · the silent-failures group's batch 4 closed in four rounds (`0500663`..`10284f7`; its last re-review in work) — every caller says a Chebyshev refusal in its own words; the settings sheet never computes samples from a rate it cannot read; `check --phase0-gate` exits by its last line; a glossary nobody can read is refused by the method's readers; a pre-existing data loss closed: `migrate --into` a folder that already holds a ledger or a profile is refused before its first write (it rewrote `v_001` and moved HEAD back, with exit 0); Task 13 done (`4c81644`..`e350a53`, #138 I-1, I-11, I-20, I-12 interim — four text rules in `docs-check.py`: the plugin route, the owner's sentence, the tools read arrivals, one path banner); Task 14 done (`a8ca8f1`..`7cccc0e`, #138 I-6, P6 — step pointers name their step, `1.5 joints`, `1.6 levels`, `1.8` the choice, held by rule `step-ids` against a table of the steps' names; the uk/de/pl cheat sheets by the Advisor); next Task 15 and the S1 group review, the wave's final branch review, then Task 16 Steps 1–6 (PR with full CI, merge `--ff-only`, candidate `beta-v3.1.2-rc1`, a ticket to TCC); the release waits for the Arbiter after TCC's answer · was: in work 2026-10-08 · Task 12 done (`659f288`..`63b1dc2`, #134 — REW's real answers recorded as goldens from the Arbiter's live pass; a filter value read back to half REW's own grid step); the silent-failures group (Tasks 5–12) reviewed by Fable, the test analyst and the silent-failure hunter, and fixed in four batches (`1928ffd`..`0500663`) — a typed mistake is the verb's own refusal, the journal is never read as empty, REW's answers by their state, a profile, `project.json` or a delta nobody can read stops the step that reads it; the Chebyshev ruling (the Arbiter, 2026-10-07: a CH filter is recorded as typed and never modelled as another family — the way on is a filter the method models, or research that teaches the skill); batch 4 in its re-review, Task 13 in work; then Tasks 14–15 and, tonight, Task 16 Steps 1–6 (PR with full CI, merge `--ff-only`, candidate `beta-v3.1.2-rc1`, a ticket to TCC); the release waits for the Arbiter after TCC's answer · was: in work 2026-10-07 · Task 11 done (`58ed5a2`..`2688e83`, #134 and #138 I-15 — `process.py` exits by its table: 0, 1 a refusal, 2 a usage error, 69 REW down, 70 a bug with its traceback; a flag its verb does not take, a value flag with no value and too few arguments are usage errors; `<verb> --help` answers without running the verb; a check never invents a capture; superseded rows count nowhere; TCC's typed text after a flag is recorded as typed; review clean after three fix rounds); Task 12's code step in work; the Fable review has no time limit any more (the Arbiter, 20:19: «знімаємо обмеження по часу на Фабл») and runs beside the group's two reviewers once Task 12 is in · was: in work 2026-10-07 · resumed 15:32 on the Arbiter's «продовжуй»: Task 8 done (`6a770be`..`f04cc42`, #136 — seals, `_project_rev`, drafts and the phase-1/2 profile gate refuse what they cannot read; a checker that raises no longer lets a phase in; `check --gate`/`--phase0-gate` end with their verdict (READY to leave phase 0 only with flaw rows on evidence); a newer schema is refused on read and never written down to v3; review clean after one round); Task 9 done (`9e67dc2`..`97cc11d`, #134 — `rew_api`: REW down / answering an error / answering garbage told apart by `rew_state`; only REW's own filter keys are sent; every filter write read back); Task 12's live pass done at the Arbiter's REW (16:34–16:45, his measurement restored each time): REW snaps to its equaliser's grid and clamps to its range, a POST keeps unsent slots, "no impulse" is HTTP 400 — goldens in hub/scratch/skill/w8/t12/, their commit after Task 10; Task 10 done (`a1ea6a8`, #134 — `verify` reports REW down as its own state, `reachable: false`, `exists: null`, exit 69; a failed impulse read on a sweep is an issue, except REW's own "no impulse" (HTTP 400 in its words); `rew_stub` answers as REW does; review clean); TCC told of its test fakes: hub #263 (SKL-065); next Task 11 · was: paused 2026-10-07 13:23 · the Arbiter: «Ліцензії підходять до кінця. Зупини, будь ласка, процеси і постався на паузу» · done: S4 (Tasks 1–2), J1 (Tasks 3–4), Tasks 5–7, all reviewed, pushed; Task 8 built (`6a770be`, `f8a69a4`) and reviewed — its fix round 1 not started (the findings: the phase-0 gate says READY on an empty flaw map; CONTRACT.md item 7 overclaims the gates; four CLIs print a traceback on a damaged profile; migrate stamps a newer project.json down; the CHANGELOG's Upgrading lines; SnapshotError matched by class) · next: that fix round → Tasks 9–11 → Task 12 (the controller, any measurement of the open REW file) → the silent-failures group review + Fable → Tasks 13–15 · resume: `hub/bin/role skill --resume fe9776b9-fd37-4a3d-bbc9-e402f6f9ff3b` · was: in work 2026-10-07 · the night run since 00:15 (ledger `.superpowers/sdd/PLAN-W-8/progress.md`, git-ignored; the Fable review not before 20:45 — his, 2026-10-07 19:08, after «not before 11:00 or my word», given 07:33, moving the 05:30; Task 12 is the controller's now — any measurement of the open REW file, he reopens it without saving, and «Днем - продовжуй», his, 07:39): Task 1 done (`387e9e0`..`db389cd`, #133 — the runner fails on an unlisted module, a usage text, a timeout that now kills the module's process group, a skip line without its file; NOT RUN counted; REW at a dead port; tag-check's selftest learned `## [Unreleased]`; `all 86 checks passed`; review clean after one fix round); Task 2 done (`5034a71`, #133 — five selftests check values: ATF rows by text, four ISO 226:2003 points re-derived from the standard's Table 1 and Eq. (1), every naming production and the controls' roles, each `_validate_eq` refusal, an invalid `project.json`; each proven red by hand); the S4 group review done (`2272f38`..`023af8b` — the test review's 12 findings fixed in one round: the runner pins its exact verdict, the dead port, each half of the pass rule, skip lines that hide a selftest, PYTHONOPTIMIZE; path_check asks no REW; eq_export reads back a high shelf and an AP1; ISO 226 between rows; and a second round for the runner's own OK line read as NOT RUN; `all 86 checks passed`); Task 3 done (`a97db11`..`3907b1d`, #137 — `rew_tool/siblings.py`: one module object per file, adopting a copy already loaded; the dsp_profile/rew_api/timebase/process/state loaders on it; the `_siblings()` bootstrap publishes the module only after it has run (a review finding: the plan's text raced on the first call); review clean after one round); Task 4 done (`dd4312d`..`a797b0f`, #137 — contract 1: `CONTRACT_VERSION = 1`, `IMPORTABLE` (TCC's 15 modules, 106 entries read from tcc `47257ff`), `contract.py version [--json]`, `rew_tool/CONTRACT.md`, and `scripts/contract-guard.py`, which holds the literals, the parameters with their kinds and defaults, the bootstrap copies and the by-path probe (9 modules load without touching `sys.path`); review clean after one round); the J1 group review done (`d8e8cae`..`148c097` — the test review's 11 findings fixed: contract 1's table FROZEN in the guard (a rename or removal now fails even when the table is edited too, and a bump without its frozen table fails), what kind of thing each name is, no bare sibling import inside a clean module's function, the bootstrap's canonical text pinned, `bind_model_rate` binding the caller's `dsp_math`; a second round for UTF-8 pipes the full run caught; `all 89 checks passed`); Task 5 done (`68628a9`..`a611e08`, #135 — `rew_tool/project_io.py`: atomic writes (a unique temp, fsync, one move; a key's temp private from its first byte), 15 writers through it with byte-identical output, `scripts/atomic-write-check.py` holding it; review clean after one round); Task 6 done (`37fbd53`..`a539f55`, #135 — a ledger version is claimed with `create_exclusive`, never overwritten; the journal's `append_line` starts a fresh line after a torn one, and the journal is read per line in bytes, so a line cut inside a character costs that line and no other; review names never collide; review clean after one round); Task 7 done (`348b4c4`..`ae8f01b`, #136 — `project_io.read_json`/`Unreadable`; an unreadable `process-state.json` is refused by every writer and every verdict (exit 1, the file and the repair named), writers read it strictly themselves, `_write` never replaces it; `Process.load()` stays lenient for readers and TCC; `handoff --json` answers a damaged state in JSON; review clean after one round); next Task 8 · was: open 2026-10-06 · «го» given (the Arbiter, 2026-10-06 21:40: «п.1 ок, але запусти його в 00:15, коли оновляться токени. роби все де я не потрібен. зранку звіт і питання»): the night run starts 00:15 on 2026-10-07 — Tasks 1–11 and 13–15 with their group reviews, the Fable review not before 05:30 (his word); Task 12 (the REW pass) and Task 16 (PR, candidate, TCC, release) wait for him · was: open 2026-10-06 · `ok` on all six (the Arbiter, 2026-10-06); the plan `docs/PLAN-W-8.md` (16 tasks, ~16 h of machine time, branch `wave-2026-10-06`) waits for his «го»; nothing built · was: open 2026-10-06 · milestone `W-8 · v3.1.2` (milestone 7) opened on the Arbiter's «збір закінчили» with six issues — #133 S4a, #134 J4a, #135 J2a, #136 J3a, #137 J1a, #138 S1 — each with the four assessment lines; no `ok` yet, nothing built

The Arbiter, 2026-10-06: «я хотів спочатку зробити задачі аудіта, а потім все інше». So W-8 takes the audit plan's
W-8 row (`docs/PLAN-AUDIT-2026-10.md` §5) and nothing else; the rest of the pool waits until the audit's waves are
done: S-099, hub #247 (TCC-049), hub #258 (HUB-084), hub #259 (TCC-052), hub #261 (TCC-053), hub #113 (PAS-005,
S-098 item 2). A structure pass in the skill, which TCC asked about (hub #256), comes after W-11 too, if wanted.

Proposed groups (hub `hub:seam`; one review pass per group, on its diff): **silent failures at the edges** — #134 J4a,
#135 J2a, #136 J3a (J3a's final review on Fable); **S4** — #133, first in the wave; **J1** — #137; **S1** — #138. The
architects ran when the plan was made (hub #252); each issue names the plan's advised variant.

Before the tag: the Arbiter's live pass at REW for J4a (~15 minutes, plan §1 question 7) and TCC's suite on the
candidate for J1a and J4a (plan §4 N2) — so the wave cuts a candidate first. Resume: `hub/bin/role skill --resume
fe9776b9-fd37-4a3d-bbc9-e402f6f9ff3b`.

Pooled by the wave's reviews for the next collection. Each is recorded, not diagnosed further. J2b is W-9's and J3b
W-11's already (`docs/PLAN-AUDIT-2026-10.md` §5):
- J2b: which verbs may start a project when the process folder is mistyped (a contract question with TCC); the close's
  write order, the journal against the state; a lock that TCC takes too. In that order today, `capture-close` and
  `capture-import`'s close say "it is as it was" when the state's write is held after their close is in the journal,
  and a retry closes the round twice. A plan file that cannot be written after the state landed is said nowhere;
- `capture-start final --plan` is refused with the wrong reason ("a ledger version names no `_N`");
- J3b: a v4 `project.json` through `enter-phase`; gating on `complete`;
- apply's "APPLY THIS" delta rows use the snapshot's rate, not the profile's;
- `eq_propose` and `flaw_map` end their own refusals ("no active slot") in a traceback;
- a ledger version cut inside a character is told to run `repair-encoding`;
- three readers take a cut glossary for none: `rew_tool.py analyze-batch`/`analyze-joints`, `intake._answered`, and
  the intake form's `missing_files`;
- five readers ignore a BOM: `check_glossary`'s shadow read and four other `project.json` readers;
- the lenient `Glossary.for_project` raises `AttributeError` when `project.json` holds a JSON array;
- rule `step-ids` reads only a pointer's first word, and no synonym;
- a tree check that every `_check_*` is called from its module's `_selftest`, since two were orphaned once;
- a boost path for `eq_propose` (today `--allow-boost` changes nothing). This is a method question: research first.
  `FAQ.md:131` and its translations still say the method "caps any boost at +6 dB";
- `deployment.py describe()` names an enclosing repository's commit for a vendored copy;
- the temp folders that the older inline selftest chains leave in `$TMPDIR`;
- the `Trap` test is unverified on Python 3.11.

## S-100 · The October audit volume: the plan is written, the milestone decides (hub #252 HUB-080)

**Status**: waiting 2026-10-08 · W-8 released as v3.1.2 (S-101); W-9 collecting (S-102); W-10…W-12 follow, each at its own milestone · was: waiting 2026-10-06 · W-8's row is on its milestone (S-101); W-9…W-12 follow, each at its own milestone · was: waiting 2026-10-04 · `docs/PLAN-AUDIT-2026-10.md` — five reports verified at `7b3232b`, grouped, planned over W-8…W-12; the rows matched with TCC's plan settled in its §8 (hub #254); six questions for the Arbiter in its §1; nothing built · hub #252, #254

On the Arbiter's word the whole audit volume (hub `docs/AUDIT-INDEX-2026-10.md`: S1, S2, S3 and TCC's TA, TB) came to
this session to verify, group and plan, with agents. The plan is the input to W-8's milestone when the collection closes;
it is not the milestone. Each task is built only after its `ok`. Two points go back to the hub, with the evidence in
the plan's §3: the lock lives only inside the skill's writers (TCC never takes it), so J2 and J3 need not ship on
both sides in one wave. To check first in J6a: the installers accept any "Good" signature line (read from git's
design, not reproduced).

## S-099 · The installers' own help shows a one-liner pinned to an old tag (install.sh) or to `main` (install.ps1)

**Status**: done 2026-10-14 · **v3.1.4** (#163: both --help bodies name only the installer's own version) · was: open 2026-10-14 · on W-10's milestone as #163 (S-104) · was: deferred 2026-10-06 · not in W-8: the Arbiter, «спочатку зробити задачі аудіта, а потім все інше» — returns when the audit's waves are done (S-101) · was: open 2026-10-03 · in the pool for the next wave (the Arbiter: «запиши») · found while building hub #245

`install.sh --help` ends with an example of passing an option through the one-liner:
`curl -fsSL https://raw.githubusercontent.com/ayukhno/autosound-tuning-skill/v3.0.46/install.sh | bash -s -- --terminal`
(`install.sh` line 180). Nobody moved it since v3.0.46, and no check reads it: `installer-consistency.py` holds the
README lines and `install.cmd`'s PS1URL to the release, not this. Copied as is, it installs 3.0.46. `install.ps1`'s
help shows the same example on `main` (line 212) — the moving branch HUB-030 took off every other line. The help is
shipped inside the tag, so whatever fixes it belongs to the candidate, not to the release train's publication commit.
Recorded, not diagnosed.

## S-098 · After v3.1.1: what waits for the Arbiter's word

**Status**: waiting 2026-10-14 · item 2 stays deferred (the Arbiter: «відкладені задачі ми не беремо»; #169 off W-10) · was: waiting 2026-10-03 · item 1 done: hub #245 closed — `78e457d` (PR #132), `tag-check.sh --at`; item 3 dropped — TCC's pin is TCC's own call, it reads the tags itself (the Arbiter: «а яким боком ти до переводу ТСС на тег скіла?»); item 2 waits · was: waiting 2026-10-03 · the Arbiter: «я сам скажу» — none of it is started · resume: `hub/bin/role skill --resume 205e26fb-aa4b-4093-abf7-2fec0b06a86b`

v3.1.0 and v3.1.1 are out and closed (catalog and `Latest` on `v3.1.1`, hub #238 #239 #244 closed). Three things are
open, each for the Arbiter to start:

1. **Hub #245 HUB-075, the release train's skill half** (first train W-7): the last candidate carries the release's
   bookkeeping; the README/FAQ/ADVANCED install lines and the catalog are left to the train; a read-only check at a
   commit (`scripts/tag-check.sh --at <commit> vX.Y.Z`).
2. **Hub #113 PAS-005 «Навчання слухати»** was deferred until skill v3.1.0; that tag is out, so it is due back.
3. **TCC v1.1.1 re-pinning to v3.1.1** — optional (TCC takes the method's tag at runtime); offered to the Arbiter as a
   ticket to tcc, not sent. TCC has W-7 · v1.1.1 open; the skill has no wave open.

## S-097 · After v3.1.0: the TCC pin in `install-tcc` and the SessionStart note in a submodule

**Status**: done 2026-10-03 · **v3.1.1** signed on `e8dabf7` (PR #131 `--ff-only`, `tag-check.sh` 16/16), after TCC `v1.1.0`; issue #130 closed; the catalog and `Latest` by the release role (hub #244) · was: doing 2026-10-03 · patch `v3.1.1`, issue #130, on the Arbiter's «роби»; the tag after TCC `v1.1.0` is out · was: open 2026-10-03 · in the pool for the next wave, or a patch `v3.1.1` on the Arbiter's word · nothing stops: no user path is wrong today

Two things v3.1.0 left on purpose, because a release lands on its candidate plus bookkeeping only:

1. `commands/install-tcc.md` still pins TCC `v0.1.35`; it should name the TCC paired with this line (`v1.1.0`, once
   tagged). `promotes` refused the change on the release branch (`10c1a81`).
2. `hooks/session-start.sh` skips a source checkout with `[ -d "$root/.git" ]`; in a git submodule `.git` is a file,
   so a Claude session started from TCC's source checkout (the skill vendored as a submodule) gets «plugin v3.1.0 is not
   set up». `-e` instead of `-d`. Found by TCC while building against rc3 (hub #238), confirmed by reading the line,
   not run. An installed TCC (a plain clone) and a plugin install are not affected.

## S-096 · `doctor`'s mode line and key line read wrong in two cases (found in the W-6 candidate run)

**Status**: done 2026-10-02 · in rc2 (the `.in_use` folder made an rc2 necessary): `autosound_ai.py selftest` covers both lines · was: open 2026-10-02 · joins W-6 only if an rc2 is cut for another finding, else the next wave (the Arbiter: «ок», 2026-10-02 — not critical: nothing stops, the live call still tells the truth)

On the Windows VM at `beta-v3.1.0-rc1`: with no reviewer model pinned, `doctor` lists the key's models and still prints
«▶ Режим роботи: АВТОМАТИЧНИЙ (через API google)», though a round would stop at the choice (exit 3) and no live call was
made. On a CLI route (`--via cli`) it prints «· Ключа API для рецензента (google) немає — буде CLI або ручне
копіювання» right under «ключ google для раунду не береться», while the key sits in the store. Recorded, not diagnosed.

## S-095 · The documentation brought to the release's state for v3.1.0, the translations with it

**Status**: done 2026-10-03 · v3.1.0 · #124 (README, FAQ, ADVANCED.md, ROADMAP with the Arbiter) and #125 (uk/de/pl through the Advisor) · was: open 2026-10-02 · **W-6 · v3.1.0**, issues #124 (English) and #125 (translations) (review); hub #234's docs half is #118 · after the Advisor works on the new connection (#117, hub #234, agy through ADC) — the Arbiter, 2026-10-02: «документацію робимо після того як запрацює Радник на новому конекті»

The Arbiter (2026-10-02): «давай запишемо ще роботу з документацією щоб її привести до стану релізу». Not only
`docs/RELEASE-PLAN-3.1.0.md` step 5 (README, FAQ and their uk/de/pl versions read as the release, not as a patch line):
the whole documentation brought to the state v3.1.0 ships in. Known parts so far, recorded, not diagnosed:
- the 09.09 decision (`REVIEW-2026-09-09-release-readiness.md` §9, item 2): README leads only to 3.x; 2.8.x is
  mentioned in the FAQ and leaves the storefront;
- the plugin catalog as an install route, once S-094 settles it;
- the translations follow the English once more, through the Advisor (`autosound_ai.py ask`) — which is why the pass
  waits for the Advisor on the new connection.

## S-094 · The plugin catalog moves to v3.1.0: how a plugin install gets the tools and the signature check

**Status**: done 2026-10-03 · v3.1.0 · #120 #121 #122 built and run on the VM (rc2); #123 — the catalog moves with the tag, by the release role (hub #239, #240) · was: open 2026-10-02 · **W-6 · v3.1.0**, issues #120 (the tools), #121 (the signature check), #122 (`deployment.py`), #123 (the catalog at the tag) (review) · in W-6's work, the Arbiter 2026-10-02: «так включай це до списку робіт»

`.claude-plugin/marketplace.json` points at `2.x`, sha `255d6c8`, version 2.8.3. v3.1.0 is the moment it moves (the
CHANGELOG's doctrine; the Arbiter at the release-prep review, 2026-10-01: «how the plugin path gets the tools and the
signature check is 3.1.0's work»). The installers do both today; a plugin install does neither. Recorded, not
diagnosed. What the plugin route lacks, as listed to the Arbiter on 2026-10-02 — each part is in W-6:
- the catalog entry itself: `marketplace.json` from `2.x` / 2.8.3 to the v3.1.0 tag (`plugin.json` already carries
  3.x and points at `./skills/autosound-tuning`);
- the Python libraries (numpy, scipy, matplotlib) — the installers put them in (`upkeep.py libs`), a plugin install
  copies files only;
- omp and gh;
- the Resonalyze engine (prebuilt binary or the .NET SDK route);
- the signature check of what was installed;
- `deployment.py` does not know the folder plugins install into (`~/.claude/plugins`), named in the 09.09 review
  (§3.4) and not done.

## S-093 · W-6 is collecting: v3.1.0's wave, findings go to this pool

**Status**: done 2026-10-03 · v3.1.0 · W-6 released: #116–#126 on `W-6 · v3.1.0`, candidates rc1 and rc2 run on the Windows VM (`docs/PLAN-W-6.md`); the catalog and `Latest` by the release role (hub #240) · was: open 2026-10-02 · building on `wave-2026-10-02` (`docs/PLAN-W-6.md`): all built but #123 (#126 joined from hub #237); candidate `beta-v3.1.0-rc1` tagged on `main` (`4dbb969`), waiting for the Arbiter's run on the Mac and the VM (`docs/PLAN-W-6.md`, «The candidate»); #123 at the release tag · was: open 2026-10-02 · milestone `W-6 · v3.1.0` (#6) opened on the Arbiter's «збір закінчено» with ten issues, #116–#125, all `ok` (2026-10-02) · was: collection, no milestone yet · the Arbiter: «відкривай W-6» (2026-10-02), earlier than the «after TCC v0.1.46» of the same morning (S-092)

**The wave's goal** (the Arbiter, 2026-10-02): «на кінці W-6 все повино бути готове для випуску релізу» — when W-6
ends, v3.1.0 is ready to ship: the plugin route (S-094), the documentation (S-095) and the queue's tickets done.

The number is the Arbiter's: W-5 is closed in skill (v3.0.65); TCC's `W-5 · v0.1.46` is still open and is not this
wave. The version waits for the milestone; the plan is v3.1.0 with TCC v1.1.0 (hub #220).

The pool at the start, recorded, not diagnosed:
- S-094 — the plugin catalog to v3.1.0;
- S-095 — the documentation brought to the release's state, the translations with it (after the Advisor works on the new connection, #234);
- the queue `to:skill`: #233 TCC-045 (the method's DSP sheet joins a channel to its ledger), #234 HUB-071 (agy through
  ADC; the Arbiter put it here on 2026-10-02), #236 TCC-046 (a reviewer run named for a CLI can still bill an API);
- outside the skill, before the tag: hub #220 (the minor-pair rule and its check); TCC v1.1.0 pins v3.1.0 the same day;
- S-017's walk on the Passat after AYA 17.10 — not walked by the release, it moves to 3.2.x (2026-10-01).

Each finding that arrives becomes a pool item here (S-096 onward), or stays a bus ticket. On the Arbiter's «збір
закінчено» the milestone `W-6 · v3.1.0` opens and each item becomes an issue on it with the four assessment lines;
nothing is built before his `ok` on that task. Resume: `hub/bin/role skill --resume 205e26fb-aa4b-4093-abf7-2fec0b06a86b`.

## S-092 · v3.1.0 is its own wave, W-6: the collection opens after TCC v0.1.46

**Status**: done 2026-10-02 · the collection opened the same day, before TCC v0.1.46, on the Arbiter's «відкривай W-6»: S-093 · was: deferred 2026-10-02 · the Arbiter: the W-6 collection opens after TCC v0.1.46 is released, with its findings in the pool; it comes back when that tag is out

What v3.1.0 still needs on the skill's side (the Arbiter asked on 2026-10-02 whether TCC's readiness is enough):
the plugin catalog — `.claude-plugin/marketplace.json` still points at `2.x` / 2.8.3, and how a plugin install gets
the tools and the signature check is unsolved; the README/FAQ pass for the release, with the translations brought to
it. Outside the skill: hub #220 (the minor-pair rule and its check, before the tag) and TCC v1.1.0 pinning v3.1.0 on
the same day. Hub #234 (HUB-071, agy through ADC: the reviewer channel strips `AGY_ADC_AUTH`, so `doctor --model gemini-3.8-flash-high` fails «authentication failed or timed out», checked 2026-10-02) waits for W-6 too — the Arbiter, 2026-10-02: «Чекати W-6»; until codex's limit ends on 2026-10-20 a Critic round goes to the clipboard. S-017 does not hold the release: not walked on the Passat by then, it moves to 3.2.x (the Arbiter,
2026-10-01). The order proposed: collection → milestone `W-6 · v3.1.0` → one branch, one PR → a candidate
`beta-v3.1.0-rc1` run on the Mac and the VM (the plugin path is new) → the skill's tag, the catalog with it → TCC
re-pins and tags v1.1.0.

## S-091 · A driver's side is the one `_` read as `-`; the old `D_` prefix is refused (hub #232 TCC-044)

**Status**: done 2026-10-02 · v3.0.66 · `git tag --contains fd89466` → v3.0.66 (signed); `python3 skills/autosound-tuning/rew_tool/naming.py . selftest` → OK; hub #232 closed with the receipt to tcc · was: doing 2026-10-02 · branch `fix-tcc-044`, PR #115 · the Arbiter: «давай зробимо 232 і випустимо тег»

v3.0.65 read every `_` in a code as `-` (S-079), so tcc's real captures `D_L_7 (rta) …` and `D_L w+m_7 (rta) inv`
(cap_010, cap_013) became a channel `D-L`. The Arbiter, 2026-10-01: «це правило до драйвер-L/R і все». Built:
`canonical_code` reads only `<driver>_L/R`; any other `_` in a code is refused as before v3.0.65, and the `D_`
prefix is named in the refusal with the form the letter moved to (`L_D7 (rta)`), which the grammar does not read
either. Of the ticket's two options for `D_` — read it as `_Dnnn` or refuse it with a note — the refusal: the
Arbiter on 2026-09-29 called the prefixes a mistake and said the grammar was right to refuse them (tcc
TEST-FINDINGS 117), and reading `_Dnnn` needs the preset letter in the grammar, which is research's proposal
(AYA audit item 11), not decided. After the tag: tell tcc on #232, which re-pins and restores its two `D_L`
fixture tests.

## S-090 · `key move-shell`'s Windows half, run on the VM once TCC pins v3.0.65

**Status**: done 2026-10-03 · the W-6 candidate run on the Windows VM (rc2): a test value set with `setx GEMINI_API_KEY …`, then `autosound_ai.py key move-shell google --drop --yes` → «✓ HKCU\Environment: GEMINI_API_KEY прибрано; у сховищі ключів лишився свій (DPAPI)» · was: чекає 2026-10-01 · v3.0.65 · the Windows half of #110, to be run on the VM through TCC's key window once TCC pins v3.0.65 · was: open 2026-10-01 · pool (after the tag) · tcc's caveat when it said the skill can close W-5: the registry path of #110 was read, not run

`key move-shell <provider> [--drop]` on Windows reads and deletes the user environment's value through `winreg`;
the selftests run the profile-file half. To check on the VM through TCC's key window once TCC pins v3.0.65. A fault
there ships as v3.0.66; the tag is not held for it (tcc, 2026-10-01).

## S-089 · The installers print the code the app returned when the shortcuts were not created (hub #229)

**Status**: done 2026-10-01 · v3.0.65 · #113 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #113, `ok` (the Arbiter relaying TCC's ask) · built on `wave-2026-10-01-b`

TCC's half of the VM's shortcut failure logs the exit it chose (tcc#124); the installer's half prints it beside the
warning, so the next failure in the field names itself. Diagnostic only.

## S-088 · The feedback form and its response sheet in English

**Status**: done 2026-10-01 · v3.0.65 · #112; the form, the sheet and the skill's words in English; hub #231 to tcc · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #112, `ok` (the Arbiter: «давай переробимо на англійську (всі мови не потрібні)») · the form and the sheet changed the same day; the skill's words on `wave-2026-10-01-b`

The form, its confirmation message, the response sheet's file, tab and columns, and the skill's `FORM_KINDS`,
`FORM_IMPACTS`, `FORM_LABELS`. A client older than v3.0.65 sends the Ukrainian choices the form no longer lists, and
its report falls back to the clipboard. TCC follows when it pins v3.0.65 (a ticket to tcc).

## S-087 · The feedback form's sender becomes optional (hub #228, TCC-042)

**Status**: done 2026-10-01 · v3.0.65 · #111; the Google Form's question optional the same day · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #111, `ok` (the Arbiter: «знахідку 135 бери теж») · built on `wave-2026-10-01-b` (`703eab4`); the Google Form's question made optional by the Arbiter the same day

A tester who leaves no contact could not send through the form at all: TCC's dialog, `gates/side_effect.py`
`form_answers` and the form's own question all refused an empty «Від кого». TCC's finding 135.

## S-086 · `key move-shell` moves every export and always stores: TCC's key window needs one key and a drop-only form (hub #230, TCC-043)

**Status**: done 2026-10-01 · v3.0.65 · #110; the Windows half waits in S-090 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #110, `ok` (the Arbiter: «У W-5, до тега») · built on `wave-2026-10-01-b` (`6d9ac4c`); the Windows half (the registry) read, not run

From TCC's finding 127 and its W-5 key window (tcc#117). The contract is on hub #230.

## S-085 · An automatically picked tag that is not release-shaped installs unchecked

**Status**: done 2026-10-01 · v3.0.65 · #108 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #108, `ok` (the Arbiter: «Так, у W-5»); the Fable review of #101 found the same hole · was: pool (the next wave), found while building W-5 #101

Both installers take the newest tag matching `v3.*` (and the app's `v*`) by `sort -V`. A tag that is not
release-shaped (`v3.x`, `v0.x`) sorts newest, then passes `settled_by_name` as "not a release tag" and installs
with no signature check. TCC's own updater refuses such names (`_verdict_by_name`). Recorded, not diagnosed.

## S-084 · `session-close` run as a check wrote the close; the CONTINUE block was three versions behind (hub #227, TCC-041)

**Status**: done 2026-10-01 · v3.0.65 · #107 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #107, `ok` (the Arbiter, 2026-10-01) · hub #227 from tcc (its finding 131); the Arbiter: everything found goes into W-5

A generator session on the Windows VM ran `process.py session-close` as a check and it appended `session_closed`; the
`▶️ CONTINUE` block named `v_010` with the ledger at `v_013`. TCC calls `session-close` itself on the way out, so its
behaviour stays (`docs/PLAN-W-5.md`).

## S-083 · A reviewer model pinned in a critic-env outranks the model the run asked for (hub #226, TCC-040)

**Status**: done 2026-10-01 · v3.0.65 · #106 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #106, `ok` (the Arbiter, 2026-10-01) · hub #226 from tcc (its finding 130); the Arbiter: everything found goes into W-5

TCC's footer pick (`GEMINI_CRITIC_MODEL`) lost twice on the Windows VM: to the machine critic-env's
`AUTOSOUND_CRITIC_MODEL` + `AUTOSOUND_CRITIC_PROVIDER`, then to the project's `.critic-env`. The plan: `--model` /
`--provider` per run (`docs/PLAN-W-5.md`).

## S-082 · A fragile driver's inherited Fs: a warning before the sweep, not a refusal (hub #225, TCC-039)

**Status**: done 2026-10-01 · v3.0.65 · #102 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #102 (review) · hub #225 from tcc; the Arbiter at TCC's pre-release walk: «Тікет скілу: попередження»

`gates/presweep_safety.py` refuses the sweep when a tweeter's or mid's Fs is `origin: inherited`. The Arbiter's rule
(2026-09-17): a carried Fs is a warning only; HPF ≥ 1.1 × Fs at ≥ 24 dB/oct stays a refusal. Since TCC v0.1.45 a
copied project carries the Fs by default, so every copied project with a tweeter meets the refusal. Recorded, not
diagnosed; the asks are in the ticket.

## S-081 · The installers verify the method's tag signature and install TCC's tag unchecked (hub #224, TCC-038)

**Status**: done 2026-10-01 · v3.0.65 · #101; verified live on the VM and two Macs (✓ v0.1.45 is signed by TCC's author) · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #101 (review) · hub #224 from tcc (its finding 120); the Arbiter: «У W-5, тікетом скілу»

On the Mac, v0.1.45's install line printed `✓ installed` for the app and nothing about a signature: «а чому він не
пише що поставив підписаний тег ТСС? на скілу так писав». Both installers `verify-tag` the method's tag and install
TCC's with uv as is; TCC's tags are signed from v0.1.45 with the same key. Recorded, not diagnosed; the asks are in
the ticket.

## S-080 · Improving an existing tune: the skill speaks with two voices

**Status**: done 2026-10-01 · v3.0.65 · #105: one voice, virtual-first.md «Two ways in» · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #105 with S-017 (review) · found answering the Arbiter's question at the release-prep review («як зараз відпрацює скіл, якщо взяти готову машину, ввести налаштування і попросити аналіз і покращення?»)

`phases/phase_-1_intake.md` (the "One way in" note) and `phases/virtual-first.md` say improving somebody else's tune
is not a route the method lays out (the ruling of 2026-09-09) and forbid a shortened phase order.
`core/project-intake.md` ("Also pick the MODE here") offers exactly that mode: «improving an existing tune
(−1 → 3 → 4, no new solos)». Its "Level 0" (a light-touch fine-tune from the current measurement) sits beside both.
Which one a session follows depends on which file it reads first. Recorded, not diagnosed; S-017 is the feature
itself and stays deferred.

## S-079 · Channel names: read both `w-L` and `w_L`; `-` is the right one

**Status**: done 2026-10-01 · v3.0.65 · #103 (and the Fable review's three ledger-key edges, 67642ea) · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #103 (review) · the Arbiter, answering hub #196: «розуміти обидві назви. правільна "-", коли в назві при замірах зустрічаєтсья "_" міняти на "-"»

The Passat's `project.json` carries six channels whose id (`w_L`) differs from the code (`w-L`); that split refused
the Phase-0 gate on 2026-09-19 (hub #196, to car). The Arbiter's rule: the tools understand both notations, the right
one is the hyphen, and an underscore met in a capture's name is turned into a hyphen. Recorded, not diagnosed.

## S-078 · Translations uk/de/pl brought to the English text

**Status**: done 2026-10-01 · v3.0.65 · #104 · was: open 2026-10-01 · **W-5 · v3.0.65**, issue #104 (review) · the Arbiter at the release-prep review: in W-5, not just before v3.1.0

Twelve files: `README`, `FAQ`, `listening-cheat-sheet`, `test-tracks` in uk, de, pl. By commit date none is older
than its English source today. Translations go through the Advisor (`autosound_ai.py ask`); the session checks the
structure: headings, commands, version numbers.

## S-077 · W-5 is collecting: findings go to this pool, the milestone opens when the list is complete

**Status**: done 2026-10-01 · v3.0.65 · W-5 released: twelve issues (#101–#108, #110–#113) and the milestone closed with the signed tag on `8bb400f` (promotes `beta-v3.0.65-rc3`); rc1 run on the Windows VM and two Macs, rc2 on the VM; hub #224–#228 and #230 closed with receipts; #229, #231 wait on tcc · was: open 2026-10-01 · built on `wave-2026-10-01` (eight tasks, #101–#108; `docs/PLAN-W-5.md`, "Built"); waiting for the Arbiter's installer runs on the VM and the Mac before the tag · was: collection closed on the Arbiter's «збір закінчено»: milestone `W-5 · v3.0.65` (#5) opened with #101–#105, each with the four assessment lines · all five `ok` (the Arbiter, 2026-10-01), and the build waits: «почекай йти в розробку від ТСС можуть бути додаткові тікети, або будь готовий їх додати по ходу роботи, бо вони з поточного релізу» — a ticket from tcc that arrives joins this milestone as an issue · #106 (hub #226) and #107 (hub #227) joined, `ok` the same day: all seven `ok`, the build still waits for his word · the plan: `docs/PLAN-W-5.md` (2026-10-01) · was: opened on the Arbiter's word («відкривай веху W-5», then «я мав на увазі не milestone а збір»)

The number is read: no open `W-…` milestone in skill or tcc, both closed at W-4, so W-5. The version waits for the
milestone: hub #220's deferral (2026-09-27) puts a W-5 before v3.1.0, which reads as a patch, `v3.0.65`.

At the start of the collection: queue `to:skill` 0; open issues in this repo 0 (#26 deferred to 3.2); hub #113
deferred to `skill-v3.1.0`. The TCC half S-076 waited on has landed: hub #221 and #217 in TCC `v0.1.45`, #219 and #83
closed; hub #220 (the minor pair) stays deferred.

Each finding becomes a pool item here (S-078 onward), recorded, not diagnosed. When he says the list is complete, the
milestone opens and each item becomes an issue on it with the four assessment lines; nothing is built before his
`ok` on that task. Resume: `hub/bin/role skill --resume f8702763-06da-4ecc-9fd9-da0ad7d871a4`.

**Release-prep review, 2026-10-01** (the Arbiter, item by item over everything not closed):
- W-5 is a patch, `v3.0.65`; v3.1.0 after it. Hub #220 (the minor pair) stays deferred.
- The full live session (`RELEASE-PLAN-3.1.0.md` step 6) is struck: «не потрібна».
- Translations uk/de/pl: in W-5 (S-078).
- The plugin catalog moves to v3.1.0 with the release; how the plugin path gets the tools and the signature check is
  3.1.0's work, not W-5's.
- S-059's third case: run in W-5's test.
- Hub #156 (the Helix bench) after AYA 17.10; hub #215 (the scene ladder) stays with research.
- Hub #196 (the Passat's channel names): the skill reads both notations, `-` is the right one (S-079, W-5).
- Hub #113 (PAS-005, learning to listen): all three parts after v3.1.0.
- S-021 after the 3.1.x line, with a new car; S-055 after AYA; S-001 stays deferred.
- S-017 (the existing-tune route) in v3.1.0's scope, walked on the Passat after AYA; S-080 is answered by its route
  document. Skill #26 (Workflow) stays a 3.2.x candidate.

## S-076 · Waiting on TCC and the run before its release; the hub does its part

**Status**: done 2026-10-01 · TCC's half landed: hub #221 and #217 in TCC `v0.1.45`, #219 and #83 closed; the next step is W-5's collection (S-077), hub #220 stays deferred · was: open 2026-09-29 · nothing in work on the skill's side

The Arbiter (2026-09-29): «чекаємо на ТСС і прогон до релізу. Хаб відпрацьовує свою частину». TCC builds its half
against v3.0.64: hub #221 (the skill through `upkeep.py clone` and `libs`, the update window's text), #217
(`keep-local`), #219 (the tools row), #83 (its own signed tags). The hub: #84 (the ledger checks the signature), #220
(the minor in both products). When TCC's release candidate is ready, the run before its release comes; the skill's
next step (v3.1.0 with TCC v1.1.0, `docs/RELEASE-PLAN-3.1.0.md`) waits for that. Resume:
`hub/bin/role skill --resume 8abdabc5-2f9d-4878-8185-4b741a41804e`.

## S-075 · The skill updated from TCC to v3.0.64, checked on the VM

**Status**: done 2026-09-29 · on the VM (the one updated to rc2 by the terminal), TCC's «Оновити Скіл» ran with no window and asked to reopen; then `upkeep.py status` → `skill: 6d6a987` (v3.0.64, a bare sha as expected), omp 18.4.3, gh 2.101.0, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2; TCC shows «Скіл 3.0.64 — актуальна». In that PowerShell window `python3` did nothing (the Store alias, S-016): the full path to `~\.local\bin\python3.exe` ran it

The Arbiter (2026-09-29): «скіл оновлюється з ТСС і я не бачу терміналу який це робить. треба там теж перевірити».
TCC v0.1.44 moves the clone itself (bare `git fetch` + checkout; no signature check, no local-change handling, no
tools or libraries; that is tcc's work in hub #221, #217, #219), and it sees release tags only, so this could be
checked only after `v3.0.64`. After the button, on the VM, one line:
`python3 $HOME\.claude\skills\autosound-tuning\scripts\upkeep.py status` -- the file exists only on v3.0.64; its
`skill:` line has to name commit `6d6a987` (a bare sha is expected: TCC stores no tag, skill #92 / hub #221).

## S-074 · W-4 · v3.0.64: released

**Status**: done 2026-09-29 · `v3.0.64` signed and pushed on `6d6a987` (promotes `beta-v3.0.64-rc2`); 13 issues and the milestone closed; hub #82 #213 #219 closed · was: open 2026-09-29 · PR #100 green, merged `--ff-only` (`main` = `32b2d7c`); `beta-v3.0.64-rc1` signed and pushed (a fresh clone verifies against the pinned key)

rc1 was refused on the VM although its signature was good: PowerShell 5.1 dropped git's stderr under
`SilentlyContinue` (`acd86f1`, and `installer-consistency.py` now fails on it). rc2 verified on the VM and two Macs;
on the Mac the tools step updated claude, omp and gh the way each was installed.

All 13 W-4 issues built (`docs/PLAN-W-4.md`, "Built"). Git on this Mac now signs with `~/.ssh/id_ed25519` (the Arbiter's
OK, 2026-09-29). Waiting on his runs of the candidate, which exercise #99 (a real signature), #91 (a clone with a local
change), #96 (the output text), #97 (the tools question) and #98 (`--upgrade`):
- VM, one line: `& ([scriptblock]::Create((irm https://raw.githubusercontent.com/ayukhno/autosound-tuning-skill/beta-v3.0.64-rc1/install.ps1))) -SkillRef beta-v3.0.64-rc1 -Log "$HOME\Downloads\тест\w4-rc1-install.txt"`
- Mac: `curl -fsSL https://raw.githubusercontent.com/ayukhno/autosound-tuning-skill/beta-v3.0.64-rc1/install.sh | bash -s -- --skill-ref beta-v3.0.64-rc1 2>&1 | tee ~/Downloads/тест/w4-rc1-mac.txt`

Then: `scripts/tag-check.sh v3.0.64`, `git tag -s v3.0.64`, push; close the 13 issues and the milestone with the tag; close
hub #213 and #219 with the tag (and tell tcc on #219 and #217); merge this TODO commit into `main` only AFTER the tag
(a commit on `main` between the candidate and the release is not bookkeeping, and the hub refuses the release then).
Resume: `hub/bin/role skill --resume 8abdabc5-2f9d-4878-8185-4b741a41804e`.

## S-073 · Next: W-4's collection continues; the build starts on the Arbiter's word that it is closed

**Status**: done 2026-09-29 · the Arbiter closed the collection («Збір W-4 закрито — будувати»); built on `wave-2026-09-29`, see S-074 · was: open 2026-09-27

W-4 · v3.0.64 holds 13 issues, all `ok` (#70 #71 #89–#99); still collection (S-069). When he closes it: one branch
`wave-…` for W-4, the plan, then the work; #99 (signed tags) needs his signing key set in git on this Mac and a run on
the Windows VM and the Mac before the tag. After W-4: `v3.1.0` with TCC `v1.1.0` (hub #220). Resume:
`hub/bin/role skill --resume 954f3e15-eb8e-4d09-aca1-b9295c7ee53b`.

## S-069 · W-4 · v3.0.64 is collecting: the Arbiter's `ok`, task by task

**Status**: done 2026-10-01 · W-4 released as `v3.0.64`, its 13 issues and the milestone closed (S-074) · was: open 2026-09-27 · opened on the Arbiter's word («відкрий віху»); tcc had no open wave, so the number is max+1 · all `ok` (the Arbiter: «можеш на всі поставити ок, але ще не робимо - збираємо»): still collecting, nothing built until he closes the collection

Thirteen issues, each with the four assessment lines: #99 (hub #82 HUB-031, signed tags, back from deferred on his word «давай W-4 випустимо вже з підписом»), #98 (S-072, the libraries), #97 (hub #219 TCC-035, the installed tools never update), #96 (S-071, `ok`), #95 (S-070), #89 (hub #213 TCC-033, the ledger), #90 (S-062), #91 (S-064),
#92 (S-065), #93 (S-066), #94 (S-068), #70 (S-057), #71. Every task carries `ok`, and still nothing is built until he says the collection is closed; a task
he drops goes back to the pool. More findings may still come: record them here and on the milestone.

A fresh install at v3.0.63 on a new Windows arm64 VM ran clean (the Arbiter, 2026-09-27: «все ок»). It answers tcc's F-088,
relayed as hub #218 SKL-057.

Decided on 2026-09-27: after W-4, skill `v3.1.0` with TCC `v1.1.0`; the minor moves in both together, patches stay
per product («згоден з мінором повністю. і тег - не синхронні теж згоден»). It reopens `WAVES.md` §3.1; sent to the
hub to record as hub #220 SKL-058. Hub #84 (HUB-033, the tag ledger checks the signature) brought back from deferred into
the hub's queue on his word («передай»), to come with #99. The run's closing line names Gemini Pro (High) as the critic, so #71 now covers both
installers (`install.ps1:1464`, `install.sh:1444`).

## S-072 · numpy, scipy, matplotlib: a fresh install gets the newest, an updated machine keeps its first ones

**Status**: done 2026-10-01 · issue #98 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #98 (collection) · the Arbiter: «оновлення вже буде на старих бібліотеках? не дуже добре»

`requirements.txt` has lower bounds only; the installers run `pip install -r` without `--upgrade`; TCC's «Оновити Скіл»
does not touch them. CI tests the newest numpy and scipy (unpinned by decision), no matplotlib. So an updated machine
runs on a set nobody tested. Ask: an update brings them to what CI tests, in the same path as #97.

## S-071 · Installer output: a source line twice, `::` in the sign-in prompts, a heading that contradicts its list

**Status**: done 2026-10-01 · issue #96 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #96, `ok` (the Arbiter: «так - наведи порядок»); built with the wave

From the Arbiter's fresh-install run of `install.ps1` v3.0.63: «the official installer, claude.ai/install.ps1» printed
twice (uv and agy too), `s = later:: s` (the prompt's `:` plus `Read-Host`'s own), and «Already on this machine:» over a
list where every row says `will install`. Both installers; the lines are named on #96.

## S-070 · README's install section: the version in the line reads as the version installed, and the options are unclear

**Status**: done 2026-10-01 · issue #95 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #95 (collection) · the Arbiter reading the README

The Arbiter: «в readme в частині інсталяції жестко зашита версія, чому не останній тег, як робить ТСС? і зовсім не
зрозуміло як додати опції установки.» The tag in the URL pins only the installer script (hub #81 HUB-030, 2026-09-06);
the installer installs the newest `v3.*` tag, and `releases/latest` still answers `v2.8.3`. The README says none of
it, and its options are one sentence plus two wrapper forms. On GitHub the Windows option line is cut at the right edge, so
its flag is off-screen («в реадмі не видно що строчка довга»). Changing the pin itself reverses HUB-030: his call.

## S-068 · TCC's update window on the Mac prints the whole command, and the one line that matters is last

**Status**: done 2026-10-01 · issue #94 closed with `W-4 · v3.0.64`, released in `v3.0.64` (S-074) · was: open 2026-09-27 · **W-4 · v3.0.64**, issue #94 (collection) · tcc's side; one ticket to tcc with S-065

TCC's self-update opens a Terminal window, and zsh echoes the whole command it types (`echo 'Close TCC now — …'; while
kill -0 <pid> …; uv tool install --python 3.12 --upgrade "autosound-tcc[gui,claude] @ git+…@v0.1.44"; echo; echo 'Done —
start TCC again.'`). The line the user needs, «Close TCC now — this window is waiting for it, then it will update.», is
last and lost under it. The Arbiter: «при оновленні ТСС на маку видає досить довгий промт замість однієї важливої
(останньої) строки. можемо заховати зайве?» The text lives in tcc `src/autosound_tcc/core/updates.py`.

## S-060 · W-3 · v3.0.62 is collecting: pick up the collection with him

**Status**: done 2026-09-26 · **v3.0.62 released** (`cd004e9`, PR #86 merged by `--ff-only`, tag pushed); 22 issues on W-3 closed with the milestone; hub #203 #204 #205 #206 #208 closed with the tag · was: open 2026-09-24 · the session stopped on «добраніч» · the wave is still COLLECTING, nothing is built;
the collection is over (the Arbiter, 2026-09-26): `ok` on 22 issues, #70 and #71 back to the pool · was: 24 issues, all assessed, `ok` on #24 only

Where it stands: the milestone `W-3 · v3.0.62` holds #60, #61, #64 and #24, and S-056 and S-057 ride the wave
(`docs/PLAN-W-3.md`). Decided at the review: `docs/` folders by kind (#61), the five-line verdict shape (S-057),
translations through the Advisor (#24). A draft of #60 (Claude and Codex prompts on stdin, Codex's `-o` answer file)
is parked as a local stash on the author's Mac, `W-3 draft for #60 …`; it is not pushed, and #60 records what it does.

Next: ask him what else goes into the collection. Build only on his explicit word ("робимо", "до зеленого PR").

**2026-09-24:** collected #65, #66 (the Passat project's issues), #67 (hub #203 TCC-029), #68 (hub #204 TCC-030),
#69 (S-056), #70 (S-057), #71 (the Gemini Pro refusal, found at #24). All 11 issues on the milestone carry the four
assessment lines; the hub tickets name their issues. Next: the collection goes on (his word, 24.09: «ми ще збираємо —
це означає реєстрація нових проблем»): each new problem becomes an issue on W-3 with its assessment. His OK, task by
task, is asked only after he says the collection is over.

**2026-09-24, later — from his work on the Passat project (screenshots of TCC):** #72 one plan step, two labels
(2.8 vs 2d) · #73 Phase 2's plan too big, analyse and cut · #74 a proposal left as files, `apply.propose` skipped ·
#75 a capture series announced with no list · #77 his rule behind #74/#75: a DSP configuration is born yellow, a
measurement is a `cap_NNN` round with a per-driver list, closed against REW whatever captured it, in all three modes ·
#78 a round's list ordered by setup (tripod sweep vs seated RTA), one switch · #79 four columns: Solo/Group × sw/rta ·
#80 "if you have time" captures go into the list · #81 `scene_presets` drops pairs silently on `m_L` registry keys ·
#82 its ladder degenerates. #66 decided by him: accept `-` as inversion in any chain (`L w-m+tw`), side first; his
naming grammar is quoted in #66. (#76 does not exist: a GitHub error ate the number.)

**2026-09-26 — the bus queue to:skill:** #83 (hub #205 TCC-031: the round carries no grouping of its own, and
the glossary keeps `r-L`/`r-R` active while the registry has them off; the rest of the ticket is held by #75, #77–#80) ·
#84 (hub #206 RES-019: `project_seed.py` names the wrong source project) · #85 (hub #208 RES-021: the API's fixed 120 s,
the API model id carried to the CLI, `ask` missing from the usage text). Hub #203 and #204 were already #67 and #68.

**2026-09-26, the review:** he closed the collection and went through the tasks. `ok` on #77 #74 #75 #83 (the round
rule), #78 #80 #79 #72 (the round's list and view), #68 #85 #60 (the reviewer channel), #69 #66 #81 #82 (numbers,
names, scene presets), #73 #61 #65 (bigger; #65 its text part only, suggestions 1, 2, 4), #64 #67 #84 (small); #24 had
it. Back to the pool: #70 (S-057) and #71 (Gemini Pro in README/FAQ, found at #24).

**2026-09-26, later:** the plan's "how" is written for every `ok` issue (`c2b3114`); the six small ones are built
(#84 #67 #64 #68 #66 #81, commits in `docs/PLAN-W-3.md`). #64 still needs one run on the Windows VM. Fable is
asked for before #77 and #73 (the Arbiter offered it, 26.09).

**2026-09-26, later still:** the reviewer channel is built — #85 `eccd6e9`, #60 `0436376` (the stash is applied and
dropped). Two VM runs are owed before the release: #64 (TCC running / closed) and #60 (one review through Claude, one
through Codex).

#72 built too (`9bad5d9`).

**2026-09-26, on Fable — the round group is built** (#77 #74 #75 #78 #79 #80 #83, one commit): the rule in `SKILL.md`,
`capture-start --plan/--start/--optional/--phase`, the round's `groups`/`optional`/`setup`, `capture-close` against REW
(`reconcile_captures`), four columns and `order_by_setup`/`place_in_groups` in `naming.py`, `Glossary.for_project`
following the project's channel rows, `apply.py propose/attest` CLI, `contract.py` naming an `eq-delta.json` newer than
HEAD. Hub #205 answered (asks 2, 3); SKL-054 (hub #214) to tcc for TCC Control's half. TCC's `wave-0.1.44` already reads
a round's `groups`.

**2026-09-26, later:** #82 `048d959` · #69 `6b7f1e1` · #65 `8ab9133` (text part) · #61 `90d312b` built; SKL-055 (hub #215)
to research on the ladder's floor. #73: the analysis is written (`docs/W-3-PHASE2-ANALYSIS.md`, `0de1fad`) and waits for
his word on the four cuts and the step-naming rule. Everything with `ok` is built except #73's text changes.

**2026-09-26, evening:** #73 built on his word (four steps, the naming rule, the path marks). Every `ok` task of W-3
is built; the full selftest set is green (82 checks, ruff clean).

Bookkeeping `f6c29d8` (pins, `plugin.json`, `## [v3.0.62]` with its Upgrading notes); `tag-check.sh v3.0.62` OK on the
repo's half. **PR #86** opened 2026-09-26, CI on it.

**VM runs, 2026-09-26 22:48–22:57 (the Arbiter, Windows VM, files in `~/Downloads/тест/w3-*.txt`):** #64 — with TCC open
the installer prints only "Autosound TCC is running … left as it is" (no size line); with it closed, "about 700 MB",
`version v0.1.43`, "OK installed". #60 — a 9 KB `ask` package through `codex exec -` answered "OK" (`gpt-5.6-terra`,
`REVIEW_ROUTE: cli`); through `claude -p` on stdin the answer came back too (`sonnet`, `REVIEW_ROUTE: cli`; the model
declined to answer a filler-padded package with a bare "OK" and said why — its judgement of the test text, not the
channel). Found on the way: a `.critic-env` in the working folder and `%APPDATA%\autosound\critic-env` win over the
environment, as designed, so a one-off vendor switch needs a folder without one.

**Released 2026-09-26:** `main` fast-forwarded to `cd004e9`, CI green (PR #86 and the push to `main`), `tag-check.sh` 4/4
and the hub preflight 14/14, tag `v3.0.62` pushed; the tag's CI attaches the engine builds to its release. Open after
it, not the skill's: hub #214 SKL-054 (TCC Control's half of the round rule, to tcc), hub #215 SKL-055 (the ladder's
floor, to research). In the pool: S-062 (red mojibake in PowerShell 5), #70 (S-057), #71.

Next: nothing in work. Resume:
`hub/bin/role skill --resume e458cb47-2e5b-4aa5-b5f8-448c47410551`.

## S-059 · v3.0.61's TCC upgrade path, run on the Windows VM

**Status**: waiting 2026-10-01 · the third case runs in W-5's test (the Arbiter, release-prep review): on the VM, update TCC with its own button, then run the install line once · was: waiting 2026-09-23 · two of three cases run by the Arbiter on the Windows VM at v3.0.61: running → "Autosound TCC is running … left as it is" and Checking "was here before and was not upgraded", the app still starting; closed → "OK installed", the app starting at 0.1.43. The third (a launcher TCC's own updater put there) waits for TCC's next in-app update · from skill #62, fixed in v3.0.61 (`git -C skill tag --contains c4fc023` → `v3.0.61`)

Two runs of the install line on the VM, the same one-liner at v3.0.61:
1. **With TCC running.** Expected: "Autosound TCC is running, so its files are in use… left as it is", and in
   Checking "was here before and was not upgraded". The app still starts afterwards.
2. **With TCC closed.** Expected: "OK installed". TCC is uv's now, so there is no `--force`.
The not-owned case (a launcher TCC's own updater put there) comes back by itself after the next in-app update of
TCC. Then run the install line once: expected "the app's launcher here was not put there by uv … replacing it",
then "OK installed", and the app starts.

## S-058 · The reviewer key through TCC on the other MacBook

**Status**: done 2026-09-23 · the Arbiter moved the key through TCC's menu (v0.1.43, hub #197), and a critic call from TCC answered in 69 s, where on 19.09 the same call came back empty (his report, TCC's own session line) · was: ready 2026-09-23

The Arbiter wants the key checked through TCC, since TCC is where "the key in ~/.zshrc is not seen" came from.
On this MacBook the move is done and checked (`key status`: keystore, AQ., 53; `doctor`: the key is live).
On the other one, after TCC's release: update the skill to `v3.0.60` or later, then in a NEW Terminal tab run
`autosound_ai.py key status`, then `key move-shell` (or `key set google`). Close any editor holding `~/.zshrc` first:
nano saving an older buffer put the key back here once. Then open TCC from the Dock and check that its reviewer
indicator reads the keystore (#197). Run one review. Until TCC's release, its own vendored skill reads the key only
from `critic-env`, so the key stays there for that TCC.

## S-054 · W-2 · v3.0.60: released

**Status**: done 2026-09-23 · `git -C skill tag --contains 03ba97c` → `v3.0.60`; PR #59 merged `--ff-only`, `scripts/tag-check.sh v3.0.60` → all 4 checks passed (the channel 14/14); milestone `W-2 · v3.0.60` closed with its 9 issues; hub #185 #186 #187 #192 #195 #199 #200 #201 closed with their proof lines · **left, his steps:** S-020 (the Windows VM run at v3.0.60), S-021 (the passenger-seat project on the Passat), the car role's hub #196; TCC's halves ride hub #197 #198 · was: waiting 2026-09-23

**Due when:** he is back. In this order:
1. **The decisions log first** (his word: «завтра почнемо з принятих тобою рішень»): `docs/W-2-DECISIONS.md`. Row 33 is reverted. Rows 34 and 44 were answered 23.09 (row 46: a desk result is evidence, and the car verifies several changes at once). Row 41 was never a real question: the method already sets a junction's phase from sweeps and checks the sum with RTA (`docs/RESEARCH-2026-09-23-junction-alignment-measurement.md`). **The rows the session marked (8, 18, 39, 40) were answered 23.09 and are built**: the CLI wait grows with the job (8); levels are always the DSP's, and an amp gain he turns is recorded (18); the min-phase verdict is settled from the sources (39, research note; its real-data check is S-055); with no crossover type set, an LR24 base goes on the front (40). His second point on row 8, the reviewer's key, is researched (`docs/RESEARCH-2026-09-23-reviewer-keys.md`). On his choice it is built in W-2: `autosound_ai.py key set|status|rm|move-shell`, the Keychain and DPAPI. TCC's half is hub #197. **The whole log was reviewed with him on 23.09** (rows 1–46); follow-ups are S-055, S-056 and S-057. His word for the merge and the tag came the same day.
2. **The merge and the tag**, on his word: `git merge --ff-only` into `main`, push, `scripts/tag-check.sh v3.0.60`, the tag. Then close the milestone and the issues it names, and close hub #178/#185/#186/#187/#192/#195 with the tag as the proof line.
3. **His two runs**: S-020 (the Windows VM, no .NET SDK: the README one-liner at v3.0.60, then `resonalyze_engine.py smoke`, then `-NoEngine`), and S-021 (a passenger-seat project on the Passat, Phase −1 → the trade-off front).
4. **The car role's half**: hub #196 (the Passat's ids, its gain step `0.1`).
