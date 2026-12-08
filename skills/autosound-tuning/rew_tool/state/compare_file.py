"""One version of the journal against a saved `.pct6` (#218 T2) or a Mosconi `.PR15` (#219 T7, `_compare_pr` below):
`apply.py <project-dir> compare-file <version> FILE`.

Read only, everywhere: the file is opened for reading, hashed before it is read and after, and nothing is written --
not beside the file, not into the project, not into the journal. The contract is `rew_tool/CONTRACT.md` item 13.

What is compared and how:

* the file is read by `helix_pct6` (`read_pct6`, `interpret`); every value is compared by `helix_pct6.check`, one
  call for the whole version -- this module only says which path holds which of the version's values, and in what
  unit (`_PLAN` below);
* a channel row of the version reaches the file through `project.json`: its `slot` and the row's tier name the output
  the reader labels with that letter or number (tier `channels`: `Output <slot>`, on the V EIGHT `Amp Out` / `Line
  Out <slot>`) or `Virtual <slot>` (tier `virtual_channels`, only a channel PC-Tool shows). A row with no such output
  is `unknown`, and so is every visible output no row reaches;
* a value one side holds and the other does not record or decode is a row too, `unknown` with its reason, never a
  match and never dropped. A value the version leaves unstated is not read as its default: the version did not say
  it. `check`'s `missing` (the file holds no value at the path) is passed on as `unknown` with that reason;
* an EQ band is paired with the file's band in the slot its `i` names; a band with no `i` with the first band of the
  same type at the same frequency. A band of the version the file does not hold, and an active band of the file the
  version does not hold, differ: the file's EQ is decoded in full. A file band that is bypassed or neutral does
  nothing and is not reported unless the version names it.

Rows are `{parameter, channel, journal, file, result, category, reason, path}`, `result` in match / differs /
unknown, every audio row first. Format documented by amATFpct6.
"""

import hashlib
import importlib.util
import math
import os
import re
import sys

#: The shape's name and version, the value of the JSON's `contract` key (CONTRACT.md item 13).
CONTRACT = "compare-file.v1"
RESULTS = ("match", "differs", "unknown")
#: Audio first; the rest in the order `helix_pct6.compare` lists its categories.
CATEGORY_ORDER = ("audio", "system", "naming", "ui_state", "save_metadata", "structure", "unknown")
EXIT_COMPARED, EXIT_JOURNAL, EXIT_UNREADABLE, EXIT_CHANGED = 0, 1, 2, 3
#: A file of several presets (a `.vx5proj`) with none named, or a name it does not hold (CONTRACT.md item 13).
EXIT_FILE_PRESET = 4
#: A row's fields that are the journal's own bookkeeping, no setting of the DSP: not compared, said in item 13.
BOOKKEEPING = ("status", "eq_ptr", "tag")
_TIER_LABEL = {"channels": "Output", "virtual_channels": "Virtual"}
#: The layouts on which the preset settings' paths and meanings in a `.pct6` are checked (source levels, RealCenter,
#: Dynamic Bass, SubXpander, RTC and its curve, the BT selector and auto-switch). On any other model each is `unknown`,
#: never a match or a differs: on another checked layout -- the V EIGHT -- with `PRESET_ULTRA_S_ONLY`, on a model the
#: reader does not know (no layout) with `PRESET_MODEL_UNCHECKED` (final review B2).
PRESET_CHECKED_LAYOUTS = ("ultra-s",)
PRESET_ULTRA_S_ONLY = "this setting's place and meaning in the file are checked on the HELIX DSP ULTRA S only"
PRESET_MODEL_UNCHECKED = ("this model is not checked: the setting's place and meaning in the file are the HELIX DSP "
                          "ULTRA S's, which may not hold on it")


def preset_unchecked(device):
    """True for every model whose preset settings are not checked: all but the Ultra S's layout -- the V EIGHT, and a
    model the reader does not know (no layout)."""
    return (device or {}).get("layout") not in PRESET_CHECKED_LAYOUTS


def preset_reason(device):
    """Why a preset row of `device`'s file is `unknown` (`preset_unchecked`): an unknown model, or the V EIGHT's case."""
    return PRESET_MODEL_UNCHECKED if (device or {}).get("layout") is None else PRESET_ULTRA_S_ONLY


def _slot_order(slot):
    """A slot's sort key: numbers as numbers ("2" before "10"), then letters as they are."""
    return (0, int(slot), "") if slot.isdigit() else (1, 0, slot)


#: A delay of a model whose clock is not checked, the file stating none: its steps are not read as ms at an assumed rate.
CLOCK_ASSUMED = "the file states no clock and this model's is not checked: its delay steps are not read as ms at an " \
                "assumed 96 kHz"
_POLARITY = {"NORM": "0", "INV": "1"}
_POLARITY_BACK = {"0": "NORM", "1": "INV"}
#: The journal's EQ band types -> the file's codes (`helix_pct6.inventory.EQ_TYPES`).
_EQ_CODES = {"PK": 17, "LSH": 3, "HSH": 4, "APF1": 19, "APF2": 20}
_EQ_NAMES = {1: "Fine EQ", 3: "LSH", 4: "HSH", 17: "PK", 19: "APF1", 20: "APF2"}
_EQ_WITH_GAIN = ("PK", "LSH", "HSH")
#: The journal's crossover families -> the reader's family names (`helix_pct6.inventory.CROSSOVER_TYPES`).
_XO_FAMILY = {"LR": "Linkwitz", "BW": "Butterworth", "BE": "Bessel", "CH": "Chebyshev", "CHEBYSHEV": "Chebyshev",
              "SD": "Self-define", "SELF_DEFINED": "Self-define"}
#: Written as the profiles and the Mosconi reader spell the two (S-136.3); `_XO_FAMILY` above reads both spellings.
_XO_SHORT = {"Linkwitz": "LR", "Butterworth": "BW", "Bessel": "BE", "Chebyshev": "CHEBYSHEV", "Self-define": "SELF_DEFINED"}
#: Tolerances: exact to what PC-Tool shows, a Q to 0.005 (a shelf's 0.71 in the journal is the file's 0.707).
_TOL_DB, _TOL_HZ, _TOL_Q, _TOL_DEG = 0.005, 0.005, 0.005, 0.001
_RTC_KEY = re.compile(r"^([GVF])(START|STOP)([01])$")


