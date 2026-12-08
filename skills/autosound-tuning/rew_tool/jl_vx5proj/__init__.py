"""jl_vx5proj -- read a JL Audio VX700/5 project file (`.vx5proj`, saved by JL Audio's TüN app). Read only.

    project = read_project("car.vx5proj")       # the file, hashed before and after the read, parsed safely
    project.presets                              # [{id, name}], the Valet left out
    reading = interpret(project, "Preset 1")     # one preset's nine outputs, in TüN's screen numbers

The file's description is the author's (FORMAT.md beside this file). What this reader takes from it:

* **The presets** by `Name`, never by `Preset_Id` (TüN renumbers them) and never by `Is_Current`: the preset is always
  named. The Valet (`4294967295`) is no preset.
* **The nine outputs**, each by its pair `(Class, Local_Index)` -- `OUTPUTS` maps the profile's row ids onto them. The
  owner's names in the file are shown beside the row, never used to map. `Input` nodes (`normal`, `spdif`) are the
  inputs: no row.
* **Level**: TüN's screen shows `Level_Trim + 12` dB; that is the level read.
* **Delay**: a distance is `round(inches x 64/9)` samples (9/64 inch is one sample at 96 kHz, 342.9 m/s); the total is
  `Extra_Delay x 96 + (Nmax - Nown)` samples, `Nmax` the preset's farthest output. An `Extra_Delay` off the 96 kHz grid
  is taken to the nearest sample, and said. A total above 1940 samples (20.2083 ms) is flagged: the DSP clamps it.
* **Crossovers** (`bw_6` ... `lr_48`, `off`), **polarity** (`Positive`), the **all-pass** where it is on.
* **EQ**: ten bands as a set -- TüN re-sorts them, so their index is no identity. `High_Shelf="1"` makes band 9 a
  high shelf, `Low_Shelf="1"` band 0 a low shelf (unconfirmed on TüN's screen, said). Skipped and named: a band of no
  frequency or no Q, a band or an EQ switched off.
* **Routing** only as fed or silent: an output no mixer input reaches in the preset is silent, and said.

Not read: the mixer's levels, the inputs' sensitivity, the outputs' `Target`, the fader and sub-level membership,
`Standalone_Data`.

The XML is parsed with the standard library, with no entity expansion and no network: a DOCTYPE other than the plain
`<!DOCTYPE vx_xml>`, and any entity declaration, is refused before the parser sees the bytes. Nothing here writes
anything, anywhere: the file is opened only for reading, hashed before the read and after, and a file that changed in
between is refused (`changed`).
"""

import hashlib
import math
import os
import re
import xml.etree.ElementTree as ET

#: Shown with every result, refusals too.
WARNING = (
    "Reading .vx5proj is checked on two sample projects of one model, the JL Audio VX700/5, and only some of its "
    "values against TüN's screens. Treat every value as unconfirmed: check it against TüN's screens before relying "
    "on it.")
#: The same warning in Ukrainian (through the Advisor, `scripts/autosound_ai.py ask`), for compare-file's `warning_uk`.
WARNING_UK = (
    "Зчитування .vx5proj перевірено на двох зразках проєктів однієї моделі — JL Audio VX700/5, і лише деякі з його "
    "значень — з екранами TüN. Вважайте кожне значення непідтвердженим: перш ніж покладатися на нього, звірте його з "
    "екранами TüN.")
#: Shown with every result, in the text and in `--json`: whose the description and the samples are.
CREDIT = "The VX700/5 project file description and both sample projects are from the author, Konstantin."

EXTENSION = ".vx5proj"
VENDOR = "JL Audio"
DEVICE = {"dev": "vx_700_5", "vendor": VENDOR, "name": "VX700/5", "extension": EXTENSION, "rate_hz": 96000}
#: The models whose layout this reader knows, by the file's `Device_Type` (`MODEL_CODE`). `rew_tool/readers.py` holds
#: the registry to it.
MODELS = {DEVICE["dev"]: {"name": "%s %s" % (VENDOR, DEVICE["name"]), "layout": "vx700-5"}}
MODEL_CODE = "device_type"
#: The profile's row id -> the file's `(Class, Local_Index)`, in the profile's order.
OUTPUTS = (("Analog 1", "analog", 0), ("Analog 2", "analog", 1), ("Analog 3", "analog", 2), ("Analog 4", "analog", 3),
           ("Analog 5", "analog", 4), ("Pre-out 1", "pre_out", 0), ("Pre-out 2", "pre_out", 1),
           ("S/PDIF out 1", "spdif", 0), ("S/PDIF out 2", "spdif", 1))
