# PLAN v3.3.4 · JL Audio VX700/5: profile and a read-only `.vx5proj` reader (hub #351, RES-028)

The Arbiter's decision, 2026-12-07: hub #351 is **urgent**, built as its own patch v3.3.4 outside a wave milestone
(W-14 is in its collection). **Status: plan revised 2026-12-08 after Fable's review; nothing built; the planning is
closed (the Arbiter's word).** Branch `patch-2026-12-07` when the build starts, without the engine (the PR carries
`Engine: none`). Item `docs/TODO.md` S-139 tracks it. TCC's half: hub #352 (SKL-094, `to:tcc`).

After a `/clear`: read this file, hub #351 (`gh issue view 351 --repo ayukhno/autosound-hub`) and the study
`research/docs/JL-VX700-5-VX5PROJ-2026-11-26.md` (research tree, `~/dev/autosound/research`). Mirror the Mosconi reader
(`docs/PLAN-v3.3.3.md` items 9-12, `rew_tool/mosconi_pr.py`, `knowledge/dsp/readers.json`): same verbs, same shapes.
Fable's review scripts: `/private/tmp/claude-502/s/979338628426/scratchpad/rev/` (scratch, may be gone).

## The Arbiter's decisions (2026-12-07, 2026-12-08)

1. **Open questions are settled by defaults:** no effects switched off by default (later, what the project teaches);
   the standard shape for each filter type; on a mismatch between prediction and measurement the skill asks and
   offers the owner a measurement of the unit in the session. The low shelf (band 0) is handled the same way.
2. **Level:** the file stores −30…0, TüN's screen shows −18…+12: screen = file + 12 dB. The skill speaks in the
   screen's numbers.
3. **Never write a `.vx5proj`**; the contributor's write procedure is neither shipped nor retold.
4. **The description and both samples ship as the author's information**, no licence line anywhere.
5. **Credit in English to the author, Konstantin.**
6. **The file's preset is always asked for** (2026-12-08). No guess, never `Is_Current`.
7. **A delay off the 96 kHz grid is taken to the nearest sample** (2026-12-08), and the reader says it rounded.
8. **Item 4 stays one item** with one review (2026-12-08).

## The format rules the reader implements (checked by Fable on the TüN-saved file)

- XML, `Device_Type="vx_700_5"`; another device type is refused, saying why. Parsed with no entity expansion and no
  network.
- **Presets**: matched by `Name`, never by `Preset_Id` (TüN renumbers); Valet (`4294967295`) skipped.
- **Distance**: stored in inches, whole steps of 9/64 inch (one sample at 96 kHz, i.e. 342.9 m/s).
  Geometric samples = `round(inches × 64/9)`; `Max_Distance_CM` is 0 everywhere, so Nmax comes from the preset's
  own channels.
- **Delay**: total samples = `Extra_Delay × 96 + (Nmax − Nown)`; off-grid values rounded to the nearest sample
  (decision 7), with a note; the limit is 1940 samples (20.2083 ms) and a total above it is flagged «clamped by the
  DSP». The held step is 1/96 ms; the arrow step in TüN is 10 samples. The comparison tolerance is half a sample.
- **EQ**: 10 bands per channel, compared as a set, paired by type and frequency, never by index (TüN re-sorts).
  `High_Shelf="1"` → band 9 is the high shelf; `Low_Shelf="1"` → band 0 is the low shelf (unconfirmed default,
  decision 1; the fixture has it live at −8 and −12 dB). Skipped and named: `Freq=0`/`Q=0` bands, `Enabled="0"`,
  all-pass values while the all-pass is off, an output with no mixer input.
- **Level**: screen = `Level_Trim` + 12 dB; not on a 0.5 dB grid (the file holds −18.6, −14.4).

## Channel mapping

**Which speaker sits on which output is the intake interview's** (the Arbiter, 2026-12-08), as for every DSP: the
project's `slot` names the profile's row, the person says what is on it. The profile only lists the outputs the
file holds. In the TüN-saved file the per-output settings (crossover, EQ, delay, level, the owner's names `R hi`,
`R low`, `L low`, `L hi`, `Sub`) sit on `Output` nodes. The author's description: nine outputs, `analog` 0-4
the five amplified outputs, `pre_out` 0-1 the RCA pre-outs, `spdif` 0-1 the digital outputs (unused in the fixture);
the inputs are separate nodes (6 analog + S/PDIF L/R), not rows. So the profile's outputs are nine:

| row id | file |
|---|---|
| `Analog 1` … `Analog 5` | `analog` 0 … 4 (amplified) |
| `Pre-out 1`, `Pre-out 2` | `pre_out` 0, 1 (RCA) |
| `S/PDIF out 1`, `S/PDIF out 2` | `spdif` 0, 1 (digital) |

What TüN calls these on screen is not known: an `_open_questions`
entry says to ask the person only when it matters to them. The owner's names in the file are shown beside the
row, never used to map. A selftest: slot `Analog 4` reaches `analog` 3 (`L hi` in the fixture).

## Scope