def _siblings():
    """`rew_tool/siblings.py`, by its path: how this module reaches a sibling (skill #137).

    The same text in every module that loads a sibling -- only the `here` line differs with the file's folder;
    scripts/contract-guard.py holds the copies identical.
    """
    import hashlib
    import importlib.util
    here = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    name = "_autosound_" + hashlib.sha1(here.encode("utf-8")).hexdigest()[:8] + "_siblings"
    module = sys.modules.get(name)
    if module is None:
        spec = importlib.util.spec_from_file_location(name, os.path.join(here, "siblings.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        # Published only once it has run: a thread racing this first call never gets a half-run siblings.py.
        module = sys.modules.setdefault(name, module)
    return module


def _state():
    """`state/state.py`: the journal, one module object with the one `apply.py` imports."""
    return _siblings().load("state/state.py")


def _helix():
    """The `helix_pct6` package of this copy of the method, by its path: one package object per process. A copy already
    imported (`import helix_pct6`, its `__main__`) is adopted; otherwise it is loaded under a name tied to this copy,
    so its relative imports resolve inside it."""
    sib = _siblings()
    init = sib.path_of("helix_pct6/__init__.py")
    with sib._LOCK:
        found = sib.find_loaded(init)
        if found is not None:
            return found
        name = sib.module_name("helix_pct6")
        spec = importlib.util.spec_from_file_location(name, init, submodule_search_locations=[os.path.dirname(init)])
        if spec is None or spec.loader is None:
            raise ImportError(f"compare_file: {init} cannot be loaded")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            for key in [k for k in sys.modules if k == name or k.startswith(name + ".")]:
                sys.modules.pop(key, None)
            raise
        return module


def _sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------------------------------------------- the journal

def load_version(project_dir, version, preset=None):
    """`(version, snapshot)` of the project's journal, read only. `version` is `v_NNN` or `HEAD` (the slot's version:
    `preset`, else the active slot). Raises `ValueError` (a `SnapshotError` among them) for a version not there."""
    st = _state()
    root = os.path.join(project_dir, "state")
    layout = st.ledger_layout(root)
    if preset is None:
        preset = st.Registry(root).get_active()
    if not preset and (layout == "preset" or str(version).upper() == "HEAD"):
        raise ValueError(f"no active slot in {root} -- pass --preset")
    history = st.PresetHistory(root, preset or "", project_dir=project_dir)
    name = history.head() if str(version).upper() == "HEAD" else version
    if not name:
        raise ValueError(f"the slot {preset!r} holds no version in {root}")
    try:
        return name, history.load(name)
    except FileNotFoundError as exc:
        raise ValueError(f"no version {name!r} in {root}") from exc


# ---------------------------------------------------------------------------------------------------- the plan
# A planned row is a dict: parameter, channel, journal, and either `expect` ({path, expected, policy, tolerance}) with
# `show` (the file's raw value -> the journal's unit) -- compared by `helix_pct6.check` -- or a ready `result`, `file`,
# `reason`, `category`, `path` for a row nothing in the file can be compared with.

def _compared(parameter, channel, journal, path, expected, policy, show=None, tolerance=None, confirm=None):
    expect = {"path": path, "expected": expected, "policy": policy}
    if tolerance is not None:
        expect["tolerance"] = tolerance
    return {"parameter": parameter, "channel": channel, "journal": journal, "expect": expect, "show": show,
            "confirm": confirm}


def _said(parameter, channel, journal, file, result, reason, category=None, path=None):
    """A row built without `compare.check`. Its category is the one `check` would give its path; a row with no path
    is `audio`, except a preset setting other than a source level or the input gain, which is `system` (item 13)."""
    if category is None:
        if path is not None:
            category = _helix().compare.category(path)
        elif channel == "preset" and not (parameter.startswith("sources.") or parameter == "input_gain_db"):
            category = "system"
        else:
            category = "audio"
    return {"parameter": parameter, "channel": channel, "journal": journal, "file": file, "result": result,
            "reason": reason, "category": category, "path": path}


def _number(raw):
    try:
        return float(raw)
    except (TypeError, ValueError):
        return raw


def _leg_text(leg):
    """A crossover leg of the reader, as the file holds it."""
    if not leg or "position" not in leg:
        return None
    family = _XO_SHORT.get(leg.get("family"), "code %s" % leg.get("type_code"))
    if leg.get("state") == "off":
        return "OFF (stored: %s at %g Hz)" % (family, leg.get("frequency_hz") or 0)
    gain = _number(leg["raw"].get("G"))
    slope = (-gain + 0.0) if isinstance(gain, float) else gain
    text = "%s %s dB/oct at %g Hz" % (family, "%g" % slope if isinstance(slope, float) else slope,
                                     leg.get("frequency_hz") or 0)
    return text + " (bypassed)" if leg.get("state") == "bypassed" else text


def _band_text(band):
    """An EQ band of the reader, as the file holds it."""
    text = "%s %g Hz" % (_EQ_NAMES.get(band.get("type_code"), "code %s" % band.get("type_code")),
                         band.get("frequency_hz") or 0)
    if band.get("gain_db") is not None:
        text += " %+g dB" % band["gain_db"]
    if band.get("q_applies") and band.get("q") is not None:
        text += " Q%g" % band["q"]
    return text + (" (bypassed)" if band.get("bypass") else "")


def _channel_rows(code, tier, row, ch, base):
    """The planned rows of one channel row of the version against the reader's channel `ch` (its OC at `base`)."""
    out = []
    timing = ch["timing"][0] if ch.get("timing") else {}
    not_recorded = "the version does not record it"
    for field in sorted(row):
        if field in BOOKKEEPING or field in ("gain_db", "ta_ms", "polarity", "phase_deg", "mute", "off", "eq",
                                             "eq_bypass", "hp", "lp"):
            continue
        out.append(_said(field, code, row[field], None, "unknown", "a field this comparison does not know"))
    # level, delay, polarity
    if row.get("gain_db") is not None:
        out.append(_compared("gain_db", code, row["gain_db"], base + "/Vol[1]/@L", row["gain_db"], "db",
                             tolerance=_TOL_DB))
    else:
        out.append(_said("gain_db", code, None, ch["level"]["value"], "unknown", not_recorded, path=base + "/Vol[1]/@L"))
    delay = timing.get("delay") or {}
    if delay.get("clock_assumed"):
        out.append(_said("ta_ms", code, row.get("ta_ms"), None, "unknown", CLOCK_ASSUMED, path=base + "/T[1]/@T"))
    elif row.get("ta_ms") is not None:
        out.append(_compared("ta_ms", code, row["ta_ms"], base + "/T[1]/@T", row["ta_ms"], "display_delay_ms"))
    else:
        out.append(_said("ta_ms", code, None, delay.get("display_ms"), "unknown", not_recorded, path=base + "/T[1]/@T"))
    if row.get("polarity") in _POLARITY:
        out.append(_compared("polarity", code, row["polarity"], base + "/@CINV", _POLARITY[row["polarity"]], "raw",
                             show=_POLARITY_BACK.get))
    else:
        out.append(_said("polarity", code, row.get("polarity"), ch.get("polarity"), "unknown", not_recorded,
                         path=base + "/@CINV"))
    # phase: a value only where the version states one or the file's channel has the phase control
    if row.get("phase_deg") is not None:
        out.append(_compared("phase_deg", code, row["phase_deg"], base + "/T[1]/@P", row["phase_deg"], "number",
                             show=_number, tolerance=_TOL_DEG))
    elif timing.get("phase_mode") == "phase_adjustable":
        out.append(_said("phase_deg", code, None, timing.get("phase_degrees"), "unknown", not_recorded,
                         path=base + "/T[1]/@P"))
    # mute, and the switches the file does not decode or does not establish
    if row.get("mute") is not None:
        out.append(_compared("mute", code, row["mute"], base + "/@MT", "0" if row["mute"] else "1", "raw",
                             show={"0": True, "1": False}.get))
    else:
        out.append(_said("mute", code, None, ch.get("mute_on"), "unknown", not_recorded, path=base + "/@MT"))
    if row.get("off") is not None:
        out.append(_said("off", code, row["off"], None, "unknown", "the file decodes no such switch"))
    if row.get("eq_bypass") is not None:
        out.append(_compared("eq_bypass", code, row["eq_bypass"], base + "/@EqBy", "1" if row["eq_bypass"] else "0",
                             "raw", show={"0": False, "1": True}.get))
    # crossovers
    for leg in ("hp", "lp"):
        if leg not in row:
            continue
        side = "high_pass" if leg == "hp" else "low_pass"
        out += _leg_rows(code, leg, row[leg], ch.get(side), base, tier)
    out += _eq_rows(code, row, ch, base)
    return out


def _leg_rows(code, leg, want, have, base, tier):
    if tier != "channels" and want in (None, "OFF"):
        return []
    if not have or "position" not in have:
        file_side = "the file holds no %s filter for this channel" % ("high-pass" if leg == "hp" else "low-pass")
        return [_said(leg, code, want, None, "unknown", file_side, path=base)]
    path = base + "/Fil[%d]" % have["position"]
    if want in (None, "OFF"):
        return [_compared(leg + ".slope", code, "OFF", path + "/@G", 0, "number", tolerance=0.0,
                          show=lambda _raw, have=have: _leg_text(have))]
    direction = "HP" if leg == "hp" else "LP"
    family = _XO_FAMILY.get(str(want.get("type", "")).upper())
    codes = {(f, d): (c, conf) for c, (f, d, conf) in _CROSSOVER_TYPES().items()}
    found = codes.get((family, direction))
    rows = []
    if found is None:
        rows.append(_said(leg + ".type", code, want.get("type"), _XO_SHORT.get(have.get("family"), have.get("family")),
                          "unknown", "the file has no code for the type %r" % want.get("type"), path=path + "/@T"))
    else:
        type_code, confidence = found
        confirm = None if confidence == "confirmed" else (
            "the file's code for %s is documented, not confirmed on a saved file" % family)
        rows.append(_compared(leg + ".type", code, want.get("type"), path + "/@T", str(type_code), "raw",
                              show=lambda raw: _XO_SHORT.get(_CROSSOVER_TYPES().get(int(raw), (None,))[0], "code " + raw)
                              if str(raw).isdigit() else raw, confirm=confirm))
    if want.get("f") is not None:
        rows.append(_compared(leg + ".f", code, want["f"], path + "/@F", want["f"], "number", show=_number,
                              tolerance=_TOL_HZ))
    if _configured_off(want):
        # off with its corner kept: the type and the frequency above, and off is G = 0, as for an OFF leg
        rows.append(_compared(leg + ".slope", code, "OFF", path + "/@G", 0, "number", tolerance=0.0,
                              show=lambda _raw, have=have: _leg_text(have)))
    elif want.get("slope") is not None:
        rows.append(_compared(leg + ".slope", code, want["slope"], path + "/@G", -want["slope"], "number",
                              show=lambda raw: -_number(raw) if isinstance(_number(raw), float) else raw, tolerance=0.0))
    else:
        # PC-Tool keeps a leg's type and frequency when it is OFF: with no slope, the rows above say nothing of on/off
        rows.append(_said(leg + ".slope", code, None, _leg_text(have), "unknown", "the version records no slope",
                          path=path + "/@G"))
    rows.append(_compared(leg + ".bypass", code, False, path + "/@FilBy", "0", "raw", show={"0": False, "1": True}.get))
    return rows


def _CROSSOVER_TYPES():
    return _helix().inventory.CROSSOVER_TYPES


def _eq_rows(code, row, ch, base):
    slots = [f for f in ch.get("filters") or [] if f.get("role") == "eq"]
    by_position = {f["position"]: f for f in slots}
    # A band that does something, or may: configured, or of a type code the reader does not decode (state unknown).
    active = [f for f in slots if f.get("state") not in ("neutral", "bypassed")]
    if row.get("eq") is None:
        if not active:
            return []
        return [_said("eq", code, None, [_band_text(f) for f in active], "unknown",
                      "the version does not record this channel's EQ", path=base + "/Fil")]
    out, claimed, pairs = [], set(), []
    for band in row["eq"]:
        if band.get("i") is None:
            continue
        found = by_position.get(band["i"])
        if found is None:
            out.append(_said("eq[%s]" % band["i"], code, band, None, "unknown",
                             "the file holds no EQ band in slot %s" % band["i"], path=base + "/Fil"))
            continue
        claimed.add(band["i"])
        pairs.append((band, found))
    for band in row["eq"]:
        if band.get("i") is not None:
            continue
        want_code, bypass = _EQ_CODES.get(band.get("type")), bool(band.get("bypass"))
        candidates = [f for f in slots if f["position"] not in claimed and f.get("type_code") == want_code
                      and f.get("state") != "neutral" and f.get("frequency_hz") is not None
                      and abs(f["frequency_hz"] - float(band["f"])) <= _TOL_HZ]
        pick = next((f for f in candidates if f.get("bypass") == bypass), candidates[0] if candidates else None)
        if pick is None:
            out.append(_said("eq %s %g Hz" % (band.get("type"), band["f"]), code, band, None, "differs",
                             "the file holds no %s band at %g Hz" % (band.get("type"), band["f"])))
            continue
        claimed.add(pick["position"])
        pairs.append((band, pick))
    for band, found in sorted(pairs, key=lambda p: p[1]["position"]):
        name, path = "eq[%d]" % found["position"], base + "/Fil[%d]" % found["position"]
        btype = band.get("type")
        if btype in _EQ_CODES:
            out.append(_compared(name + ".type", code, btype, path + "/@T", str(_EQ_CODES[btype]), "raw",
                                 show=lambda raw: _EQ_NAMES.get(int(raw), "code " + raw) if str(raw).isdigit() else raw))
        else:
            out.append(_said(name + ".type", code, btype, _EQ_NAMES.get(found.get("type_code")), "unknown",
                             "the file has no code for the type %r" % btype, path=path + "/@T"))
        if found.get("type_code") not in _EQ_NAMES:
            # A type the reader does not decode: its frequency, gain and Q mean nothing known -- never a match.
            why = ("the file's band in slot %d is of type code %s, which this reader does not decode: its values are "
                   "not read" % (found["position"], found["raw"].get("T", "(none)")))
            for field, have, at in (("f", found.get("frequency_hz"), "/@F"), ("gain_db", found.get("gain_db"), "/@G"),
                                    ("q", found.get("q"), "/@Q")):
                if field == "f" or (field == "gain_db" and btype in _EQ_WITH_GAIN) or (field == "q" and btype != "APF1"):
                    out.append(_said("%s.%s" % (name, field), code, band.get(field), have, "unknown", why,
                                     path=path + at))
            out.append(_compared(name + ".bypass", code, bool(band.get("bypass")), path + "/@FilBy",
                                 "1" if band.get("bypass") else "0", "raw", show={"0": False, "1": True}.get))
            continue
        out.append(_compared(name + ".f", code, band["f"], path + "/@F", band["f"], "number", show=_number,
                             tolerance=_TOL_HZ))
        if btype in _EQ_WITH_GAIN:
            if band.get("gain_db") is not None:
                out.append(_compared(name + ".gain_db", code, band["gain_db"], path + "/@G", band["gain_db"], "number",
                                     show=_number, tolerance=_TOL_DB))
            else:
                out.append(_said(name + ".gain_db", code, None, found.get("gain_db"), "unknown",
                                 "the version records no gain for this band", path=path + "/@G"))
        if btype != "APF1":
            if band.get("q") is not None:
                out.append(_compared(name + ".q", code, band["q"], path + "/@Q", band["q"], "number", show=_number,
                                     tolerance=_TOL_Q))
            else:
                out.append(_said(name + ".q", code, None, _number(found["raw"].get("Q")), "unknown",
                                 "the version records no Q for this band", path=path + "/@Q"))
        out.append(_compared(name + ".bypass", code, bool(band.get("bypass")), path + "/@FilBy",
                             "1" if band.get("bypass") else "0", "raw", show={"0": False, "1": True}.get))
        if found.get("invert"):
            out.append(_said(name + ".invert", code, None, True, "unknown",
                             "the version cannot record an all-pass invert; the file's band is inverted",
                             path=path + "/@I"))
    for found in active:
        if found["position"] in claimed:
            continue
        path = base + "/Fil[%d]" % found["position"]
        text = _band_text(found)
        if found.get("state") != "configured":
            out.append(_said("eq[%d]" % found["position"], code, None, text, "unknown",
                             "the file holds a band of type code %s this reader does not decode"
                             % found["raw"].get("T", "(none)"), path=path + "/@T"))
            continue
        if found.get("type_code") in (19, 20):        # an all-pass turns phase at any gain: only a bypass stops it
            expect = (path + "/@FilBy", "1", "raw", None)
        else:
            expect = (path + "/@G", 0, "number", 0.0)
        planned = _compared("eq[%d]" % found["position"], code, None, expect[0], expect[1], expect[2],
                            show=lambda _raw, text=text: text, tolerance=expect[3])
        planned["note"] = "the version holds no such band"
        out.append(planned)
    return out


def _preset_rows(settings, values, root, stated_any):
    """The planned rows of the version's `preset_settings` against the file's system values (`values`: its flat
    paths). A field the version does not state is not read as its default: it is `unknown` where the file holds one."""
    st = _state()
    out = []
    not_stated = "the version does not state it (the journal reads it as %s)"

    def leaf(path):
        return st._preset_leaf(settings, path) if isinstance(settings, dict) else None

    def unstated(path, file_value, at, category="system"):
        default = st._PRESET_FIELDS[path][1]
        reason = not_stated % ("unknown" if default is None else repr(default))
        if not stated_any:
            reason = "the version records no preset settings"
        out.append(_said(path, "preset", None, file_value, "unknown", reason, category=category, path=at))

    def raw_at(path):
        return values.get(path)

    # input gain and the knob position: no value in the file to compare with
    if leaf("input_gain_db") is not None:
        out.append(_said("input_gain_db", "preset", leaf("input_gain_db"), None, "unknown",
                         "the file decodes no input gain"))
    if leaf("conductor.sub_lamps") is not None:
        out.append(_said("conductor.sub_lamps", "preset", leaf("conductor.sub_lamps"), None, "unknown",
                         "a knob's position is not stored in the file", category="system"))
    # source levels: the routing's OFFS per source (Main, HEC/AUX, Digital)
    route = root.find("Route")
    position = {}
    if route is not None:
        k = 0
        for child in route:
            if child.tag == "R":
                k += 1
                position.setdefault(child.get("AOM"), k)
    for source, aom in (("main", "1"), ("hec", "5"), ("digital", "9")):
        path = "sources." + source
        at = "/ATF/Route[1]/R[%d]/@OFFS" % position[aom] if aom in position else None
        if leaf(path) is not None:
            if at is None:
                out.append(_said(path, "preset", leaf(path), None, "unknown", "the file holds no route for this source"))
            else:
                out.append(_compared(path, "preset", leaf(path), at, leaf(path), "db", tolerance=_TOL_DB))
        elif at is not None and raw_at(at) is not None:
            linear = _number(raw_at(at))
            shown = None
            if isinstance(linear, float) and linear > 0:
                shown = round(20 * math.log10(linear), 4)
            unstated(path, shown, at, category="audio")
    # switches: (field, path, the raw value for ON, for OFF)
    switches = (("fx.realcenter", "/ATF/STX[1]/@CMOD", "1", "0"),
                ("fx.dynamic_bass", "/ATF/ABP[1]/@SWBP", "0", "1"),
                ("fx.subxpander", "/ATF/ABP[1]/@SWS", "0", "1"),
                ("rtc.on", "/ATF/MCV2[1]/@RTC_EN", "1", "0"))
    for path, at, on, off in switches:
        show = {on: True, off: False}.get
        if leaf(path) is not None:
            out.append(_compared(path, "preset", leaf(path), at, on if leaf(path) else off, "raw", show=show))
        elif raw_at(at) is not None:
            unstated(path, show(raw_at(at)), at)
    # the RTC curve: G/V in tenths of a dB, F in Hz
    curve = leaf("rtc.curve")
    stored = sorted(k for k in values if k.startswith("/ATF/MCV2[1]/@RTC_") and _RTC_KEY.match(k.rsplit("_", 1)[1]))
    if isinstance(curve, dict):
        for name, value in sorted(curve.items()):
            m = _RTC_KEY.match(str(name).upper())
            if not m:
                out.append(_said("rtc.curve." + name, "preset", value, None, "unknown",
                                 "the file holds no RTC value of this name"))
                continue
            at = "/ATF/MCV2[1]/@RTC_" + str(name).upper()
            tenths = m.group(1) != "F"
            out.append(_compared("rtc.curve." + name, "preset", value, at, value * 10 if tenths else value, "number",
                                 tolerance=0.5 if tenths else _TOL_HZ,
                                 show=(lambda raw: _number(raw) / 10 if isinstance(_number(raw), float) else raw)
                                 if tenths else _number))
    elif stored:
        unstated("rtc.curve", {k.rsplit("@RTC_", 1)[1].lower(): _number(values[k]) for k in stored}, "/ATF/MCV2[1]")
    # BT: the selector and the auto-switch bit of the input mask
    selector = next((k[:-len("/@i")] for k, v in values.items()
                     if k.startswith("/ATF/DCM") and k.endswith("/@i") and v == "0"
                     and re.search(r"/SW\[\d+\]/@i$", k)), None)
    at = selector + "/@A" if selector else None
    source = leaf("bt.source")
    if source is not None:
        raw = {"BT": "1", "AUX": "0"}.get(str(source).upper())
        if raw is None or at is None:
            out.append(_said("bt.source", "preset", source, None, "unknown",
                             "the file holds no BT/AUX selector" if at is None else "BT or AUX is all the file holds"))
        else:
            out.append(_compared("bt.source", "preset", source, at, raw, "raw", show={"1": "BT", "0": "AUX"}.get))
    elif at is not None and raw_at(at) is not None:
        unstated("bt.source", {"1": "BT", "0": "AUX"}.get(raw_at(at)), at)
    mask_at = "/ATF/MCV2[1]/@IMASK"
    mask = raw_at(mask_at)
    auto = leaf("bt.auto_switch")
    on = bool(int(mask) & 0x04) if mask is not None and mask.isdigit() else None
    if auto is not None:
        if mask is None or not mask.isdigit():
            out.append(_said("bt.auto_switch", "preset", auto, None, "unknown", "the file holds no input mask",
                             path=mask_at))
        else:
            # only the auto-switch bit is the version's; the mask's other bits stay as the file has them
            want = str((int(mask) & ~0x04) | (0x04 if auto else 0))
            out.append(_compared("bt.auto_switch", "preset", auto, mask_at, want, "raw",
                                 show=lambda raw: bool(int(raw) & 0x04) if str(raw).isdigit() else raw))
    elif on is not None:
        unstated("bt.auto_switch", on, mask_at)
    return out


def _shown_virtual(outputs):
    """The virtual channels PC-Tool shows, in index order."""
    return sorted((c for c in outputs if c.get("group") == "virtual" and c.get("visible_in_pc_tool")),
                  key=lambda c: c["index"])


def _slot_of(label):
    """The slot a reader's label names: its last word (`Output C` -> C, `Line Out 9` -> 9, `Virtual K` -> K)."""
    return str(label).rsplit(" ", 1)[-1]


def _physical_by_slot(outputs):
    """{slot: channel} for the physical outputs, the slot being the reader's own label's letter or number: Output A..L
    on the HELIX DSP ULTRA S, Amp Out 1-8 and Line Out 9-14 on the HELIX NEXT V EIGHT DSP ULTIMATE. The one place this
    rule lives."""
    return {_slot_of(c["label"]): c for c in outputs if c.get("group") == "physical" and c.get("label")}


def _physical_miss(outputs, slot):
    """Why a physical slot reaches no output, in the model's own words."""
    if all(str(c["label"]).startswith("Output ") for c in _physical_by_slot(outputs).values()):
        return "no channel PC-Tool shows is Output %s on this model" % slot
    return "no output PC-Tool shows is numbered %s on this model" % slot


def _virtual_by_letter(outputs):
    """{PC-Tool's letter: channel} for the virtual channels PC-Tool shows. The letter is the reader's own label,
    `Virtual <letter>`, the index's letter: on the HELIX DSP ULTRA S PC-Tool shows Virtual A..F, K, L, indexes 0-5, 10,
    11 (the owner's PC-Tool screen, 2026-11-21: Virtual K is the sub, the file's index 10). v3.3.2 lettered them by
    their ordinal, A..H, which put the sub at G; a project lettered so keeps its slots, and `_virtual_miss` names
    PC-Tool's letter for its G and H. The one place this rule lives."""
    return {c["label"][len("Virtual "):]: c for c in _shown_virtual(outputs)
            if str(c.get("label") or "").startswith("Virtual ")}       # the V EIGHT's numbers alike: Virtual 9 -> "9"


def _virtual_miss(outputs, slot):
    """Why a virtual slot reaches no channel: none PC-Tool shows has that letter. A single letter at whose ordinal
    PC-Tool shows a channel (a tier lettered A..H in order, v3.3.2's rule) is told that channel's letter, so the tuner
    can re-slot it."""
    why = "no channel PC-Tool shows is Virtual %s on this model" % slot
    shown = _shown_virtual(outputs)
    n = ord(slot) - ord("A") if len(slot) == 1 and "A" <= slot <= "Z" else -1
    if 0 <= n < len(shown) and shown[n].get("label"):
        nth = "%d%s" % (n + 1, {1: "st", 2: "nd", 3: "rd"}.get(n + 1, "th"))
        own = "number" if _slot_of(shown[n]["label"]).isdigit() else "letter"
        why += "; the %s virtual channel PC-Tool shows is %s: a tier lettered in order (A..H) holds it at %s, " \
               "re-slot it to its own %s" % (nth, shown[n]["label"], slot, own)
    return why


def _plan(hx, doc, inv, snap, identity):
    """Every planned row of the version against the file, in the version's order: channels by tier and slot, the
    outputs no row reaches, then the preset."""
    out, reached = [], set()
    outputs = [c for c in inv["channels"] if c["kind"] == "output"]
    physical = _physical_by_slot(outputs)
    virtual = _virtual_by_letter(outputs)
    letter_of = {c["index"]: "Virtual " + letter for letter, c in virtual.items()}
    tiers = [t for t in _state().tier_names(snap) if isinstance(snap.get(t), dict)]
    planned = []
    for tier in tiers:
        for key, row in snap[tier].items():
            entry = identity.get(key) or {}
            slot = str(entry.get("slot") or "").strip().upper()
            planned.append((tiers.index(tier), _slot_order(slot or "~"), key, tier, row, entry, slot))
    for _order, _slot, key, tier, row, entry, slot in sorted(planned, key=lambda p: (p[0], p[1], p[2])):
        code = entry.get("code") or key
        why = None
        ch = None
        if tier not in _TIER_LABEL:
            why = "the file's channels are not mapped for the tier %r" % tier
        elif not slot:
            why = "project.json gives this channel no slot"
        elif not inv["device"].get("layout"):
            why = "this model's channel layout is not checked: no output is named by a slot"
        else:
            ch = (physical if tier == "channels" else virtual).get(slot)
            if ch is None:
                why = _physical_miss(outputs, slot) if tier == "channels" else _virtual_miss(outputs, slot)
        if ch is None:
            for field in sorted(f for f in row if f not in BOOKKEEPING):
                out.append(_said(field, code, row[field], None, "unknown", why))
            continue
        reached.add(ch["index"])
        out += _channel_rows(code, tier, row, ch, "/ATF/OC[@ON='%d']" % ch["index"])
    for ch in outputs:
        visible = ch.get("group") == "physical" or ch.get("visible_in_pc_tool")
        if not visible or ch["index"] in reached:
            continue
        state = "muted" if ch.get("mute_on") else "on"
        out.append(_said("channel", letter_of.get(ch["index"], ch["label"]), None, "%s, %s" % (ch.get("name") or "no name", state), "unknown",
                         "no row of this version is on this output", path="/ATF/OC[@ON='%d']" % ch["index"]))
    settings = snap.get(_state().PRESET_SETTINGS)
    stated = isinstance(settings, dict) and any(k not in ("status", "source_file") for k in settings)
    preset = _preset_rows(settings if isinstance(settings, dict) else {}, hx.inventory.flatten(doc.root), doc.root, stated)
    if preset_unchecked(inv["device"]):
        why = preset_reason(inv["device"])
        preset = [_said(p["parameter"], "preset", p["journal"], None, "unknown", why,
                        path=p["expect"]["path"]) if "expect" in p else
                  dict(p, file=None, reason=why) if p.get("path") is not None else p for p in preset]
    return out + preset


def _finish(hx, doc, plan):
    """The rows: every planned comparison through ONE `helix_pct6.check` call, the verdicts read back into the shape."""
    expected = [p["expect"] for p in plan if "expect" in p]
    verdicts = iter(hx.check(doc, expected))
    rows = []
    for p in plan:
        if "expect" not in p:
            rows.append({k: p[k] for k in ("parameter", "channel", "journal", "file", "result", "category", "reason",
                                           "path")})
            continue
        v = next(verdicts)
        result, reason = v["result"], v.get("reason")
        file_value = None
        if result == "missing":
            result, reason = "unknown", "the file holds no value at this path"
        else:
            raw = v.get("actual_raw")
            file_value = p["show"](raw) if p.get("show") else v.get("actual", raw)
            if isinstance(file_value, float):
                file_value = round(file_value, 4)
            if result == "unknown" and not reason:
                reason = "the meaning of this field in the file is not established"
            if result == "match" and p.get("confirm"):
                result, reason = "unknown", p["confirm"]
            if result != "unknown" and p.get("note"):
                reason = p["note"]
        if result not in RESULTS:
            result, reason = "unknown", reason or "the comparison gave %r" % v["result"]
        rows.append({"parameter": p["parameter"], "channel": p["channel"], "journal": p["journal"], "file": file_value,
                     "result": result, "category": v["category"], "reason": reason, "path": v["path"]})
    rank = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    rows.sort(key=lambda r: rank.get(r["category"], len(rank)))          # stable: the version's order within one
    return rows


def _counts(rows):
    by_result = {r: 0 for r in RESULTS}
    by_category = {}
    for row in rows:
        by_result[row["result"]] += 1
        by_category.setdefault(row["category"], {r: 0 for r in RESULTS})[row["result"]] += 1
    return {"result": by_result, "category": by_category}


def _file_block(name, md5=None, saved=None, pctool=None):
    return {"name": name, "md5": md5, "saved": saved, "pctool": pctool}


def warning_uk(warning):
    """The reader's `warning` in Ukrainian (`warning_uk`, CONTRACT.md item 13): the text TCC shows in Ukrainian. Every
    warning a reader ships has one; a warning without one is a bug in this module, said, never answered in English."""
    texts = {_helix().WARNING: _helix().WARNING_UK, _mosconi().WARNING: _mosconi().WARNING_UK,
             _mosconi().WARNING_OTHER: _mosconi().WARNING_OTHER_UK, _jl().WARNING: _jl().WARNING_UK,
             NO_READER_WARNING: NO_READER_WARNING_UK}
    if warning not in texts:
        raise ValueError("no Ukrainian text for the reader's warning %r" % warning[:60])
    return texts[warning]


def refusal(warning, name, kind, message, md5=None):
    """The JSON of a comparison not made: exit 1 (`journal`), 2 (the file's kind) or 3 (`changed`)."""
    return {"contract": CONTRACT, "warning": warning, "warning_uk": warning_uk(warning), "file": _file_block(name, md5),
            "error": {"kind": kind, "message": message}}


def load_journal(project_dir, version, preset=None):
    """`(snapshot, identity, dsp_settings)`: the version, `project.json`'s channels by every name a row may use, and its
    `dsp.settings` (the tuner's answers a file is compared with: a `.PR15`'s corner set, S-136.2). The journal's side,
    and the only one that raises: `ValueError` (a `SnapshotError` among them) or `OSError` -- exit 1. A caller that
    builds the journal itself may pass the pair alone: no setting is then recorded."""
    _name, snap = load_version(project_dir, version, preset)
    _check_kinds(snap)
    settings = dsp_settings(project_dir)          # first: a project.json that cannot be read is refused, never empty
    return snap, _state().project_channels(project_dir), settings


def _project_json(project_dir):
    """`project.json`'s object, strictly: `{}` when there is none; one that is there and cannot be read raises
    `JournalFault` naming it and its repair (final review B2) -- read leniently, as "no facts", it gave a comparison
    with every channel unknown and a corner-set reason asking the tuner to record what the project may record."""
    if not project_dir:
        return {}
    io_ = _state()._project_io()
    path = os.path.join(project_dir, "project.json")
    try:
        data = io_.read_json(path, None, repair=io_.restore_line(path), repair_encoding=io_.reencode_line(project_dir))
    except Exception as exc:  # noqa: BLE001 -- matched by its attribute; anything else still raises
        if getattr(exc, "is_unreadable", False):
            raise JournalFault(str(exc)) from exc
        raise
    return data if isinstance(data, dict) else {}


def dsp_settings(project_dir):
    """`project.json`'s `dsp.settings`, `{}` when none is recorded: the third member of `load_journal`'s triple, which
    `attest --from-file` reads under its own hold of the lock, so what it records is what compare-file prints. A
    `project.json` that is there and cannot be read raises `JournalFault` (`_project_json`): exit 1."""
    dsp = _project_json(project_dir).get("dsp")
    settings = dsp.get("settings") if isinstance(dsp, dict) else None      # a `dsp` that is no object: none recorded
    return settings if isinstance(settings, dict) else {}


def _check_kinds(snap):
    """The two fields the ledger's validators leave untyped and this comparison does arithmetic on: a leg's `slope`
    and a row's `phase_deg` must be numbers, or the version is refused here -- a journal fault, exit 1, never blamed
    on the file (exit 2 `interpret`)."""
    def number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    for tier, rows in snap.items():
        if not isinstance(rows, dict):
            continue
        for code, row in rows.items():
            if not isinstance(row, dict):
                continue
            if row.get("phase_deg") is not None and not number(row["phase_deg"]):
                raise ValueError("%s %s: phase_deg is %r, not a number" % (tier, code, row["phase_deg"]))
            for leg in ("hp", "lp"):
                spec = row.get(leg)
                if isinstance(spec, dict) and spec.get("slope") is not None and not number(spec["slope"]) \
                        and not _configured_off(spec):
                    raise ValueError("%s %s: %s.slope is %r, not a number" % (tier, code, leg, spec["slope"]))


def _configured_off(spec):
    """A leg `{f, type, slope: "OFF"}`: the method's form for a crossover switched off with its corner still configured
    (the phase control's reference, `predict._phase_reference`)."""
    return isinstance(spec, dict) and isinstance(spec.get("slope"), str) and spec["slope"].upper() == "OFF"


def compare(project_dir, version, file_path, preset=None):
    """`(exit code, JSON object)`: the version against the file, or the refusal. Writes nothing, anywhere. A version
    that is not there raises (`load_journal`), before the file is opened; past that, see `compare_journal`."""
    return compare_journal(load_journal(project_dir, version, preset), file_path)


def compare_journal(journal, file_path, file_preset=None):
    """`(exit code, JSON object)` for a journal `load_journal` read: the file's side, which never raises for the file.

    0 compared, whatever the rows say; 2 the file cannot be read (`error.kind`: the reader's kind -- container,
    checksum, truncated, limit, xml --, `io`, or `interpret`: it decoded and then could not be interpreted or
    compared); 3 the file changed while it was read (`changed`), which wins over a failed read: what failed was
    another file. A `.PR<n>` file goes to the Mosconi reader (`_compare_pr`), the same shape. A version this comparison
    cannot read raises `JournalFault` (a `ValueError`): the journal's, exit 1, never said as the file's."""
    reader = reader_for(file_path)
    if reader is None:
        return no_reader(file_path)
    if reader == "mosconi_pr":
        return _compare_pr(journal, file_path)
    if reader == "jl_vx5proj":
        code, project = read_vx(file_path)
        if code != EXIT_COMPARED:
            return code, project
        return compare_vx_doc(journal, project, os.path.basename(file_path), file_preset)
    code, doc = read_doc(file_path)
    if code != EXIT_COMPARED:
        return code, doc
    return compare_doc(journal, doc, os.path.basename(file_path))


def read_doc(file_path):
    """`(0, doc)`: the `.pct6` read by `helix_pct6.read_pct6`, hashed before the read and after -- or `(2, refusal)` the
    file cannot be read, `(3, refusal)` it changed while it was read. The one read `compare-file` and `--from-file`
    share."""
    hx = _helix()
    name = os.path.basename(file_path)
    try:
        before = _sha256(file_path)
    except OSError as exc:
        return EXIT_UNREADABLE, refusal(hx.WARNING, name, "io", "the file cannot be opened: %s" % exc)

    def changed():
        try:
            return _sha256(file_path) != before
        except OSError:
            return True

    said = "the file changed while it was read: nothing was compared or taken from it -- read it again once nothing " \
           "is saving it"
    try:
        doc = hx.read_pct6(file_path)
    except (hx.Pct6Error, OSError) as exc:
        if changed():
            return EXIT_CHANGED, refusal(hx.WARNING, name, "changed", said)
        if isinstance(exc, hx.Pct6Error):
            return EXIT_UNREADABLE, refusal(hx.WARNING, name, exc.kind, str(exc))
        return EXIT_UNREADABLE, refusal(hx.WARNING, name, "io", "the file cannot be read: %s" % exc)
    if doc.input_sha256 != before or changed():
        return EXIT_CHANGED, refusal(hx.WARNING, name, "changed", said, md5=doc.input_md5)
    return EXIT_COMPARED, doc


class JournalFault(ValueError):
    """The version holds a value this comparison cannot read: the journal's fault, exit 1 -- never the file's."""


#: The policies `helix_pct6.check` does arithmetic on: the version's value handed to it must be a finite number.
_NUMBER_POLICIES = ("number", "db", "display_delay_ms")


def _check_plan(plan):
    """Every value of the version a planned row hands `helix_pct6.check` is of the kind its policy reads -- a finite
    number, or the raw text -- or `JournalFault`. Past this, a failure inside `check` is the file's value, not the
    version's."""
    for p in plan:
        expect = p.get("expect")
        if not expect:
            continue
        value = expect["expected"]
        if expect["policy"] in _NUMBER_POLICIES:
            ok = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
        else:
            ok = isinstance(value, str)
        if not ok:
            raise JournalFault("%s %s: the version holds %r, which this comparison cannot read"
                               % (p["channel"], p["parameter"], p["journal"]))


def compare_doc(journal, doc, name, inv=None):
    """`(exit code, JSON object)`: a version (`load_journal`'s pair) against a file `read_doc` read -- `inv` its
    `helix_pct6.interpret` when the caller has it. Only the file's side is caught: its interpretation (exit 2
    `interpret`), and a value of the file `check` cannot read at a compared path once the version's own values are
    known to be of their kind (`_check_plan`). The version's side raises `JournalFault`: exit 1."""
    hx = _helix()
    snap, identity = journal[:2]

    def uninterpretable(exc):
        # The file decoded and a value in it is not what the reader takes (a delay `abc`: decimal.InvalidOperation,
        # an ArithmeticError and no ValueError; `NaN`: a ValueError): said as the file's, never as the journal's.
        return EXIT_UNREADABLE, refusal(hx.WARNING, name, "interpret", "the file decoded and could not be interpreted "
                                        "or compared (%s: %s)" % (type(exc).__name__, exc), md5=doc.input_md5)
    try:
        if inv is None:
            inv = hx.interpret(doc)
        device = hx.models.describe(doc.dev)
    except Exception as exc:  # noqa: BLE001 -- any failure of the file's interpretation is the file's, its type named
        return uninterpretable(exc)
    try:
        plan = _plan(hx, doc, inv, snap, identity)
        _check_plan(plan)
    except JournalFault:
        raise
    except (TypeError, ValueError, KeyError, AttributeError) as exc:
        raise JournalFault("the version cannot be compared (%s: %s)" % (type(exc).__name__, exc)) from exc
    try:
        rows = _finish(hx, doc, plan)
    except Exception as exc:  # noqa: BLE001 -- the version's values are checked: what fails here is the file's value
        return uninterpretable(exc)
    return EXIT_COMPARED, {
        "contract": CONTRACT, "warning": hx.WARNING, "warning_uk": hx.WARNING_UK, "device": device, "checked_model": bool(device["verified"]),
        "file": _file_block(name, doc.input_md5, inv["device"].get("saved"), doc.pc_tool_version),
        "counts": _counts(rows), "rows": rows}


# ---------------------------------------------------------------------------------------------------- a .PR15 (#219 T7)
# The Mosconi PICO 6/8-2's preset, read by `rew_tool/mosconi_pr.py`: the same rows and top level as a `.pct6`. The
# file is a byte a line, so a row's `path` is the 0-based line of the value looked at (`offset 1281`). No
# `helix_pct6.check` here: the values are compared below, with the tolerances named.

#: The journal's crossover families -> the reader's (the profile's `types`).
_PR_FAMILY = {"LR": "LR", "BW": "BW", "BE": "BE", "CH": "CHEBYSHEV", "CHEBYSHEV": "CHEBYSHEV"}
_PR_WITH_GAIN = ("PK", "LSH", "HSH")
#: A delay to half of 0.01 ms (the journal's usual precision; the file's step is 1/384 ms at 96 kHz).
_PR_TOL_MS = 0.005
#: Why a field of a version is `unknown` on a `.PR15` -- and kept by `propose --from-file` (`from_file.build_pr`).
PR_NO_PHASE = "this model has no phase control, only a polarity switch"
PR_NO_SWITCH = "the file decodes no such switch"
PR_NO_BYPASS = "the file decodes no bypass for a band"
#: Why every row is `unknown` on a `.PR<n>` other than 15 (hub #350): no channel is guessed.
PR_LAYOUT_UNKNOWN = ("this Mosconi model's channel layout is not known (only the PICO 6/8-2, .PR15, is read): no "
                     "value of the file is read as a channel's or a setting's")


def _pr_known(reading):
    """True for the model whose layout the reader knows (the PICO 6/8-2)."""
    return reading["device"]["dev"] == _mosconi().DEVICE["dev"]


def _mosconi():
    """`rew_tool/mosconi_pr.py`, the `.PR15` reader."""
    return _siblings().load("mosconi_pr.py")


def _jl():
    """`rew_tool/jl_vx5proj/`, the JL Audio VX700/5 `.vx5proj` reader: its library, by its path."""
    return _siblings().load("jl_vx5proj/__init__.py")


#: The saved-file readers the verbs dispatch to, each with the file pattern the gate (`reader_for`) gives it for:
#: `knowledge/dsp/readers.json` lists each once, and `rew_tool/readers.py --selftest` holds the two together.
READERS = {"helix_pct6": ".pct6", "mosconi_pr": ".PR<n>", "jl_vx5proj": ".vx5proj"}
#: The verbs that read a saved DSP file, by their command-line names (`readers.json` `verbs`).
FILE_VERBS = ("compare-file", "attest --from-file", "propose --from-file")


#: Shown when no reader's pattern matches a file's name: nothing was read (hub #350, the review).
NO_READER_WARNING = ("The method reads a DSP's saved file only by its extension: .pct6, .PR followed by a number, or "
                     ".vx5proj. This file has another, so nothing was read from it.")
#: Through the Advisor (`scripts/autosound_ai.py ask`), v3.3.4.
NO_READER_WARNING_UK = ("Метод зчитує збережений файл DSP лише за його розширенням: .pct6, .PR, за яким іде число, або "
                        ".vx5proj. Цей файл має інше розширення, тому з нього нічого не зчитано.")


def _matches(pattern, path):
    """True when `path`'s extension is `pattern`'s, case aside: `.pct6`, or `.PR<n>` with `n` a number."""
    ext = os.path.splitext(str(path))[1]
    if pattern.endswith("<n>"):
        head = pattern[:-len("<n>")]
        return ext.upper().startswith(head.upper()) and ext[len(head):].isdigit()
    return ext.lower() == pattern.lower()


def reader_for(path, verb="compare-file"):
    """The reader `verb` reads `path` with, by `READERS`' patterns -- `helix_pct6` for a `.pct6`, `mosconi_pr` for a
    `.PR<n>`, `jl_vx5proj` for a `.vx5proj` -- or None when no pattern matches its name. Each of the three verbs reads
    all three. The one gate compare-file, attest --from-file and propose --from-file dispatch by (hub #350)."""
    if verb not in FILE_VERBS:
        raise ValueError("%r is no verb that reads a file (%s)" % (verb, ", ".join(FILE_VERBS)))
    return next((reader for reader, pattern in READERS.items() if _matches(pattern, path)), None)


def no_reader(path, verb="compare-file"):
    """`(2, refusal)` for a file no reader reads by its name: kind `model`, the no-reader warning, nothing read."""
    return EXIT_UNREADABLE, refusal(NO_READER_WARNING, os.path.basename(path), "model", (
        "%s reads %s files; %s is none of them" % (verb, ", ".join(READERS.values()), os.path.basename(path))))


def warning_for(path):
    """The warning of the reader that reads `path` (the Mosconi one: its model's), or the no-reader warning."""
    reader = reader_for(path)
    if reader is None:
        return NO_READER_WARNING
    if reader == "jl_vx5proj":
        return _jl().WARNING
    return _mosconi().warning_for(path) if reader == "mosconi_pr" else _helix().WARNING


def _pr_profile(skipped=None):
    """The bundled profile of the model the reader reads, unwrapped, or None. `skipped`, a list, gets each library
    file that could not be read, as `(path, why)`: the profile looked for may be one of them."""
    dp = _siblings().load("dsp_profile.py")
    device = _mosconi().DEVICE
    data = dp.find_bundled(device["vendor"], device["name"], skipped=skipped)
    return dp._unwrap(data) if data else None


def _pr_numbering(profile, outputs):
    """`({project.json slot: output}, None)`, or `(None, why)` when the profile does not settle which slot is which
    output. The profile's output tier is numbered (no letter style), "1"..."N" as intake names it (`slot_names`), and
    the file's outputs are the program's channels 1-8: slot "n" is channel n, and nothing else is guessed."""
    group = next((g for g in (profile or {}).get("groups") or []
                  if isinstance(g, dict) and g.get("id") == "physical_outputs"), None)
    if group is None:
        return None, "no bundled profile of this model says how its outputs are named"
    if group.get("row_id_style") == "letter":
        return None, "the profile letters the outputs and the file numbers them: no rule says which is which"
    if group.get("max_count") != len(outputs):
        return None, "the profile counts %s outputs and the file %d" % (group.get("max_count"), len(outputs))
    return {str(o["channel"]): o for o in outputs}, None


def _pr_at(offset):
    return "offset %d" % offset


def _pr_number(parameter, code, want, have, tolerance, path):
    """A number of the version against the file's, within `tolerance`."""
    try:
        diff = abs(float(want) - float(have))
    except (TypeError, ValueError):
        return _said(parameter, code, want, have, "unknown", "not a number on both sides", category="audio", path=path)
    result = "match" if diff <= tolerance + 1e-9 else "differs"
    return _said(parameter, code, want, have, result, None, category="audio", path=path)


def _pr_equal(parameter, code, want, have, path):
    return _said(parameter, code, want, have, "match" if want == have else "differs", None, category="audio", path=path)


def _pr_leg_text(leg):
    if leg["state"] == "off":
        return "OFF (stored: %s at %d Hz)" % (leg["family"], leg["frequency_hz"])
    if leg["state"] == "undecoded":
        return "%s, slope code %d (not decoded), at %d Hz" % (leg["family"], leg["slope_code"], leg["frequency_hz"])
    return "%s %d dB/oct at %d Hz" % (leg["family"], leg["slope_db_oct"], leg["frequency_hz"])


def _pr_band_text(band):
    text = "%s %d Hz" % (band["type"] or "code %d" % band["type_code"], band["frequency_hz"])
    return text + " %+g dB Q%g" % (band["gain_db"], round(band["q"], 2))


def pr_leg_undecoded(have):
    """Why a leg of the file is not read, or None: a slope code the reader does not decode."""
    if have["state"] == "undecoded":
        return "the file holds a slope code %d this reader does not decode" % have["slope_code"]
    return None


def pr_band_undecoded(band):
    """Why an active band of the file is not read, or None: a type code the reader does not decode."""
    if band["state"] == "undecoded":
        return "the file holds a band of type code %d this reader does not decode" % band["type_code"]
    return None


def pr_rate_assumed(rate):
    """Why no delay of the file is read as ms, or None: the rate is not stored, or is a byte the reader does not
    know -- the steps are not read at an assumed rate --, or is a rate no sample was read at: only 96 kHz is checked
    (`mosconi_pr.DEVICE["rate_hz"]`), and a delay's steps are read at the rate (review of items 10-11)."""
    rate = rate or {}
    khz = _mosconi().DEVICE["rate_hz"] // 1000
    if not rate.get("assumed"):
        if rate.get("hz") in (None, _mosconi().DEVICE["rate_hz"]):
            return None
        return ("the file's rate byte %s says %g kHz, a rate no sample has been read at (only %d kHz is checked): its "
                "delay steps are not read as ms" % (rate.get("byte"), rate["hz"] / 1000, khz))
    if rate.get("byte") is None:
        return "the rate is not stored in the file; %d kHz assumed" % khz
    return "the file's rate byte %s is not one this reader knows; %d kHz assumed" % (rate["byte"], khz)


def _pr_leg_rows(code, leg, want, have):
    path = _pr_at(have["offset"])
    undecoded = pr_leg_undecoded(have)
    if want in (None, "OFF") and undecoded:
        return [_said(leg + ".slope", code, "OFF", _pr_leg_text(have), "unknown", undecoded, category="audio",
                      path=path)]
    if want in (None, "OFF"):
        return [_said(leg + ".slope", code, "OFF", _pr_leg_text(have), "match" if have["state"] == "off" else "differs",
                      None, category="audio", path=path)]
    if not isinstance(want, dict):
        return [_said(leg, code, want, _pr_leg_text(have), "unknown", "the version's leg is not a filter this "
                      "comparison reads", category="audio", path=path)]
    rows = []
    family = _PR_FAMILY.get(str(want.get("type", "")).upper())
    if family is None:
        rows.append(_said(leg + ".type", code, want.get("type"), have["family"], "unknown",
                          "the file has no code for the type %r" % want.get("type"), category="audio", path=path))
    else:
        rows.append(_said(leg + ".type", code, want.get("type"), have["family"],
                          "match" if family == have["family"] else "differs", None, category="audio", path=path))
    if want.get("f") is not None:
        rows.append(_pr_number(leg + ".f", code, want["f"], have["frequency_hz"], _TOL_HZ, path))
    if undecoded:
        rows.append(_said(leg + ".slope", code, want.get("slope"), _pr_leg_text(have), "unknown", undecoded,
                          category="audio", path=path))
    elif _configured_off(want):
        rows.append(_said(leg + ".slope", code, "OFF", _pr_leg_text(have), "match" if have["state"] == "off" else "differs",
                          None, category="audio", path=path))
    elif want.get("slope") is not None:
        rows.append(_pr_equal(leg + ".slope", code, want["slope"], have["slope_db_oct"], path))
    else:
        rows.append(_said(leg + ".slope", code, None, _pr_leg_text(have), "unknown", "the version records no slope",
                          category="audio", path=path))
    return rows


def _pr_eq_rows(code, row, output):
    bands = output["eq"]
    by_band = {b["band"]: b for b in bands}
    active = [b for b in bands if b["state"] != "neutral"]
    if row.get("eq") is None:
        if not active:
            return []
        return [_said("eq", code, None, [_pr_band_text(b) for b in active], "unknown",
                      "the version does not record this channel's EQ", category="audio", path=_pr_at(bands[0]["offset"]))]
    out, claimed, pairs = [], set(), []
    for band in row["eq"]:
        if band.get("i") is None:
            continue
        found = by_band.get(band["i"])
        if found is None:
            out.append(_said("eq[%s]" % band["i"], code, band, None, "unknown",
                             "the file holds no EQ band in slot %s" % band["i"], category="audio"))
            continue
        claimed.add(band["i"])
        pairs.append((band, found))
    for band in row["eq"]:
        if band.get("i") is not None:
            continue
        pick = next((b for b in bands if b["band"] not in claimed and b["state"] == "configured"
                     and b["type"] == band.get("type") and abs(b["frequency_hz"] - float(band["f"])) <= _TOL_HZ), None)
        if pick is None:
            out.append(_said("eq %s %g Hz" % (band.get("type"), band["f"]), code, band, None, "differs",
                             "the file holds no %s band at %g Hz" % (band.get("type"), band["f"]), category="audio"))
            continue
        claimed.add(pick["band"])
        pairs.append((band, pick))
    for band, found in sorted(pairs, key=lambda p: p[1]["band"]):
        name, path = "eq[%d]" % found["band"], _pr_at(found["offset"])
        btype = band.get("type")
        if btype in _PR_WITH_GAIN:
            out.append(_pr_equal(name + ".type", code, btype, found["type"] or "code %d" % found["type_code"], path))
        else:
            out.append(_said(name + ".type", code, btype, found["type"] or "code %d" % found["type_code"], "unknown",
                             "the file's code for the type %r is not known" % btype, category="audio", path=path))
        if found["type"] is None:
            # A type the reader does not decode: the record's frequency, gain and Q mean nothing known -- never a match.
            why = ("the file's band is of type code %d, which this reader does not decode: its values are not read"
                   % found["type_code"])
            for field, have in (("f", found["frequency_hz"]), ("gain_db", found["gain_db"]), ("q", found["q"])):
                if field != "gain_db" or btype in _PR_WITH_GAIN:
                    out.append(_said("%s.%s" % (name, field), code, band.get(field), have, "unknown", why,
                                     category="audio", path=path))
            if band.get("bypass"):
                out.append(_said(name + ".bypass", code, True, None, "unknown", PR_NO_BYPASS, category="audio",
                                 path=path))
            continue
        out.append(_pr_number(name + ".f", code, band.get("f"), found["frequency_hz"], _TOL_HZ, path))
        if btype in _PR_WITH_GAIN:
            if band.get("gain_db") is not None:
                out.append(_pr_number(name + ".gain_db", code, band["gain_db"], found["gain_db"], _TOL_DB, path))
            else:
                out.append(_said(name + ".gain_db", code, None, found["gain_db"], "unknown",
                                 "the version records no gain for this band", category="audio", path=path))
        if band.get("q") is not None:
            out.append(_pr_number(name + ".q", code, band["q"], found["q"], _TOL_Q, path))
        else:
            out.append(_said(name + ".q", code, None, found["q"], "unknown", "the version records no Q for this band",
                             category="audio", path=path))
        if band.get("bypass"):
            out.append(_said(name + ".bypass", code, True, None, "unknown", PR_NO_BYPASS, category="audio", path=path))
    for found in active:
        if found["band"] in claimed:
            continue
        path = _pr_at(found["offset"])
        if found["state"] != "configured":
            out.append(_said("eq[%d]" % found["band"], code, None, _pr_band_text(found), "unknown",
                             pr_band_undecoded(found), category="audio", path=path))
        else:
            out.append(_said("eq[%d]" % found["band"], code, None, _pr_band_text(found), "differs",
                             "the version holds no such band", category="audio", path=path))
    return out


def _pr_channel_rows(code, row, o, reading_rate=None):
    """The rows of one channel row of the version against the reader's output `o`; `reading_rate` the reader's `rate`
    (a delay is read at it)."""
    out = []
    not_recorded = "the version does not record it"
    for field in sorted(row):
        if field in BOOKKEEPING or field in ("gain_db", "ta_ms", "polarity", "phase_deg", "mute", "off", "eq",
                                             "eq_bypass", "hp", "lp"):
            continue
        out.append(_said(field, code, row[field], None, "unknown", "a field this comparison does not know",
                         category="audio"))
    slot = o["slot"]
    # a muted output keeps its set level at the second offset
    level_at = _pr_at((1292 if o["muted"] else 1280) + slot - 1)
    level_byte = o["level_while_muted_byte"] if o["muted"] else o["level_byte"]
    if row.get("gain_db") is not None and o["level_db"] is None:
        out.append(_said("gain_db", code, row["gain_db"], None, "unknown", "the file's level byte %d is not decoded"
                         % level_byte, category="audio", path=level_at))
    elif row.get("gain_db") is not None:
        out.append(_pr_number("gain_db", code, row["gain_db"], o["level_db"], _TOL_DB, level_at))
    else:
        out.append(_said("gain_db", code, None, o["level_db"], "unknown", not_recorded, category="audio", path=level_at))
    delay_at = _pr_at(1408 + 2 * (slot - 1))
    said = pr_rate_assumed(reading_rate)
    if said:
        # The steps are read as ms at the rate: one not stored is no rate to compare a delay at.
        out.append(_said("ta_ms", code, row.get("ta_ms"), round(o["delay_ms"], 4), "unknown", said, category="audio",
                         path=delay_at))
    elif row.get("ta_ms") is not None:
        out.append(_pr_number("ta_ms", code, row["ta_ms"], round(o["delay_ms"], 4), _PR_TOL_MS, delay_at))
    else:
        out.append(_said("ta_ms", code, None, round(o["delay_ms"], 4), "unknown", not_recorded, category="audio",
                         path=delay_at))
    polarity_at = _pr_at(1392 if slot <= 8 else 1393)
    if row.get("polarity") in _POLARITY:
        out.append(_pr_equal("polarity", code, row["polarity"], o["polarity"], polarity_at))
    else:
        out.append(_said("polarity", code, row.get("polarity"), o["polarity"], "unknown", not_recorded,
                         category="audio", path=polarity_at))
    if row.get("phase_deg") is not None:
        out.append(_said("phase_deg", code, row["phase_deg"], None, "unknown", PR_NO_PHASE, category="audio"))
    mute_at = _pr_at(1280 + slot - 1)
    if row.get("mute") is not None:
        out.append(_pr_equal("mute", code, bool(row["mute"]), o["muted"], mute_at))
    else:
        out.append(_said("mute", code, None, o["muted"], "unknown", not_recorded, category="audio", path=mute_at))
    for field in ("off", "eq_bypass"):
        if row.get(field) is not None:
            out.append(_said(field, code, row[field], None, "unknown", PR_NO_SWITCH, category="audio"))
    for leg in ("hp", "lp"):
        if leg in row:
            out += _pr_leg_rows(code, leg, row[leg], o["high_pass" if leg == "hp" else "low_pass"])
    out += _pr_eq_rows(code, row, o)
    return out


#: `project.json` `dsp.settings.corner_set` (`project.DSP_SETTINGS`) in the `.PR15` reader's words
#: (`mosconi_pr.CORNER_SETS`); the selftest holds the two tables to these keys and names.
PR_CORNER_SETS = {"default": "default", "minus_3db": "normalized to -3 dB", "minus_6db": "normalized to -6 dB"}


def _pr_preset_rows(snap, reading, dsp_settings=None):
    """The version's `preset_settings` against the file: the input gain (one per input in the file) and the corner set
    (the file's only one; the journal records none, `project.json` `dsp.settings.corner_set` does, S-136.2). Any other
    stated setting: the file decodes no such setting."""
    st = _state()
    settings = snap.get(st.PRESET_SETTINGS)
    settings = settings if isinstance(settings, dict) else {}
    stated = any(k not in ("status", "source_file") for k in settings)
    out = []
    gains = [g["attenuation_db"] for g in reading["input_gain"]]
    for path in st._PRESET_FIELDS:
        value = st._preset_leaf(settings, path)
        category = "audio" if path.startswith("sources.") or path == "input_gain_db" else "system"
        if path == "input_gain_db":
            reason = ("the file holds an attenuation per input (inputs 1-%d); one value of the version names none of "
                      "them" % len(gains)) if value is not None else (
                "the version does not state it" if stated else "the version records no preset settings")
            out.append(_said(path, "preset", value, {"attenuation_db": gains}, "unknown", reason, category=category,
                             path=_pr_at(1344)))
        elif value is not None:
            out.append(_said(path, "preset", value, None, "unknown", "the file decodes no such setting",
                             category=category))
    out.append(_pr_corner_set_row(reading["corner_set"], dsp_settings))
    return out


def _pr_corner_set_row(corner, dsp_settings):
    """`crossover.corner_set`: the file's code against `project.json`'s recorded answer -- `match` or `differs` in the
    reader's words; `unknown` when the project has not recorded it, records a value that is no corner set, or the file
    holds a code outside the reader's table."""
    raw = (dsp_settings or {}).get("corner_set")
    recorded = raw.get("value") if isinstance(raw, dict) else raw
    have = corner.get("name")
    if recorded is None:
        return _said("crossover.corner_set", "preset", None, have, "unknown",
                     "the project records no corner set: ask the tuner which corner set the preset's crossover "
                     "correction is on, and record it: project.py <dir> set-dsp-setting corner_set "
                     "default|minus_3db|minus_6db --source user", category="system", path=_pr_at(2307))
    # A value that is no string (a list, an object) is no corner set either: the project's, never the file's fault.
    want = PR_CORNER_SETS.get(recorded) if isinstance(recorded, str) else None
    if want is None:
        return _said("crossover.corner_set", "preset", recorded, have, "unknown",
                     "project.json dsp.settings.corner_set is %r, not a corner set (%s)"
                     % (recorded, ", ".join(PR_CORNER_SETS)), category="system", path=_pr_at(2307))
    if have is None:
        return _said("crossover.corner_set", "preset", want, "code %s" % corner.get("code"), "unknown",
                     "the file's corner set code %s is outside the reader's table" % corner.get("code"),
                     category="system", path=_pr_at(2307))
    return _said("crossover.corner_set", "preset", want, have, "match" if want == have else "differs", None,
                 category="system", path=_pr_at(2307))


def pr_reach(reading, snap, identity):
    """`(rows, unreached)`: every row of the version, in the comparison's order, with the file's output its slot names
    -- `(tier, key, code, row, output or None, why not)` -- by the profile's numbering, and the outputs no row is on.
    The one rule compare-file and `propose --from-file` reach a `.PR15`'s outputs by. Another model's: no row reaches
    an output (`PR_LAYOUT_UNKNOWN`)."""
    if not _pr_known(reading):
        tiers = [t for t in _state().tier_names(snap) if isinstance(snap.get(t), dict)]
        return [(tier, key, (identity.get(key) or {}).get("code") or key, row, None, PR_LAYOUT_UNKNOWN)
                for tier in tiers for key, row in snap[tier].items()], []
    outputs = reading["outputs"]
    skipped = []
    profile = _pr_profile(skipped)
    by_slot, why_not = _pr_numbering(profile, outputs)
    if profile is None and skipped:
        why_not = "no bundled profile of this model could be read: %s -- no rule says how its outputs are named" % (
            "; ".join("%s cannot be read (%s)" % (os.path.basename(path), why) for path, why in skipped))
    tiers = [t for t in _state().tier_names(snap) if isinstance(snap.get(t), dict)]
    planned = []
    for tier in tiers:
        for key, row in snap[tier].items():
            entry = identity.get(key) or {}
            slot = str(entry.get("slot") or "").strip().upper()
            planned.append((tiers.index(tier), slot or "~", key, tier, row, entry, slot))
    rows, reached = [], set()
    for _order, _slot, key, tier, row, entry, slot in sorted(planned, key=lambda p: (p[0], p[1], p[2])):
        code = entry.get("code") or key
        why, o = None, None
        if tier != "channels":
            why = "the file's outputs are not mapped for the tier %r" % tier
        elif not slot:
            why = "project.json gives this channel no slot"
        elif by_slot is None:
            why = why_not
        else:
            o = by_slot.get(slot)
            if o is None:
                why = "this model has no output %s (outputs 1-%d)" % (slot, len(outputs))
        if o is not None:
            reached.add(o["channel"])
        rows.append((tier, key, code, row, o, why))
    return rows, [o for o in outputs if o["channel"] not in reached]


def _pr_plan(reading, snap, identity, dsp_settings=None):
    out = []
    rows, unreached = pr_reach(reading, snap, identity)
    for _tier, _key, code, row, o, why in rows:
        if o is None:
            for field in sorted(f for f in row if f not in BOOKKEEPING):
                out.append(_said(field, code, row[field], None, "unknown", why, category="audio"))
            continue
        out += _pr_channel_rows(code, row, o, reading.get("rate"))
    for o in unreached:
        out.append(_said("channel", "Output %d" % o["channel"], None, "muted" if o["muted"] else "on", "unknown",
                         "no row of this version is on this output", category="audio",
                         path=_pr_at(1280 + o["slot"] - 1)))
    out += _pr_preset_rows(snap, reading, dsp_settings) if _pr_known(reading) else _pr_unknown_preset_rows(snap)
    rank = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    out.sort(key=lambda r: rank.get(r["category"], len(rank)))
    return out


def _pr_unknown_preset_rows(snap):
    """The version's stated preset settings against a model whose layout is not known: each `unknown`."""
    st = _state()
    settings = snap.get(st.PRESET_SETTINGS) if isinstance(snap.get(st.PRESET_SETTINGS), dict) else {}
    out = []
    for path in st._PRESET_FIELDS:
        value = st._preset_leaf(settings, path)
        if value is not None:
            category = "audio" if path.startswith("sources.") or path == "input_gain_db" else "system"
            out.append(_said(path, "preset", value, None, "unknown", PR_LAYOUT_UNKNOWN, category=category))
    return out


def _pr_device(reading):
    if not _pr_known(reading):
        d = reading["device"]
        return {"dev": d["dev"], "name": None, "verified": False, "clock_hz": None, "clock_assumed_hz": None,
                "layout": None, "note": "a Mosconi model the reader has not checked (%s): the PICO 6/8-2's container, "
                "its channel layout not known" % d["extension"]}
    d, fw, rate = reading["device"], reading["firmware"], reading["rate"]
    note = ("read on one sample preset only; outputs 1-8 are the file's memory slots %s; firmware %s; rate byte %s"
            % (", ".join(str(s) for s in _mosconi().CHANNEL_SLOTS), fw["version"] if fw else "not stored",
               rate["byte"]))
    return {"dev": d["dev"], "name": "%s %s" % (d["vendor"], d["name"]), "verified": False,
            "clock_hz": rate["hz"], "clock_assumed_hz": None if rate["hz"] else d["rate_hz"], "layout": "pico-6-8-2",
            "note": note}


def read_pr(file_path):
    """`(0, reading)`: the `.PR<n>` read by `mosconi_pr.read_pr`, which hashes it before the read and after -- or `(2,
    refusal)` it cannot be read (`io`, `model`, `format`, `truncated`), `(3, refusal)` it changed while it was read.
    The one read `compare-file` and `propose --from-file` share on a `.PR15`."""
    mp = _mosconi()
    try:
        return EXIT_COMPARED, mp.read_pr(file_path)
    except mp.PrError as exc:
        code = EXIT_CHANGED if exc.kind == "changed" else EXIT_UNREADABLE
        return code, refusal(mp.warning_for(file_path), os.path.basename(file_path), exc.kind, str(exc))


def _compare_pr(journal, file_path):
    """`compare_journal` for a `.PR<n>`: exit 0 compared, 2 unreadable (`io`, `model`, `format`, `truncated`,
    `interpret`), 3 changed while read. The reader hashes the file before it reads it and after."""
    code, reading = read_pr(file_path)
    if code != EXIT_COMPARED:
        return code, reading
    return compare_pr_reading(journal, reading, os.path.basename(file_path))


def compare_pr_reading(journal, reading, name):
    """`(exit code, JSON object)`: a version (`load_journal`'s triple, or the pair) against a `.PR<n>` `read_pr` read --
    0 compared, 2 `interpret` (the file was read and could not be compared)."""
    snap, identity = journal[:2]
    dsp_settings = journal[2] if len(journal) > 2 and isinstance(journal[2], dict) else {}
    try:
        rows = _pr_plan(reading, snap, identity, dsp_settings)
        device = _pr_device(reading)
    except Exception as exc:  # noqa: BLE001 -- past the read, a failure is the file's, its type named
        return EXIT_UNREADABLE, refusal(reading["warning"], name, "interpret", "the file was read and could not be compared "
                                        "(%s: %s)" % (type(exc).__name__, exc), md5=reading["file"]["md5"])
    return EXIT_COMPARED, {
        "contract": CONTRACT, "warning": reading["warning"], "warning_uk": warning_uk(reading["warning"]),
        "device": device, "checked_model": False,
        "file": _file_block(name, reading["file"]["md5"]), "counts": _counts(rows), "rows": rows}


def _cell(value):
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, float):
        return "%g" % value
    if isinstance(value, dict):
        return " ".join("%s=%s" % (k, _cell(v)) for k, v in sorted(value.items()))
    if isinstance(value, list):
        return "; ".join(_cell(v) for v in value)
    return str(value)


def render(result, version):
    """The table a person reads: the warning, the file and the model, the counts, then one row a line."""
    f, d = result["file"], result["device"]
    lines = [result["warning"], "",
             "version %s against %s (md5 %s, saved %s%s)" % (version, f["name"], f["md5"], f["saved"],
                                                              ", PC-Tool %s" % f["pctool"] if f["pctool"] else ""),
             "model: %s (Dev %s) -- %s" % (d.get("name") or "unknown", d.get("dev"),
                                          "checked" if result["checked_model"] else "NOT CHECKED: read at your own risk"),
             ] + (["read: " + d["note"]] if d.get("layout") in [m["layout"] for m in _jl().MODELS.values()] else []) + [
             "rows: " + ", ".join("%d %s" % (n, r) for r, n in result["counts"]["result"].items()), ""]
    head = ("result", "category", "channel", "parameter", "journal", "file")
    table = [head] + [(r["result"], r["category"], r["channel"], r["parameter"], _cell(r["journal"]), _cell(r["file"]))
                      for r in result["rows"]]
    widths = [min(max(len(str(row[i])) for row in table), 40) for i in range(len(head))]
    for row in table:
        lines.append("  ".join(str(c)[:40].ljust(w) for c, w in zip(row, widths)).rstrip())
    reasons = [r for r in result["rows"] if r["result"] == "unknown"]
    if reasons:
        lines += ["", "unknown, and why:"]
        lines += ["  %s %s: %s" % (r["channel"], r["parameter"], r["reason"]) for r in reasons]
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------------------- a .vx5proj (v3.3.4)
# The JL Audio VX700/5's project, read by `rew_tool/jl_vx5proj/`: one preset of it, always named (`file_preset`), in
# the same rows and top level as a `.pct6`. A row's `path` is the preset's `Settings` of the output, an attribute
# named (`.../Settings[@Preset_Id='0']/@Level_Trim`).


def vx_refusal(name, kind, message, md5=None, presets=None):
    """A `.vx5proj`'s refusal: `refusal`'s keys, and `file_presets` -- the file's presets' names -- on a `file_preset`
    one (exit 4)."""
    out = refusal(_jl().WARNING, name, kind, message, md5=md5)
    if kind == "file_preset":
        out["file_presets"] = list(presets or [])
    return out


def read_vx(file_path):
    """`(0, project)`: the `.vx5proj` read by `jl_vx5proj.read_project`, which hashes it before the read and after --
    or `(2, refusal)` it cannot be read (`io`, `model`, `xml`, `format`), `(3, refusal)` it changed while it was read.
    The one read compare-file and both `--from-file` verbs share on a `.vx5proj`."""
    jl = _jl()
    try:
        return EXIT_COMPARED, jl.read_project(file_path)
    except jl.VxError as exc:
        code = EXIT_CHANGED if exc.kind == "changed" else EXIT_UNREADABLE
        return code, vx_refusal(os.path.basename(file_path), exc.kind, str(exc))


def vx_reading(project, name, file_preset=None):
    """`(0, reading)`: the preset `file_preset` names, read by `jl_vx5proj.interpret` -- or `(2, refusal)` (`model`:
    the tree names another device; `format`), `(4, refusal)` no preset named on a file of several, or a name it does
    not hold (`file_preset`, the names in `file_presets`)."""
    jl = _jl()
    try:
        return EXIT_COMPARED, jl.interpret(project, file_preset)
    except jl.VxError as exc:
        code = EXIT_FILE_PRESET if exc.kind == "file_preset" else EXIT_UNREADABLE
        return code, vx_refusal(name, exc.kind, str(exc), md5=project.md5, presets=exc.presets)


def compare_vx_doc(journal, project, name, file_preset=None):
    """`(exit code, JSON object)`: a version (`load_journal`'s triple, or the pair) against one preset of a project
    `read_vx` read: 0 compared, 2 the preset cannot be read, 4 `file_preset`."""
    code, reading = vx_reading(project, name, file_preset)
    if code != EXIT_COMPARED:
        return code, reading
    return compare_vx_reading(journal, reading, name)


#: A delay matches within half a sample at 96 kHz: the file holds whole samples (1/96 ms).
VX_TOL_MS = 1 / 192
VX_NO_PHASE = "this model has no phase control: a polarity switch and an all-pass only"
VX_NO_SWITCH = "the file decodes no such switch"
VX_EQ_OFF = ("the file's EQ is switched off as a whole (Equalizer Enabled=0): its bands do nothing, so none is "
             "compared")


def vx_skipped_text(band):
    """Why a band of the file is not read, as a sentence: "the file's band has no frequency or no Q ..."."""
    return "the file's band has %s" % band["why"]
VX_LOW_SHELF = ("band 0 is read as a low shelf because the file sets Low_Shelf=1; that the flag works on band 0 is not "
                "confirmed on TüN's screen")
VX_NO_SETTING = "the file decodes no such setting"


def _vx_settings_path(o, attr):
    return "%s/@%s" % (o["path"], attr)


def _vx_band_path(o, preset_id, index):
    return "/VXAllData/Equalizers/Preset[@Preset_Id='%s']/Equalizer[@Class='%s'][@Local_Index='%d']/Band[@Index='%d']" % (
        preset_id, o["class"], o["index"], index)


def _vx_leg_text(leg):
    if leg["state"] == "off":
        return "OFF (stored: %g Hz)" % leg["frequency_hz"]
    if leg["state"] == "undecoded":
        return "type %r (not decoded) at %g Hz" % (leg["type_code"], leg["frequency_hz"])
    return "%s %d dB/oct at %g Hz" % (leg["family"], leg["slope_db_oct"], leg["frequency_hz"])


def _vx_band_text(band):
    return "%s %g Hz %+g dB Q%g" % (band["type"], round(band["frequency_hz"], 2), band["gain_db"], round(band["q"], 2))


def vx_output_text(o):
    """An output of the file in a few words: the owner's name in it, fed or silent."""
    return "%s, %s" % (o["name"] or "no name", "fed" if o["routed"] else "silent: no mixer input feeds it")


def vx_delay_unknown(o):
    """Why an output's delay is not read as a value, or None: a total past what the DSP plays."""
    if o["clamped"]:
        return ("the file's total delay is %d samples (%.4f ms), over the %d the DSP plays: the DSP clamps it, and what "
                "it plays is not in the file" % (o["delay_samples"], o["delay_ms"], _jl().MAX_SAMPLES))
    return None


def vx_delay_notes(reading):
    """`[(row id, note)]`: each output whose delay the reader rounded onto the 96 kHz grid, as it said so."""
    return [(o["row_id"], o["delay_note"]) for o in reading["outputs"] if o.get("delay_note")]


def vx_leg_undecoded(have):
    if have["state"] == "undecoded":
        return "the file holds a filter type %r this reader does not decode" % have["type_code"]
    return None


def _vx_leg_rows(code, leg, want, have, path):
    undecoded = vx_leg_undecoded(have)
    if want in (None, "OFF"):
        if undecoded:
            return [_said(leg + ".slope", code, "OFF", _vx_leg_text(have), "unknown", undecoded, category="audio",
                          path=path)]
        return [_said(leg + ".slope", code, "OFF", _vx_leg_text(have), "match" if have["state"] == "off" else "differs",
                      None, category="audio", path=path)]
    if not isinstance(want, dict):
        return [_said(leg, code, want, _vx_leg_text(have), "unknown", "the version's leg is not a filter this "
                      "comparison reads", category="audio", path=path)]
    if undecoded:
        return [_said(leg, code, want, _vx_leg_text(have), "unknown", undecoded, category="audio", path=path)]
    rows = []
    off_kept = _configured_off(want)
    if have["state"] == "off" and not off_kept:
        return [_said(leg + ".slope", code, want.get("slope"), _vx_leg_text(have), "differs", None, category="audio",
                      path=path)]
    family = _PR_FAMILY.get(str(want.get("type", "")).upper())
    if have["state"] == "off":
        rows.append(_said(leg + ".type", code, want.get("type"), None, "unknown",
                          "the file keeps no filter type for a leg switched off", category="audio", path=path))
    elif family is None or family not in ("LR", "BW"):
        rows.append(_said(leg + ".type", code, want.get("type"), have["family"], "unknown",
                          "the file has no code for the type %r" % want.get("type"), category="audio", path=path))
    else:
        rows.append(_said(leg + ".type", code, want.get("type"), have["family"],
                          "match" if family == have["family"] else "differs", None, category="audio", path=path))
    if want.get("f") is not None:
        rows.append(_pr_number(leg + ".f", code, want["f"], have["frequency_hz"], _TOL_HZ, path))
    if off_kept:
        rows.append(_said(leg + ".slope", code, "OFF", _vx_leg_text(have),
                          "match" if have["state"] == "off" else "differs", None, category="audio", path=path))
    elif want.get("slope") is not None:
        rows.append(_pr_equal(leg + ".slope", code, want["slope"], have["slope_db_oct"], path))
    else:
        rows.append(_said(leg + ".slope", code, None, _vx_leg_text(have), "unknown", "the version records no slope",
                          category="audio", path=path))
    return rows


def vx_pair_bands(want_bands, active):
    """`[(version band, file band or None)]`: each band of the version with the first unpaired active band of the file
    of its type at its frequency -- never by index: TüN re-sorts the bands, so an index is no identity --, and the
    file's bands left over. The one pairing compare-file and `propose --from-file` share."""
    claimed, pairs = set(), []
    for band in want_bands:
        pick = None
        if isinstance(band, dict) and isinstance(band.get("f"), (int, float)) and not isinstance(band.get("f"), bool):
            pick = next((b for b in active if b["index"] not in claimed and b["type"] == band.get("type")
                         and abs(b["frequency_hz"] - float(band["f"])) <= _TOL_HZ + 1e-9), None)
        if pick is not None:
            claimed.add(pick["index"])
        pairs.append((band, pick))
    return pairs, [b for b in active if b["index"] not in claimed]


def vx_trim_unknown(o):
    """Why an output's EQ gains are not read as all of it, or None: a nonzero EQ `Trim`, which the reader does not
    decode."""
    trim = o["eq"]["trim_db"]
    if trim:
        return ("the file's EQ Trim is %g, which this reader does not decode: the bands' gains are read without it"
                % trim)
    return None


def _vx_eq_rows(code, row, o, preset_id):
    eq = o["eq"]
    # the bands that hold a gain, on or switched off on their own (`Band/@Enabled`, the file's bypass)
    bands = sorted(eq["active"] + eq["bypassed"], key=lambda b: b["index"])
    skipped = [b for b in eq["bands"] if b["state"] == "skipped" and b["gain_db"] != 0]
    out = []
    eq_path = _vx_band_path(o, preset_id, 0).rsplit("/Band", 1)[0]
    trim = vx_trim_unknown(o)
    if trim:
        out.append(_said("eq.trim_db", code, None, eq["trim_db"], "unknown", trim, category="audio",
                         path=eq_path + "/@Trim"))
    for b in skipped:
        out.append(_said("eq[%d]" % b["index"], code, None, _vx_band_text(b), "unknown", vx_skipped_text(b),
                         category="audio", path=_vx_band_path(o, preset_id, b["index"])))
    if row.get("eq") is None:
        if bands:
            out.append(_said("eq", code, None, [_vx_band_text(b) for b in bands], "unknown",
                             "the version does not record this channel's EQ", category="audio", path=eq_path))
        return out
    pairs, left = vx_pair_bands(row["eq"], bands)
    if not eq["enabled"]:
        # the whole EQ is off: what it stores does nothing, so no band of the version is held against it
        for band, found in pairs:
            label = ("eq[%d]" % found["index"]) if found is not None else "eq %s %s Hz" % (
                band.get("type") if isinstance(band, dict) else band,
                "%g" % band["f"] if isinstance(band, dict) and isinstance(band.get("f"), (int, float)) else None)
            out.append(_said(label, code, band, _vx_band_text(found) if found is not None else None, "unknown",
                             VX_EQ_OFF, category="audio",
                             path=_vx_band_path(o, preset_id, found["index"]) if found is not None else eq_path))
        for found in left:
            out.append(_said("eq[%d]" % found["index"], code, None, _vx_band_text(found), "unknown", VX_EQ_OFF,
                             category="audio", path=_vx_band_path(o, preset_id, found["index"])))
        return out
    for band, found in pairs:
        if found is None:
            f = band.get("f") if isinstance(band, dict) else None
            out.append(_said("eq %s %s Hz" % (band.get("type") if isinstance(band, dict) else band,
                                              "%g" % f if isinstance(f, (int, float)) else f),
                             code, band, None, "differs", "the file holds no %s band at %s Hz" % (
                                 band.get("type") if isinstance(band, dict) else band, f), category="audio"))
            continue
        name, path = "eq[%d]" % found["index"], _vx_band_path(o, preset_id, found["index"])
        if found["type"] == "LSH" and band.get("type") == "LSH":
            out.append(_said(name + ".type", code, "LSH", "LSH", "unknown", VX_LOW_SHELF, category="audio",
                             path=path))
        else:
            out.append(_pr_equal(name + ".type", code, band.get("type"), found["type"], path))
        out.append(_pr_number(name + ".f", code, band.get("f"), round(found["frequency_hz"], 4), _TOL_HZ, path))
        if band.get("gain_db") is not None:
            out.append(_pr_number(name + ".gain_db", code, band["gain_db"], found["gain_db"], _TOL_DB, path))
        else:
            out.append(_said(name + ".gain_db", code, None, found["gain_db"], "unknown",
                             "the version records no gain for this band", category="audio", path=path))
        if band.get("q") is not None:
            out.append(_pr_number(name + ".q", code, band["q"], round(found["q"], 4), _TOL_Q, path))
        else:
            out.append(_said(name + ".q", code, None, round(found["q"], 4), "unknown",
                             "the version records no Q for this band", category="audio", path=path))
        if band.get("bypass") or found["state"] == "bypassed":
            out.append(_pr_equal(name + ".bypass", code, bool(band.get("bypass")), found["state"] == "bypassed",
                                 path + "/@Enabled"))
    for found in left:
        out.append(_said("eq[%d]" % found["index"], code, None, _vx_band_text(found)
                         + (" (switched off)" if found["state"] == "bypassed" else ""), "differs",
                         "the version holds no such band", category="audio",
                         path=_vx_band_path(o, preset_id, found["index"])))
    return out


def _vx_channel_rows(code, row, o, preset_id):
    out = []
    not_recorded = "the version does not record it"
    for field in sorted(row):
        if field in BOOKKEEPING or field in ("gain_db", "ta_ms", "polarity", "phase_deg", "mute", "off", "eq",
                                             "eq_bypass", "hp", "lp"):
            continue
        out.append(_said(field, code, row[field], None, "unknown", "a field this comparison does not know",
                         category="audio"))
    at = _vx_settings_path(o, "Level_Trim")
    if row.get("gain_db") is not None:
        out.append(_pr_number("gain_db", code, row["gain_db"], o["level_db"], _TOL_DB, at))
    else:
        out.append(_said("gain_db", code, None, o["level_db"], "unknown", not_recorded, category="audio", path=at))
    at = _vx_settings_path(o, "Extra_Delay")
    clamped = vx_delay_unknown(o)
    if clamped:
        out.append(_said("ta_ms", code, row.get("ta_ms"), round(o["delay_ms"], 4), "unknown", clamped,
                         category="audio", path=at))
    elif row.get("ta_ms") is not None:
        # compared with the exact total (whole samples), shown to 4 places: half a sample is 0.0052 ms
        got = _pr_number("ta_ms", code, row["ta_ms"], o["delay_samples"] / _jl().SAMPLES_PER_MS, VX_TOL_MS, at)
        out.append(dict(got, file=round(o["delay_ms"], 4)))
    else:
        out.append(_said("ta_ms", code, None, round(o["delay_ms"], 4), "unknown", not_recorded, category="audio",
                         path=at))
    at = _vx_settings_path(o, "Positive")
    if row.get("polarity") in _POLARITY:
        out.append(_pr_equal("polarity", code, row["polarity"], o["polarity"], at))
    else:
        out.append(_said("polarity", code, row.get("polarity"), o["polarity"], "unknown", not_recorded,
                         category="audio", path=at))
    if row.get("phase_deg") is not None:
        out.append(_said("phase_deg", code, row["phase_deg"], None, "unknown", VX_NO_PHASE, category="audio"))
    if row.get("mute") is not None:
        out.append(_said("mute", code, row["mute"], None, "unknown", "the file holds no mute switch; in this preset "
                         "this output is %s" % ("fed by %d mixer input%s" % (len(o["sources"]), "s" if len(
                             o["sources"]) > 1 else "") if o["routed"] else "fed by no mixer input: silent"),
                         category="audio"))
    if row.get("off") is not None:
        out.append(_said("off", code, row["off"], None, "unknown", VX_NO_SWITCH, category="audio"))
    at = _vx_band_path(o, preset_id, 0).rsplit("/Band", 1)[0] + "/@Enabled"
    if row.get("eq_bypass") is not None:
        out.append(_pr_equal("eq_bypass", code, bool(row["eq_bypass"]), not o["eq"]["enabled"], at))
    elif not o["eq"]["enabled"]:
        out.append(_said("eq_bypass", code, None, True, "unknown", "the file's EQ is switched off as a whole; the "
                         "version does not record the switch", category="audio", path=at))
    if not o["routed"]:
        out.append(_said("routing", code, None, "silent", "unknown", "no mixer input feeds this output in this "
                         "preset: it is silent, and the journal records no routing", category="audio",
                         path=o["path"].replace("/Outputs/Output", "/Mixers/Mixer").rsplit("/Settings", 1)[0]))
    if o["all_pass"]["on"]:
        out.append(_said("all_pass", code, None, "%g Hz Q%g" % (o["all_pass"]["frequency_hz"], o["all_pass"]["q"]),
                         "unknown", "the file's all-pass is on; the journal records no all-pass", category="audio",
                         path=_vx_settings_path(o, "All_Pass_Mode")))
    for leg in ("hp", "lp"):
        if leg in row:
            side = "High_Pass_Filter" if leg == "hp" else "Low_Pass_Filter"
            out += _vx_leg_rows(code, leg, row[leg], o["high_pass" if leg == "hp" else "low_pass"],
                                _vx_settings_path(o, side))
    out += _vx_eq_rows(code, row, o, preset_id)
    return out


def vx_reach(reading, snap, identity):
    """`(rows, unreached)`: every row of the version, in the comparison's order, with the file's output its slot names
    -- `(tier, key, code, row, output or None, why not)` -- and the outputs no row is on. A row of tier `channels`
    reaches the output whose profile row id its `slot` is (`Analog 1`...`S/PDIF out 2`, the letter case aside). The one
    rule compare-file and `propose --from-file` reach a `.vx5proj`'s outputs by."""
    outputs = reading["outputs"]
    by_slot = {o["row_id"].upper(): o for o in outputs}
    names = ", ".join(o["row_id"] for o in outputs)
    tiers = [t for t in _state().tier_names(snap) if isinstance(snap.get(t), dict)]
    planned = []
    for tier in tiers:
        for key, row in snap[tier].items():
            entry = identity.get(key) or {}
            slot = " ".join(str(entry.get("slot") or "").split()).upper()
            order = next((i for i, o in enumerate(outputs) if o["row_id"].upper() == slot), len(outputs))
            planned.append((tiers.index(tier), order, slot or "~", key, tier, row, entry, slot))
    rows, reached = [], set()
    for _t, _o, _s, key, tier, row, entry, slot in sorted(planned, key=lambda p: p[:4]):
        code = entry.get("code") or key
        why, o = None, None
        if tier != "channels":
            why = "the file's outputs are not mapped for the tier %r" % tier
        elif not slot:
            why = "project.json gives this channel no slot"
        else:
            o = by_slot.get(slot)
            if o is None:
                why = "this model has no output %s (its outputs: %s)" % (entry.get("slot"), names)
        if o is not None:
            reached.add(o["row_id"])
        rows.append((tier, key, code, row, o, why))
    return rows, [o for o in outputs if o["row_id"] not in reached]


def _vx_preset_rows(snap):
    st = _state()
    settings = snap.get(st.PRESET_SETTINGS) if isinstance(snap.get(st.PRESET_SETTINGS), dict) else {}
    out = []
    for path in st._PRESET_FIELDS:
        value = st._preset_leaf(settings, path)
        if value is not None:
            category = "audio" if path.startswith("sources.") or path == "input_gain_db" else "system"
            out.append(_said(path, "preset", value, None, "unknown", VX_NO_SETTING, category=category))
    return out


def _vx_plan(reading, snap, identity):
    out = []
    pid = reading["preset"]["id"]
    rows, unreached = vx_reach(reading, snap, identity)
    for _tier, _key, code, row, o, why in rows:
        if o is None:
            for field in sorted(f for f in row if f not in BOOKKEEPING):
                out.append(_said(field, code, row[field], None, "unknown", why, category="audio"))
            continue
        out += _vx_channel_rows(code, row, o, pid)
    for o in unreached:
        out.append(_said("channel", o["row_id"], None, vx_output_text(o), "unknown",
                         "no row of this version is on this output", category="audio", path=o["path"]))
    out += _vx_preset_rows(snap)
    rank = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    out.sort(key=lambda r: rank.get(r["category"], len(rank)))
    return out


def vx_device(reading):
    """compare-file's `device` for one preset of a `.vx5proj`: the model, 96 kHz, and a note naming the preset."""
    d, p = reading["device"], reading["preset"]
    note = ("file preset %r (ID %s) of %d: %s; delays in samples at 96 kHz, the unit's rate (the file states none); "
            "levels in TüN's screen numbers (the file's + 12 dB); `saved` is the file's Mod_Date, a date only"
            % (p["name"], p["id"], len(reading["presets"]), ", ".join(reading["presets"])))
    rounded = vx_delay_notes(reading)
    if rounded:
        note += "; " + "; ".join("%s: %s" % pair for pair in rounded)
    return {"dev": d["dev"], "name": d["name"], "verified": False, "clock_hz": d["rate_hz"], "clock_assumed_hz": None,
            "layout": d["layout"], "note": note}


def compare_vx_reading(journal, reading, name):
    """`(exit code, JSON object)`: a version (`load_journal`'s triple, or the pair) against one preset of a `.vx5proj`
    as `jl_vx5proj.interpret` read it -- 0 compared, 2 `interpret` (the preset was read and could not be compared)."""
    snap, identity = journal[:2]
    try:
        rows = _vx_plan(reading, snap, identity)
        device = vx_device(reading)
    except Exception as exc:  # noqa: BLE001 -- past the read, a failure is the file's, its type named
        return EXIT_UNREADABLE, vx_refusal(name, "interpret", "the file was read and could not be compared (%s: %s)"
                                           % (type(exc).__name__, exc), md5=reading["file"]["md5"])
    return EXIT_COMPARED, {
        "contract": CONTRACT, "warning": reading["warning"], "warning_uk": warning_uk(reading["warning"]),
        "device": device, "checked_model": False,
        "file": _file_block(name, reading["file"]["md5"], reading["file"]["saved"]), "counts": _counts(rows),
        "rows": rows}