VALET_ID = "4294967295"
SAMPLES_PER_MS = 96
#: One sample of sound travel at 96 kHz is 9/64 inch: samples per inch.
SAMPLES_PER_INCH = 64 / 9
#: The limit on the TOTAL delay: 1940 samples, 20.2083 ms. Above it the DSP clamps.
MAX_SAMPLES = 1940
#: TüN's screen shows the file's `Level_Trim` this much higher.
SCREEN_OFFSET_DB = 12.0
#: A crossover type code -> (family, dB/oct); `off` is no filter.
FILTER_TYPES = {"bw_6": ("BW", 6), "bw_12": ("BW", 12), "bw_18": ("BW", 18), "bw_24": ("BW", 24), "bw_36": ("BW", 36),
                "bw_48": ("BW", 48), "lr_12": ("LR", 12), "lr_24": ("LR", 24), "lr_48": ("LR", 48)}
EQ_BANDS = 10
NOT_READ = ["the mixer's levels (an output is read only as fed or silent)", "the inputs' sensitivity",
            "the outputs' Target codes", "the fader and sub-level membership", "Standalone_Data"]
#: A file larger than this is no project TüN saves (the samples are under 90 kB).
MAX_BYTES = 16 * 1024 * 1024
_ROUND_NOTE = 1e-6
_DOCTYPE = "<!DOCTYPE vx_xml>"


class VxError(ValueError):
    """A file or a preset this reader does not read. `kind` says why in one word: io, model, format, xml, changed,
    file_preset. On `file_preset`, `presets` holds the file's presets' names."""

    def __init__(self, kind, message, presets=None):
        super().__init__(message)
        self.kind = kind
        self.presets = presets


class Project:
    """A `.vx5proj` read and parsed: `root` the XML tree, `presets` `[{id, name}]` in the file's order (the Valet left
    out), and the file's `name`, `md5`, `sha256`, `data` (its bytes)."""

    def __init__(self, root, data, name):
        self.root = root
        self.data = data
        self.name = name
        self.md5 = hashlib.md5(data).hexdigest()
        self.sha256 = hashlib.sha256(data).hexdigest()
        self.presets = _presets(root)


def is_project_path(path):
    """True for a name with the `.vx5proj` extension, case aside."""
    return os.path.splitext(str(path))[1].lower() == EXTENSION


def describe(code):
    """The model a `Device_Type` names, as far as this reader knows it: `{dev, vendor, name, verified, layout}`. Only
    the VX700/5 has a name and a layout; `verified` is false for it too."""
    code = str(code)
    known = MODELS.get(code) or {}
    return {"dev": code, "vendor": VENDOR, "name": known.get("name"), "verified": False, "layout": known.get("layout")}


def _sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read(MAX_BYTES + 1)


def _refuse_entities(_name, *_args):
    raise VxError("xml", "the file declares an entity: refused, nothing expanded")


