# JL Audio VX700/5 — TüN project file (`.vx5proj`)

From the author, Konstantin.

What we know about the file the JL Audio TüN app saves for the VX700/5 (`Device_Type="vx_700_5"`),
learned by reading real project files, 2026-08 to 2026-11. Every rule below is marked **[read]**
(seen in files or in TüN's screens) or **[measured]** (confirmed acoustically).

## Container

- Plain XML, UTF-8, starts with `<!DOCTYPE vx_xml>` then a single root `<VXAllData>`. **[read]**
- 1-space indentation, `<Tag a="b"/>`. **[read]**
- Numbers are stored as full doubles (`62.400001525878906`, `-6.0200000000000005`). **[read]**
- Non-ASCII output names (Cyrillic) are stored as-is in UTF-8. **[read]**

## Tree

```
VXAllData
├─ Device_Type          Device_Type="vx_700_5"
├─ Project              name, Date, Mod_Date, installer/make/model/owner/notes, Power_On_Delay,
│                       Brightness, Illumination_Type, Smaart_Targets_Fname (absolute path to a .jltarg)
├─ Presets
│  ├─ Valet             ID="4294967295" Is_Enabled
│  ├─ Enabled
│  │  └─ Preset ×N      ID, Name, Color, Notes, Is_Current="1" (one of them), Visual_Mode, Volume_Mode
│  └─ Disabled
├─ Inputs
│  ├─ Input ×8          Class normal|spdif, Local_Index, Name  (6 analog + S/PDIF L/R)
│  └─ Input_Setts ×(N+1) Preset_Id, Marine └─ Sens Index Sensitivity
├─ Outputs
│  └─ Output ×9         Class analog|pre_out|spdif, Local_Index, Name, Target, Bridge
│     └─ Settings ×(N+1)  per preset: crossover, delay, polarity, level, all-pass  (see below)
├─ Equalizers
│  └─ Preset ×(N+1)     Preset_Id
│     └─ Equalizer ×9   Class, Local_Index, Enabled, Low_Shelf, High_Shelf, Linked, Trim
│        └─ Band ×10    Index 0-9, Freq, Gain, Q, Enabled
├─ Standalone_Data      Pd (opaque base64), User_Level, network_mode, offset_mode, signal_mode
└─ Mixers
   └─ Mixer ×9          Class, Local_Index
      ├─ Inputs └─ Input Class Local_Index └─ Settings Preset_Id Level Summing
      └─ Outputs └─ Output Class Local_Index └─ Settings Preset_Id  (no payload seen)
```

Channels on the VX700/5: `analog` 0-4 (the five amplified outputs), `pre_out` 0-1 (RCA
pre-outs), `spdif` 0-1. A channel is addressed by the pair **(Class, Local_Index)** everywhere —
outputs, equalizers and mixers use the same pair. **[read]**

## Presets — the part that bites

- **Every per-preset value lives in its own node carrying `Preset_Id`**, scattered across
  `Outputs`, `Equalizers`, `Mixers` and `Inputs/Input_Setts`. A preset is the set of all nodes
  with one `Preset_Id`. There is no single preset block. **[read]**
- `Preset_Id="4294967295"` (0xFFFFFFFF) is the Valet preset. It has nodes in Outputs, Equalizers
  and Input_Setts but none in mixer inputs. It is not one of the presets. **[read]**
- **TüN renumbers preset IDs** when presets are removed or reordered: the same preset can be ID 6
  in one save and ID 3 in the next. **Match presets by `Name`, never by ID.** **[read, repeatedly]**
- TüN shows names truncated to about 19 characters (`CHAMPION + FRONT SUB` displays as
  `CHAMPION + FRONT SU`). **[read]**
- No project we have holds more than **6** presets (159 files checked, 54 of them at exactly 6).
  Treat 6 as the limit until someone proves otherwise. **[read]**

## Output `Settings` (one per preset, under the named `Output`)

| Attribute | Meaning | Values seen |
|---|---|---|
| `High_Pass_Filter`, `High_Pass_Filter_Type` | HPF frequency, type | `off`, `bw_6` `bw_12` `bw_18` `bw_24` `bw_36` `bw_48`, `lr_12` `lr_24` `lr_48` |
| `Low_Pass_Filter`, `Low_Pass_Filter_Type` | LPF frequency, type | same set; `20000`+`off` = no LPF |
| `Level_Trim` | channel level, dB | **TüN's UI shows this + 12 dB** (file −14.5 = UI −2.5) |
| `Extra_Delay` | additional delay, ms | |
| `Distance` | speaker distance, **inches** (UI shows cm) | see delay rule below |
| `Positive` | polarity | `1` normal, `0` inverted |
| `All_Pass_Mode`, `All_Pass_F`, `All_Pass_Q` | 2nd-order all-pass | `off` / `independent` |
| `Link`, `Link_L2` | channel linking in the UI | |
| `fade_total`, `sub_total`, `subwoofer`, `front`, `rear`, `zone1`, `zone2` | fader/sub-level membership | 0/1 |

**Distance unit [read in the UI, 2026-12-01]:** the file stores **inches**, the UI shows cm, despite
the preset attribute being called `Max_Distance_CM`. One TüN-saved preset, five channels, file → UI
(it is `Preset 1` in `VX700-5-tun-native-distances.vx5proj`, saved by TüN itself and only stripped
of names, notes, path and `Pd` by text replacement, so TüN's own formatting is unchanged):
48.80 → 123.9 cm, 44.86 → 113.9, 39.37 → 100.0, 36.28 → 92.2, 33.47 → 85.0 (each × 2.54).

**Delay rule [read in the UI, measured]:** `Total = Extra_Delay + (max_distance − own_distance) / c`
with **c ≈ 343 m/s**. Distance *subtracts* delay. Same preset, Extra_Delay → UI total:

| Channel | Distance (UI) | Extra_Delay | Total shown | (max − own)/c at 343 m/s |
|---|---|---|---|---|
| R hi | 123.9 cm | 15.469 | 15.47 | 0 |
| R low | 113.9 | 16.167 | 16.46 | 0.29 |
| L low | 100.0 | 13.594 | 14.29 | 0.70 |
| L hi | 92.2 | 16.156 | 17.08 | 0.93 |
| Sub | 85.0 | 12.615 | 13.75 | 1.13 |
| pre-outs | 0.0 | 0 | 3.61 | 3.61 → c = 1.239 m / 3.61 ms ≈ 343 m/s |

Every relative-arrival table we built as `Distance/c + Extra_Delay` before finding this was wrong
for any channel with a non-zero distance.

**Delay grid [read]:** every `Extra_Delay` in our files is a whole number of samples at **96 kHz**
(15.469 ms = 1485, 6.0417 = 580, 4.1771 = 401). One distance step in the UI is 0.357 cm, the
distance sound travels in one sample at 96 kHz.

**Delay limit [read in the UI, measured]:** the UI limits the **total**, not `Extra_Delay`: with
3.61 ms coming from distance, `Extra_Delay` stopped at 16.59 ms, total 20.21 ms (about 1940
samples at 96 kHz). A file can carry more than that, and the DSP then clamps silently: when two
left channels went over and the right ones didn't, the image pulled hard left with nothing in the
file to say why.

## Limits and steps in the TüN UI [read in the UI, 2026-12-01]

TüN 2026 in VX700/5i simulation mode, on a TüN-saved project. Each limit was found by holding the
arrow key until the value stopped; typed entries go through an input mask that truncates (typing
`999` into Q gives `9,00`), so typing is not a way to find a limit.

| Control | Range | Arrow step | Typed resolution |
|---|---|---|---|
| EQ frequency | 20.0 Hz – 20 000 Hz | ×2^(1/6) (1/6 octave) | kept as typed |
| EQ Q | 0.25 – 50.00 | 0.25 | 0.01 |
| EQ gain | −30.0 – +6.0 dB | 0.5 dB | 0.1 dB |
| Crossover frequency | 10.0 Hz – 20 000 Hz | 1/6 octave | |
| Crossover type | Off, 6 dB, 12/24/48 dB L-R, 12/18/24/36/48 dB BW | | |
| Level trim | UI −18.0 – +12.0 dB = **file −30 – 0** | 0.5 dB | |
| Additional delay | 0 – total 20.21 ms (see above) | 0.104 ms (10 samples at 96 kHz) | 2 decimals shown |
| Speaker distance | 0 – at least 107 cm (max not reached) | 0.357 cm | |
| All-pass frequency | 10 Hz – 20 000 Hz | 1/6 octave | |
| All-pass Q | 0.00 – 10.00 | 0.25 | |

The UI shows a shelf toggle on the first and the last EQ row only. Whether the flag follows the
row or the band when the UI re-sorts was not tested.

**The UI re-sorts EQ bands by frequency** as soon as a band's frequency is edited, so a band's
row and `Index` can change under an edit. Files are often *not* in frequency order (see below),
so the sort happens on edit, not on save.

## Equalizers

- One `Equalizer` per channel per preset, always 10 `Band`s (Index 0-9). An unused band is a band
  with `Gain="0"`, not an absent one. **[read]**
- Bands are peaking filters. `High_Shelf="1"` makes **band Index 9** a high shelf, whatever its
  frequency: in 2192 of 2228 high-shelf EQs across 160 files, band 9 is *not* the highest band, so
  "the highest band becomes the shelf" is ruled out. `Low_Shelf="1"` is presumably band Index 0
  (in 975 of 1218 cases band 0 is not the lowest, same argument), not yet confirmed in the TüN UI.
  **[read]**
- Bands are **not** kept sorted by frequency (bands 0-8 ascending in 6852 of 8883 EQs). The same
  filter can sit at a different `Index` in two presets, so compare EQs as a set of (Freq, Gain, Q)
  per non-shelf band, and band 9 separately when a shelf is on. **[read]**

## Routing (Mixers)

- `Mixer (Class, Local_Index)` is the matrix column for that output. Its `Inputs/Input` children are
  the sources (`spdif` 0/1 = S/PDIF L/R; `normal` 0-5 = analog inputs). **[read]**
- **Routing is per preset by presence:** an input feeds the output in a given preset only if it
  has a `Settings Preset_Id=…` child. An output with no input `Settings` for a preset is silent in
  that preset. That is how a channel is "switched off" in some presets and not others. **[read]**
- `Level` is the source gain into the sum (`-6.02` when summing L+R into a mono sub). **[read]**

## Things we did not decode

- `Standalone_Data/@Pd` — opaque base64.
  It is **emptied in `VX700-5-sample.vx5proj`**, because it might hold a password; a real file has it.
- `Output/@Target` codes (`2` on the door/wideband outputs, `3` and `4` on the subs, `8` and `0` on
  unused) — they look like a speaker-type selector, unconfirmed.
- `Input_Setts/Sens/@Sensitivity` (`1`, `8`).
- `Mixers/Mixer/Outputs/Output` carries only `Settings Preset_Id` with no payload.
