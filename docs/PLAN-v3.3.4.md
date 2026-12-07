# PLAN v3.3.4 · JL Audio VX700/5: profile and a read-only `.vx5proj` reader (hub #351, RES-028)

The Arbiter's decision, 2026-12-07: hub #351 is **urgent**, built as its own patch v3.3.4 outside a wave milestone
(W-14 is in its collection). **Status: plan only, nothing built.** Branch `patch-2026-12-07` when the build starts,
without the engine (the PR carries `Engine: none`). Item `docs/TODO.md` S-139 tracks it.

After a `/clear`: read this file, hub #351 (`gh issue view 351 --repo ayukhno/autosound-hub`) and the study
`research/docs/JL-VX700-5-VX5PROJ-2026-11-26.md` (research tree, `~/dev/autosound/research`). Mirror the Mosconi reader
(`docs/PLAN-v3.3.3.md` items 10-12, `rew_tool/mosconi_pr.py`, `knowledge/dsp/readers.json`): same verbs, same shapes.

## The Arbiter's answers to the ticket (2026-12-07)

1. **Open questions are settled by defaults, not left open:**
   - effects to switch off before measuring: **none by default**; what the project teaches later goes into the profile;
   - filter shapes (peak Q convention, shelf slope/Q, crossover legs): **the standard shape for each filter type**;
   - when a measurement does not match the prediction, the skill **asks**, and offers the owner a measurement of
     the unit in the session (loopback or a near-field check) to settle it. The profile names this route in its
     `_open_questions`; nothing waits on the contributor.
   - low shelf = band Index 0: unconfirmed, treated the same way (default, then ask on a mismatch).
2. **Level offset** (hub #351 ask 2, «+12 dB»): the file stores `Level_Trim` from −30 to 0; TüN's screen shows the same
   setting from −18 to +12. Screen value = file value + 12 dB. The skill speaks in the screen's numbers (what the owner
   types), so the reader adds 12 when it reads and compare-file compares in screen numbers.
3. **Never write a `.vx5proj`**; the contributor's write procedure is not shipped and not retold. Yes.
4. **The description and both samples ship as the author's information**: no licence line on them (no CC BY-SA in
   NOTICE, the files or the CHANGELOG). The description's parenthesis crediting the Arbiter is dropped.
5. **Credit in English to the author, Konstantin**: CHANGELOG entry, `LICENSES/NOTICE.md`, the reader's `CREDIT` line,
   the release notes.

## Scope

| # | what | risk | who builds | review |
|---|---|---|---|---|
| 1 | **Reference and fixtures**: copy byte for byte from `research/raw/jl-vx700-5/` the description (the 2026-12-01 one; the 11-24 one is superseded, not shipped) to `knowledge/dsp/jl-vx700-5-vx5proj.md` (parenthesis dropped), the TüN-saved file to `rew_tool/testdata/jl-vx5proj/VX700-5-tun-native-distances.vx5proj` (sha256 `a0fd73c6…1bccb`, checked after copy) and the sample to the same folder as the structure fixture. **Before shipping, read the description and grep both samples for a user path, name or e-mail** (the same check as the V EIGHT save in v3.3.3 item 9). The write procedure is cut from the shipped description | text, data | the session | read-through |
| 2 | **Profile** `knowledge/dsp/profiles/jl-audio-vx700-5.json` from the ticket's list (outputs analog 0-4, pre_out 0-1, spdif 0-1; EQ 10 bands, 20 Hz-20 kHz, Q 0.25-50, −30…+6 dB, band 9 the high shelf; crossover 10 Hz-20 kHz, Off / 6 / LR 12, 24, 48 / BW 12, 18, 24, 36, 48; all-pass 10 Hz-20 kHz, Q 0-10; delay total ≤ 20.21 ms at 96 kHz, step 10 samples; distance step 0.357 cm; level −18…+12 on screen). `_open_questions` in the form of answer 1. `list_bundled()` offers it; `dsp_profile.py --selftest` and the profiles' schema check hold it | ordinary code (data) | opus · medium | group seats |
| 3 | **Reader** `rew_tool/jl_vx5proj.py`, its own library, read-only, stdlib XML only (`defusedxml`-style care: no entity expansion, no network). `read` (text, `--json`), `CREDIT`, `WARNING`. Rules: distances in inches → cm; `Max_Distance_CM` = 0 → the max from the preset's own channels; total delay = `Extra_Delay + (max − own)/c`, c = 343 m/s, checked on the 96 kHz grid; EQ as a set of (f, gain, Q), band 9 apart when `High_Shelf="1"`; presets matched by name, not `Preset_Id`; Valet (`4294967295`) skipped; level +12 dB; a total over 20.21 ms flagged «clamped by the DSP». A file with another `Device_Type` refused, saying why. Selftest on both fixtures: the delay table of the study reproduced to the sample | reader seam, feature | opus · high, test first | a task review |
| 4 | **Registration and verbs**: `readers.json` gains `jl_vx5proj` (family JL Audio, pattern `.vx5proj`, model `vx_700_5` checked); `readers.py --selftest` holds it to the code; `compare-file` reads a `.vx5proj` against the journal's version (the save check); `attest --from-file` writes the same `source_file` record as for `.pct6` / `.PR15`; `propose --from-file` banks a version from the file (what the reader cannot map stays `unknown`, kept from the base and named). CONTRACT items 13-15 name the extension | contract seam, data write | item 3's implementer, after it (the same files as v3.3.3 items 10-12) | the same task review |
| 5 | **Texts**: `references/core/capabilities.md`, `references/tooling/rew-tool-docs.md`, `CHANGELOG.md` `## [v3.3.4]` with the credit, `LICENSES/NOTICE.md` (the author's information, credit to Konstantin, no licence line); `scripts/selftests.txt` gains the reader | text | the session | `docs-check` |

Never written: a `.vx5proj` writer, a write recipe, an "export to TüN" verb. A test asserts the reader opens the file
read-only and no verb writes that extension.

The final branch review: Opus (`/pr-review-toolkit:review-pr code errors tests`); no `Risk: high` code beyond item 4,
which has its task review.

## Cost

Five items; three builds (2, 3+4 together, 5 by the session). Roughly 2-3 h of session time with two Opus agents and
one task review + one final review. Locally only the changed modules' selftests, `scripts/docs-check.py`,
`scripts/tool-docs-check.py`, `rew_tool/capabilities.py --selftest`, `scripts/reading-cost.py`,
`uvx ruff@0.12.0 check .` — no full suite on the Mac.

## CI and the release

- The branch is pushed for the state; a work branch runs no CI on push.
- **One PR, its full run once, only on the Arbiter's OK** (the run is the full suite on every system; it is what
  proves the reader on Windows). The bookkeeping commit (CHANGELOG index, plugin.json, installers' version,
  install.cmd's PS1URL, front-page install lines, statuses) before the PR, the candidate cut before it.
- Then `git merge --ff-only`, push `main`, `./scripts/tag-check.sh v3.3.4`, `git tag -s v3.3.4 -m v3.3.4`, push the
  tag; after `engine-binaries`, `gh release edit v3.3.4 --prerelease=false --latest`, the credit in the notes.
- hub #351 closed on the bus after the tag, with the command that shows the reader in the release.