def _parse_xml(data):
    """The bytes -> the root element, safely: UTF-8 text, at most one DOCTYPE and that one the plain `<!DOCTYPE
    vx_xml>`, no `<!ENTITY` anywhere -- checked on the text before the parser sees it --, and the parser told to refuse
    an entity declaration and an external reference besides."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise VxError("xml", "not a project: the file is not UTF-8 text") from None
    if "<!ENTITY" in text:
        raise VxError("xml", "the file declares an entity: refused, nothing expanded")
    doctypes = [m.group(0) for m in re.finditer(r"<!DOCTYPE[^>]*>?", text)]
    if len(doctypes) > 1 or (doctypes and doctypes[0] != _DOCTYPE):
        raise VxError("xml", "the file's DOCTYPE is not the plain %s TüN writes: refused" % _DOCTYPE)
    parser = ET.XMLParser()
    expat = getattr(parser, "parser", None)
    if expat is not None:
        expat.EntityDeclHandler = _refuse_entities
        expat.UnparsedEntityDeclHandler = _refuse_entities
        expat.ExternalEntityRefHandler = _refuse_entities
    try:
        parser.feed(text)
        return parser.close()
    except ET.ParseError as exc:
        raise VxError("xml", "not a project: the XML does not parse (%s)" % exc) from None


def device_type(root):
    """The `Device_Type` the file names, or None."""
    node = root.find("Device_Type")
    return node.get("Device_Type") if node is not None else None


def _check_device(root):
    code = device_type(root)
    if code not in MODELS:
        raise VxError("model", "the file is for device type %r; this reader reads %s (%r) only: another model's "
                      "layout is not known, so nothing is read" % (code, MODELS[DEVICE["dev"]]["name"], DEVICE["dev"]))


def _presets(root):
    holder = root.find("Presets")
    if holder is None:
        return []
    out = []
    for group in ("Enabled", "Disabled"):
        for p in holder.findall(group + "/Preset"):
            if p.get("ID") != VALET_ID and p.get("Name") is not None:
                out.append({"id": p.get("ID"), "name": p.get("Name")})
    return out


def parse_project(data, name=""):
    """A `Project` from a file's bytes, in memory: the XML parsed safely, the root `VXAllData`, the device the
    VX700/5. Raises `VxError` (`xml`, `format`, `model`)."""
    if len(data) > MAX_BYTES:
        raise VxError("format", "the file is over %d MiB: no project TüN saves" % (MAX_BYTES // (1024 * 1024)))
    root = _parse_xml(data)
    if root.tag != "VXAllData":
        raise VxError("format", "not a VX project: the root is <%s>, not <VXAllData>" % root.tag)
    _check_device(root)
    return Project(root, data, name)


def read_project(path):
    """The project at `path`: a `.vx5proj` by name, hashed before the read and after, then `parse_project`. Raises
    `VxError`: `model` (not a `.vx5proj` name, another device), `io`, `xml`, `format`, `changed`."""
    name = os.path.basename(str(path))
    if not is_project_path(name):
        raise VxError("model", "%s is not a %s file: this reader reads JL Audio VX700/5 projects" % (name, EXTENSION))
    try:
        size = os.path.getsize(path)
        if size > MAX_BYTES:            # said before anything is hashed: a size is no change (`changed`)
            raise VxError("format", "the file is %d bytes, over %d MiB: no project TüN saves"
                          % (size, MAX_BYTES // (1024 * 1024)))
        before = _sha256(path)
        data = _read_bytes(path)
        after = _sha256(path)
    except OSError as exc:
        raise VxError("io", "the file cannot be read: %s" % exc) from None
    if hashlib.sha256(data).hexdigest() != before or after != before:
        raise VxError("changed", "the file changed while it was read: read it again once nothing is saving it")
    return parse_project(data, name)


def pick_preset(project, name):
    """The preset `name` names, `{id, name}`. With no name, a file of one preset gives that one. Raises `VxError`
    `file_preset`, the names in `presets`, for no name on a file of several, a name the file does not hold, or a name
    two presets share. `Is_Current` is never read."""
    names = [p["name"] for p in project.presets]
    if not names:
        raise VxError("format", "the file holds no preset")
    if name is None:
        if len(names) == 1:
            return project.presets[0]
        raise VxError("file_preset", "the file holds %d presets (%s): name the one to read" % (
            len(names), ", ".join(names)), presets=names)
    found = [p for p in project.presets if p["name"] == name]
    if not found:
        raise VxError("file_preset", "the file holds no preset named %r; its presets: %s" % (name, ", ".join(names)),
                      presets=names)
    if len(found) > 1:
        raise VxError("file_preset", "the file holds %d presets named %r: which is meant is not known"
                      % (len(found), name), presets=names)
    return found[0]


def _number(node, attr, what):
    raw = node.get(attr)
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise VxError("format", "%s: %s is %r, not a number" % (what, attr, raw)) from None
    if not math.isfinite(value):
        raise VxError("format", "%s: %s is %r, not a finite number" % (what, attr, raw))
    return value


def _plain(value, places=6):
    """A float as the reading shows it: rounded, -0.0 made 0.0."""
    return round(value, places) + 0.0


def _leg(settings, side, what):
    freq = _number(settings, side, what)
    code = settings.get(side + "_Type")
    if code == "off":
        return {"state": "off", "type_code": code, "family": None, "slope_db_oct": None, "frequency_hz": freq}
    if code in FILTER_TYPES:
        family, slope = FILTER_TYPES[code]
        return {"state": "on", "type_code": code, "family": family, "slope_db_oct": slope, "frequency_hz": freq}
    return {"state": "undecoded", "type_code": code, "family": None, "slope_db_oct": None, "frequency_hz": freq}


def _equalizer(root, preset_id, cls, idx):
    for preset in root.findall("Equalizers/Preset"):
        if preset.get("Preset_Id") != preset_id:
            continue
        for eq in preset.findall("Equalizer"):
            if eq.get("Class") == cls and eq.get("Local_Index") == str(idx):
                return eq
    return None


def _eq(node, row_id):
    """The output's EQ: every band read, `active` the ones that do something, `bypassed` the ones switched off on their
    own (`Band/@Enabled="0"`) that hold a gain -- TüN's per-band switch, read as a bypass --, `skipped`
    `[(index, why)]`; `enabled` false when the whole EQ is switched off, its bands read as stored. An output with no EQ
    in the preset is a `format` refusal."""
    if node is None:
        raise VxError("format", "%s: the file holds no EQ (Equalizer) for this output in this preset" % row_id)
    on = node.get("Enabled") != "0"
    low, high = node.get("Low_Shelf") == "1", node.get("High_Shelf") == "1"
    bands, skipped = [], []
    for b in sorted(node.findall("Band"), key=lambda e: int(e.get("Index", "-1")) if
                    str(e.get("Index", "")).isdigit() else -1):
        what = "%s EQ band %s" % (row_id, b.get("Index"))
        if not str(b.get("Index", "")).isdigit() or int(b.get("Index")) >= EQ_BANDS:
            raise VxError("format", "%s: an EQ band's Index is %r" % (row_id, b.get("Index")))
        index = int(b.get("Index"))
        freq, gain, q = _number(b, "Freq", what), _number(b, "Gain", what), _number(b, "Q", what)
        kind = "HSH" if (index == EQ_BANDS - 1 and high) else "LSH" if (index == 0 and low) else "PK"
        band = {"index": index, "type": kind, "frequency_hz": freq, "gain_db": _plain(gain), "q": q,
                "enabled": b.get("Enabled") != "0", "shelf_unconfirmed": kind == "LSH", "state": "configured",
                "why": None}
        if freq == 0 or q == 0:
            band.update(state="skipped", why="no frequency or no Q (Freq=0 or Q=0), not read")
        elif gain == 0:
            band["state"] = "neutral"
        elif not band["enabled"]:
            band["state"] = "bypassed"
        if band["state"] == "skipped":
            skipped.append((index, band["why"]))
        bands.append(band)
    trim = node.get("Trim")
    return {"enabled": on, "low_shelf": low, "high_shelf": high, "trim_db": _number(node, "Trim", row_id + " EQ")
            if trim is not None else None, "bands": bands, "active": [b for b in bands if b["state"] == "configured"],
            "bypassed": [b for b in bands if b["state"] == "bypassed"], "skipped": skipped}


def _sources(root, preset_id, cls, idx):
    """The mixer inputs that feed the output in the preset: an input feeds it only if it has a `Settings` of that
    preset."""
    out = []
    for mixer in root.findall("Mixers/Mixer"):
        if mixer.get("Class") != cls or mixer.get("Local_Index") != str(idx):
            continue
        for inp in mixer.findall("Inputs/Input"):
            for s in inp.findall("Settings"):
                if s.get("Preset_Id") == preset_id:
                    out.append({"class": inp.get("Class"), "index": inp.get("Local_Index"), "level": s.get("Level")})
    return out


def _output_node(root, cls, idx):
    found = [o for o in root.findall("Outputs/Output") if o.get("Class") == cls and o.get("Local_Index") == str(idx)]
    if len(found) != 1:
        raise VxError("format", "the file holds %d outputs (%s, %d); a VX700/5 project holds one" % (len(found), cls, idx))
    return found[0]


def interpret(project, file_preset=None):
    """One preset of the project, `file_preset` its name (`pick_preset`): `{device, warning, credit, file, presets,
    preset, outputs, notes, not_read}`, the outputs in `OUTPUTS` order. Raises `VxError`: `model` (the tree names
    another device), `file_preset`, `format` (an output, a setting or a number the description promises is not
    there)."""
    root = project.root
    _check_device(root)
    preset = pick_preset(project, file_preset)
    pid = preset["id"]
    notes, rows = [], []
    for row_id, cls, idx in OUTPUTS:
        node = _output_node(root, cls, idx)
        settings = [s for s in node.findall("Settings") if s.get("Preset_Id") == pid]
        if len(settings) != 1:
            raise VxError("format", "%s (%s %d) holds %d settings for preset %r" % (row_id, cls, idx, len(settings),
                                                                                    preset["name"]))
        s = settings[0]
        level = _number(s, "Level_Trim", row_id)
        inches = _number(s, "Distance", row_id)
        extra_ms = _number(s, "Extra_Delay", row_id)
        if inches < 0 or extra_ms < 0:
            raise VxError("format", "%s: a negative distance or delay (%g in, %g ms)" % (row_id, inches, extra_ms))
        exact = extra_ms * SAMPLES_PER_MS
        extra = int(round(exact))
        rounded = abs(exact - extra) > 1e-3
        said = []
        if rounded:
            said.append("Extra_Delay %g ms is %.1f samples at 96 kHz, off the grid: rounded to %d samples (%.4f ms)"
                        % (extra_ms, exact, extra, extra / SAMPLES_PER_MS))
        dist = int(round(inches * SAMPLES_PER_INCH))
        if abs(inches * SAMPLES_PER_INCH - dist) > 1e-3:
            said.append("Distance %g in is %.2f samples, off the grid: rounded to %d" % (
                inches, inches * SAMPLES_PER_INCH, dist))
        notes += ["%s: %s" % (row_id, text) for text in said]
        ap_on = s.get("All_Pass_Mode") not in (None, "off")
        sources = _sources(root, pid, cls, idx)
        eq = _eq(_equalizer(root, pid, cls, idx), row_id)
        if eq["trim_db"]:
            notes.append("%s: the EQ's Trim is %g, not decoded" % (row_id, eq["trim_db"]))
        rows.append({
            "row_id": row_id, "class": cls, "index": idx, "name": node.get("Name"),
            "level_file_db": _plain(level), "level_db": _plain(level + SCREEN_OFFSET_DB),
            "polarity": {"1": "NORM", "0": "INV"}.get(s.get("Positive")),
            "distance_in": inches, "distance_samples": dist, "extra_delay_ms": extra_ms, "extra_samples": extra,
            "extra_rounded": rounded, "delay_note": "; ".join(said) or None, "delay_samples": None, "delay_ms": None, "clamped": False,
            "high_pass": _leg(s, "High_Pass_Filter", row_id), "low_pass": _leg(s, "Low_Pass_Filter", row_id),
            "all_pass": {"mode": s.get("All_Pass_Mode"), "on": ap_on,
                         "frequency_hz": _number(s, "All_Pass_F", row_id) if ap_on else None,
                         "q": _number(s, "All_Pass_Q", row_id) if ap_on else None},
            "eq": eq, "routed": bool(sources), "sources": sources,
            "path": "/VXAllData/Outputs/Output[@Class='%s'][@Local_Index='%d']/Settings[@Preset_Id='%s']"
                    % (cls, idx, pid)})
        if rows[-1]["polarity"] is None:
            raise VxError("format", "%s: Positive is %r, not 1 or 0" % (row_id, s.get("Positive")))
    nmax = max(r["distance_samples"] for r in rows)
    for r in rows:
        r["delay_samples"] = r["extra_samples"] + nmax - r["distance_samples"]
        r["delay_ms"] = _plain(r["delay_samples"] / SAMPLES_PER_MS)
        if r["delay_samples"] > MAX_SAMPLES:
            r["clamped"] = True
            notes.append("%s: the total delay is %d samples (%.4f ms), over the %d the DSP plays: the DSP clamps it, "
                         "with nothing on TüN's screen to say so" % (r["row_id"], r["delay_samples"], r["delay_ms"],
                                                                     MAX_SAMPLES))
        if not r["routed"]:
            notes.append("%s: no mixer input feeds it in this preset: silent" % r["row_id"])
        whys = []
        for _index, why in r["eq"]["skipped"]:
            if why not in whys:
                whys.append(why)
        for why in whys:
            notes.append("%s: EQ band%s %s: %s" % (r["row_id"], "s" if sum(w == why for _i, w in r["eq"]["skipped"]) > 1
                                                  else "", ", ".join(str(i) for i, w in r["eq"]["skipped"] if w == why),
                                                  why))
        if not r["eq"]["enabled"]:
            notes.append("%s: the EQ is switched off as a whole (Equalizer Enabled=0): its bands are read as stored "
                         "and do nothing while it is off" % r["row_id"])
        if r["eq"]["bypassed"]:
            notes.append("%s: EQ band%s %s switched off on %s own (Enabled=0): read as bypassed" % (
                r["row_id"], "s" if len(r["eq"]["bypassed"]) > 1 else "",
                ", ".join(str(b["index"]) for b in r["eq"]["bypassed"]),
                "their" if len(r["eq"]["bypassed"]) > 1 else "its"))
        if any(b["shelf_unconfirmed"] and b["state"] in ("configured", "bypassed") for b in r["eq"]["bands"]):
            notes.append("%s: band 0 is read as a low shelf (Low_Shelf=1); that the flag works on band 0 is not "
                         "confirmed on TüN's screen" % r["row_id"])
    off = [r["row_id"] for r in rows if not r["all_pass"]["on"]]
    if off:
        notes.append("the all-pass is off on %s: its stored frequency and Q do nothing and are not read" % ", ".join(off))
    return dict(_head(project), preset=dict(preset), outputs=rows, notes=notes, not_read=list(NOT_READ))


def _head(project):
    proj = project.root.find("Project")
    saved = proj.get("Mod_Date") if proj is not None else None
    return {"device": dict(describe(device_type(project.root)), extension=EXTENSION, rate_hz=DEVICE["rate_hz"]),
            "warning": WARNING, "credit": CREDIT,
            "file": {"name": project.name, "md5": project.md5, "sha256": project.sha256, "saved": saved,
                     "saved_note": "Mod_Date, a date only: the file states no time"},
            "presets": [p["name"] for p in project.presets]}


def listing(project):
    """The project with no preset read: its presets' names, to name one (`--file-preset`). The same keys as
    `interpret`'s, `preset` null and no output."""
    _check_device(project.root)
    return dict(_head(project), preset=None, outputs=[], notes=[], not_read=list(NOT_READ))


