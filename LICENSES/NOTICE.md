# Licenses & Notice

License map for this repository:

- Primary license at the root (`LICENSE`): Creative Commons Attribution-ShareAlike 4.0 International — applies to documentation, methods, case studies, .md and .html files, and any material not explicitly marked otherwise.

- Code and executable scripts: `LICENSE-CODE` (MIT License) — applies to source code and executable scripts (.py, .sh, and similar) in `skills/autosound-tuning/rew_tool/`, `skills/autosound-tuning/scripts/`, `skills/autosound-tuning/evals/`, and elsewhere in the repository, unless a specific file states otherwise.

## Third-party assets

Third-party resources (icons, external target curves, data) with their own licenses are listed here:

- `assets/icons/roadmap.svg` — the `route` icon from [Lucide](https://lucide.dev) (stroke color changed to `#888888`), used under the ISC License:

  > ISC License
  >
  > Copyright (c) 2026 Lucide Icons and Contributors
  >
  > Permission to use, copy, modify, and/or distribute this software for any purpose
  > with or without fee is hereby granted, provided that the above copyright notice
  > and this permission notice appear in all copies.
  >
  > THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
  > REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
  > FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
  > INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
  > OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER
  > TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF
  > THIS SOFTWARE.

- **[Resonalyze](https://github.com/DIMOSUS/Resonalyze) by DIMOSUS — parts of this method's DSP
  maths follow that project's logic**, and three modules are direct ports of it. Resonalyze is a
  Virtual DSP for car audio; where it and this method answer the same question, the answer here is
  **its** answer, written fresh in numpy rather than re-derived — deliberately, so that a tuner who
  moves between the two tools does not get two different numbers for one filter. The debt is
  larger than the three files below: this method's junction vocabulary and its reading of a virtual
  crossover both start there (`references/tooling/resonalyze-virtual-dsp.md`), and the exchange has
  run both ways — the Helix phase-control law was measured on our bench and implemented by
  Resonalyze's author from that data (DIMOSUS/Resonalyze#88), and we then ported his
  implementation back.

  - `skills/autosound-tuning/rew_tool/dsp_math.py` — the junction **sum-loss metric** (`sum_loss`,
    `sum_loss_score`, `align_sum_loss`) is a Python port of the *definition* in
    `dsp/VirtualCrossoverAnalysis.cs` at commit `56b07c8` (`DetailedLoss`, `SumLossCurve`,
    `MeasureJunctionSpectrum`, `DipExcessPenaltyWeight`, `MinBinAmplitudeRatio`,
    `SumLossLevelGateDb`): the formula and its constants, with the deviations declared in the
    file's header.
  - `skills/autosound-tuning/rew_tool/phase_rotation.py` — the HELIX channel **phase control**
    (`realize`, `rotation_at`, `solve_corner`, `snap_to_grid`, the step / range / Q / ceiling
    constants) is a port of `dsp/PhaseRotationControl.cs` at commit `bc957c8`; the biquad it
    evaluates is this repo's own `apf2_response`, and the deviations are declared in the file's
    header.
  - `skills/autosound-tuning/rew_tool/windows.py` — **group delay through the FDW**
    (`windowed_group_delay`) follows the *definition* in `docs/specs/fdw-group-delay.md` §2 at commit
    `23f2e70` (Resonalyze #186): the energy arrival τ = Re[T·conj(H)]/|H|² inside the window, not the
    slope of the windowed phase. Written fresh in numpy on this module's own FDW.
  - `vendor/Resonalyze` — the Resonalyze fork `ayukhno/Resonalyze` as a git submodule, pinned to a commit
    (`b0ce9fb`, equal to the upstream's `main` on 2026-09-17), so Phase 1 can **call** its Auto crossover and
    Auto delay rather than re-derive them. Nothing of it is copied into this tree except what follows.
  - `engines/resonalyze/` — the C# wrapper around those engines. `WindowReplica.cs`, `Model.cs`, `Shims.cs` and
    parts of `JunctionStage.cs` are **copied** from the Virtual DSP window's classes (`source/Tools/VirtualCrossover/`,
    `source/Measurements/`, `source/Integration/AgentBridge/`) at that commit, each method naming its origin, because the window's work around
    the engines sits in WinForms classes that cannot be compiled here; eight WinForms-free files are compiled
    unchanged out of the submodule. Each file's header lists what it copies or calls and the deviations, and
    `scripts/upstream-drift.py` watches every one of them.

  Resonalyze is used under the MIT License:

  > Copyright (c) 2023 dimosus
  >
  > Permission is hereby granted, free of charge, to any person obtaining a copy
  > of this software and associated documentation files (the "Software"), to deal
  > in the Software without restriction, including without limitation the rights
  > to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  > copies of the Software, and to permit persons to whom the Software is
  > furnished to do so, subject to the following conditions:
  >
  > The above copyright notice and this permission notice shall be included in all
  > copies or substantial portions of the Software.
  >
  > THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
  > IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
  > FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
  > AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
  > LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
  > OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
  > SOFTWARE.

  Each such port names its upstream file and commit in a header line (`upstream: dsp/X.cs @ sha`)
  so drift against the upstream can be checked.

- `skills/autosound-tuning/rew_tool/testdata/helix-bench/` — ten measured curves of a Helix DSP
  Ultra S (crossovers BW24 / LR24 at 460 Hz, BE36 at 1 kHz, LR36 at 8 kHz, each with its set's
  bypass reference) and the 32 fitted cases of its phase control: the author's own electrical bench
  captures of that processor (2026-08-31 .. 2026-09-05), kept verbatim and published under the
  **Creative Commons Attribution 4.0 International** licence (CC BY 4.0,
  <https://creativecommons.org/licenses/by/4.0/>). They are the fixtures behind the hardware half
  of `dsp_math` and `phase_rotation`'s selftests (`testdata/helix-bench/README.md` says what each
  decides and how it is read).

- `skills/autosound-tuning/knowledge/dsp/profiles/mosconi-pico-6-8-2.json`, `rew_tool/mosconi_gladen.py`,
  `rew_tool/mosconi_pr.py` and the sample preset `rew_tool/testdata/mosconi-pr/example_pico682.PR15` (shipped
  byte for byte, the one file of his that is) — **Mosconi / Gladen
  filter model and the PICO 6/8-2 profile contributed by [Widar1979](https://github.com/Widar1979)**
  ([issue #214](https://github.com/ayukhno/autosound-tuning-skill/issues/214)). The contributor
  granted MIT for code and CC BY-SA 4.0 for texts. Our files are written from his values (rates,
  ranges, steps, filter families), not copied from his files or his sentences.

- `skills/autosound-tuning/rew_tool/jl_vx5proj/FORMAT.md` and the sample projects in
  `rew_tool/testdata/jl-vx5proj/` (shipped byte for byte) — **the JL Audio VX700/5 project file
  description and samples, from the author, Konstantin.** The reader and the profile are written from it.

Notes:
- If you include third-party content in a contribution, state its source and license in the PR description.
- Derivative works of the documentation must remain under CC BY-SA 4.0 (ShareAlike).