| # | what | risk | who builds | review |
|---|---|---|---|---|
| 1 | **Reference and fixtures.** The two samples to `rew_tool/testdata/jl-vx5proj/` byte for byte (the TüN-saved file sha256 `a0fd73c6…1bccb`, checked after copy; the other a structure fixture); `.gitattributes` gains `*.vx5proj -text`. The description (2026-12-01) goes **beside the reader**, `rew_tool/jl_vx5proj/FORMAT.md`, not into `knowledge/dsp/` (intake lists that shelf and reads it as instruction). **Edited, not byte for byte** (done 2026-12-08, `rew_tool/jl_vx5proj/FORMAT.md`; the container's write notes cut too): **everything about writing a file is removed, with no trace** (the Arbiter, 2026-12-08: the method does not write a DSP file, so the skill must not see it): lines 3-4 (the licence), 7-9 rewritten as "learned by reading real project files" with only the `[read]` and `[measured]` marks, 14-17 (ElementTree write notes), 66-70 (copy and delete preset recipes), 174-190 ("Writing safely"), every remaining `[written]` mark turned into what it says about the file, and the parenthesis crediting the Arbiter. No line says anything was removed; the first line is "From the author, Konstantin." Both samples were checked clean (no path, name or e-mail) | text, data | the session | read-through: `grep -niE "writ|ElementTree|CC BY|licen"` on the result finds nothing |
| 2 | **Profile** `knowledge/dsp/profiles/jl-audio-vx700-5.json`, written fresh (not copied from Mosconi's, whose `sources` carry CC BY-SA): nine outputs as the mapping table; EQ 10 bands, 20 Hz-20 kHz, Q 0.25-50, −30…+6 dB, band 9 high shelf, band 0 low shelf; crossover 10 Hz-20 kHz, Off / 6 / LR 12, 24, 48 / BW 12, 18, 24, 36, 48; all-pass 10 Hz-20 kHz, Q 0-10; delay `step_ms` 1/96, total ≤ 20.2083 ms; distance step 0.357 cm; level −18…+12 (screen). `_open_questions`: decision 1's defaults and route, the low shelf, TüN's screen names for the outputs (ask the person when it matters), `Target` and `Sensitivity`. `list_bundled()` offers it; `dsp_profile.py --selftest` holds it | ordinary code (data) | opus · medium | group seats |
| 3 | **Reader** `rew_tool/jl_vx5proj/` (its own library, read-only): `read` (text, `--json`) with the presets' names, `CREDIT`, `WARNING` and `WARNING_UK` (the Ukrainian through the Advisor, `autosound_ai.py ask`; `NO_READER_WARNING_UK` updated the same way). The format rules above. Selftest on both fixtures against independent anchors: file −14.5 = screen −2.5; totals 15.47 / 16.46 / 14.29 / 17.08 / 13.75 / 3.61 ms; the two off-grid delays of the structure sample rounded with a note | reader seam, feature | opus · high, test first | one task review, with item 4 |
| 4 | **The seam.** `readers.json` gains `jl_vx5proj` (family JL Audio, pattern `.vx5proj`, model `vx_700_5` with `checked_model: false`, a new `model_code` value for `Device_Type`, `other_models.read: false` — the first such; CONTRACT 15's "true for both" sentence corrected). `readers.py`'s two-reader branches (`_module`, `_own_models`, `_shipped`, `_probe_other`, `TESTDATA`) take a third; the other-model probe changes `Device_Type` in memory, never writes a file. **The file's preset** (decision 6): a new option `--file-preset NAME` on `compare-file`, `attest --from-file` and `propose --from-file`; without it, on a file with more than one preset, a refusal with exit code 4, `error.kind: file_preset` and `file_presets: [names]` in `--json`; a name not in the file the same refusal. CONTRACT 13 and 14 gain the option, the code and the keys (an addition). `compare-file` reads against the journal (the save check); `attest --from-file` writes the same `source_file` record as for `.pct6` / `.PR15` (`file.saved` from `Mod_Date`, date only, said so; `provenance.kind` named; `state/schema.md:209` updated); `propose --from-file` banks a version through `propose` (the one door), what is not mapped kept from the base and named. Proof: compare-file of the banked version against the same file and preset has no `differs`. A test asserts no verb writes a `.vx5proj` and the reader opens it read-only | contract seam, data write | item 3's implementer, after it, opus · high, test first | item 3's task review |
| 5 | **Texts**: `references/core/capabilities.md`, `references/tooling/rew-tool-docs.md`, `CHANGELOG.md` `## [v3.3.4]` with the credit, `LICENSES/NOTICE.md` (the author's information, credit to Konstantin, no licence line); `scripts/selftests.txt` gains the reader | text | the session | `docs-check` |

Never written: a `.vx5proj` writer, a write recipe, an "export to TüN" verb.

The final branch review: Opus (`/pr-review-toolkit:review-pr code errors tests`).

## Cost

Five items; builds: item 2 (opus · medium), items 3+4 (opus · high, one implementer in sequence), items 1 and 5 by
the session. The Mosconi equivalent was about 1,300 lines plus selftests and a fix round: **about 4-6 h** of session
time, two Opus implementers, one task review, the group seats on item 2, one final review. Locally only the changed
modules' selftests, `scripts/docs-check.py`, `scripts/tool-docs-check.py`, `rew_tool/capabilities.py --selftest`,
`scripts/reading-cost.py`, `encoding-check`, `selftest-reach-check`, `contract-guard`, `uvx ruff@0.12.0 check .` —
no full suite on the Mac.

## CI and the release

- The branch is pushed for the state; a work branch runs no CI on push.
- **One PR, its full run once, only on the Arbiter's OK** (the full suite on every system; it is what proves the
  reader on Windows). The bookkeeping commit (CHANGELOG index, plugin.json, installers' version, install.cmd's PS1URL,
  front-page install lines, statuses) before the PR, the candidate cut before it.
- Then `git merge --ff-only`, push `main`, `./scripts/tag-check.sh v3.3.4`, `git tag -s v3.3.4 -m v3.3.4`, push the
  tag; after `engine-binaries`, `gh release edit v3.3.4 --prerelease=false --latest`, the credit in the notes.
- hub #351 closed on the bus after the tag, with the command that shows the reader in the release; #352 told the
  release is out.