def _leg_text(leg):
    if leg["state"] == "off":
        return "off"
    if leg["state"] == "undecoded":
        return "type %r not decoded, at %g Hz" % (leg["type_code"], leg["frequency_hz"])
    return "%s %d at %g Hz" % (leg["family"], leg["slope_db_oct"], leg["frequency_hz"])


def summary(reading):
    """The text a person reads: the warning first, the file and its presets, the preset's outputs, the notes, the
    credit last."""
    f, d = reading["file"], reading["device"]
    lines = [reading["warning"], "",
             "%s %s, file %s (md5 %s), saved %s (a date only)" % (d["vendor"], DEVICE["name"], f["name"], f["md5"],
                                                                   f["saved"]),
             "presets: " + ", ".join(reading["presets"])]
    if reading["preset"] is None:
        lines += ["no preset read: name one with --file-preset NAME", "", reading["credit"]]
        return "\n".join(lines)
    lines += ["preset read: %s" % reading["preset"]["name"], "not read: " + ", ".join(reading["not_read"]), ""]
    for o in reading["outputs"]:
        lines.append("%-12s (%s %d, %r): %+g dB (file %g), delay %.2f ms (%d samples%s), %s, HP %s, LP %s%s" % (
            o["row_id"], o["class"], o["index"], o["name"], o["level_db"], o["level_file_db"], o["delay_ms"],
            o["delay_samples"], ", CLAMPED" if o["clamped"] else "", o["polarity"], _leg_text(o["high_pass"]),
            _leg_text(o["low_pass"]), "" if o["routed"] else ", SILENT (no mixer input)"))
        if o["all_pass"]["on"]:
            lines.append("    all-pass %g Hz Q %g" % (o["all_pass"]["frequency_hz"], o["all_pass"]["q"]))
        for b in o["eq"]["active"]:
            lines.append("    EQ band %d: %s %g Hz Q %g %+g dB" % (b["index"], b["type"], b["frequency_hz"], b["q"],
                                                                 b["gain_db"]))
    if reading["notes"]:
        lines += ["", "notes:"] + ["  - " + n for n in reading["notes"]]
    lines += ["", reading["credit"]]
    return "\n".join(lines)
