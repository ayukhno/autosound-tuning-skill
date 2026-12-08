"""`python3 jl_vx5proj/__main__.py read FILE.vx5proj [--file-preset NAME] [--json]` -- one preset of a TüN project.

    read FILE [--file-preset NAME] [--json]   the warning first, the file's presets by name, then the named preset's
                                              outputs: level (TüN's screen numbers), delay, polarity, crossovers, EQ
    --selftest                                the checks on the two shipped sample projects; last line OK on a pass

Runs by its path (`python3 .../jl_vx5proj/__main__.py`), as scripts/selftests.txt runs it, or as `python3 -m
jl_vx5proj` from rew_tool. The file's preset is always named: with no `--file-preset` a file of one preset reads that
one, and a file of several lists their names and reads none -- never the one TüN had open (`Is_Current`).

Exit codes: 0 read, 2 the file cannot be read (its kind on stderr), 3 it changed while it was read, 4 the named preset
is not in the file (the file's presets on stderr).

Nothing here writes anything, anywhere: the file is opened only for reading.
"""

import json
import os
import sys

if not __package__:
    # Run by its path: Python put this folder on sys.path and gave the module no package. The package's parent goes
    # there instead, so `from . import ...` resolves against `jl_vx5proj`, the same package `-m` loads.
    _HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.curdir) != _HERE]
    sys.path.insert(0, os.path.dirname(_HERE))
    __package__ = "jl_vx5proj"

from . import VxError, interpret, listing, read_project, summary  # noqa: E402 -- after the path set above

USAGE = __doc__.split("\n\n")[1]


def main(argv):
    """`read FILE [--file-preset NAME] [--json]`: 0 read, 2 unreadable (or usage), 3 changed, 4 no such preset."""
    args, as_json, preset = list(argv), False, None
    if args[:1] != ["read"]:
        print(USAGE, file=sys.stderr)
        return 2
    rest = []
    i = 1
    while i < len(args):
        if args[i] == "--json":
            as_json = True
            i += 1
        elif args[i] == "--file-preset" and i + 1 < len(args):
            preset = args[i + 1]
            i += 2
        else:
            rest.append(args[i])
            i += 1
    if len(rest) != 1 or rest[0].startswith("--"):
        print(USAGE, file=sys.stderr)
        return 2
    path = rest[0]
    try:
        project = read_project(path)
        reading = listing(project) if preset is None and len(project.presets) > 1 else interpret(project, preset)
    except VxError as exc:
        print("error: %s: %s: %s" % (os.path.basename(path), exc.kind, exc), file=sys.stderr)
        return {"changed": 3, "file_preset": 4}.get(exc.kind, 2)
    print(json.dumps(reading, indent=2, ensure_ascii=False) if as_json else summary(reading))
    return 0


# ---- selftest: below this line the package's own checks; the never-writes scan reads the source above it ----

_PKG = os.path.dirname(os.path.abspath(__file__))
_TESTDATA = os.path.join(os.path.dirname(_PKG), "testdata", "jl-vx5proj")
#: The TüN-saved project (the author's, only names, notes, path and `Pd` stripped by text replacement).
TUN = os.path.join(_TESTDATA, "VX700-5-tun-native-distances.vx5proj")
TUN_SHA256 = "a0fd73c6ed638d49cb943c5df8c2461c0d02e074e9ed93049c87680663d1bccb"
#: The structure sample: presets renumbered, two delays off the 96 kHz grid, `Pd` emptied.
SAMPLE = os.path.join(_TESTDATA, "VX700-5-sample.vx5proj")
_MARK = "# ---- selftest: below this line"


def _pkg():
    return sys.modules[__package__]


def _out(reading, row_id):
    found = [o for o in reading["outputs"] if o["row_id"] == row_id]
    assert len(found) == 1, (row_id, [o["row_id"] for o in reading["outputs"]])
    return found[0]


def _check_the_tun_file_is_the_authors():
    import hashlib
    with open(TUN, "rb") as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == TUN_SHA256, "the TüN-saved sample is not the author's file"


def _check_the_rows_are_the_profiles():
    """The nine outputs, row id -> (Class, Local_Index), are the plan's table and the bundled profile's row ids, in its
    order: the profile names the rows, the reader maps them, and neither drifts alone."""
    pkg = _pkg()
    assert [r[0] for r in pkg.OUTPUTS] == ["Analog 1", "Analog 2", "Analog 3", "Analog 4", "Analog 5", "Pre-out 1",
                                           "Pre-out 2", "S/PDIF out 1", "S/PDIF out 2"], pkg.OUTPUTS
    assert [(r[1], r[2]) for r in pkg.OUTPUTS] == [("analog", n) for n in range(5)] + [("pre_out", 0), ("pre_out", 1),
                                                                                     ("spdif", 0), ("spdif", 1)]
    profile = os.path.join(os.path.dirname(_PKG), "..", "knowledge", "dsp", "profiles", "jl-audio-vx700-5.json")
    with open(profile, encoding="utf-8") as fh:
        data = json.load(fh)["dsp_profile"]
    group = next(g for g in data["groups"] if g["id"] == "physical_outputs")
    assert group["row_ids"] == [r[0] for r in pkg.OUTPUTS], group["row_ids"]
    assert (data["vendor"], data["name"]) == (pkg.DEVICE["vendor"], pkg.DEVICE["name"]), data["name"]


def _check_presets_by_name_valet_skipped():
    """The presets are the file's by `Name`, in its order, the Valet (`4294967295`) left out. A file of several, read
    with no preset named, is a listing -- never the one marked `Is_Current` --, and a name the file does not hold is
    the `file_preset` refusal carrying the names."""
    pkg = _pkg()
    p = read_project(TUN)
    names = ["Preset %d" % n for n in range(1, 7)]
    assert [x["name"] for x in p.presets] == names and pkg.VALET_ID not in [x["id"] for x in p.presets], p.presets
    shown = listing(p)
    assert shown["presets"] == names and shown["preset"] is None and shown["outputs"] == [], shown
    for name in (None, "Preset 7", "preset 1"):
        try:
            interpret(p, name)
        except VxError as exc:
            assert exc.kind == "file_preset" and exc.presets == names, (name, exc.kind, exc.presets)
            assert "Preset 1" in str(exc), str(exc)
        else:
            raise AssertionError("a preset was read with %r named" % (name,))


def _check_presets_are_matched_by_name_not_id():
    """TüN renumbers: in the structure sample `Preset 2` is ID 4. Its values are its own, never ID 1's."""
    s = read_project(SAMPLE)
    r2 = interpret(s, "Preset 2")
    assert r2["preset"] == {"name": "Preset 2", "id": "4"}, r2["preset"]
    assert _out(r2, "Analog 5")["level_file_db"] == -6.0, _out(r2, "Analog 5")
    assert _out(interpret(s, "Preset 3"), "Analog 5")["level_file_db"] == -10.5


def _check_level_is_the_screens():
    """The anchor: file -14.5 is TüN's screen -2.5 (screen = file + 12 dB), and a level off the 0.5 dB grid stays as it
    is (-18.6 -> -6.6)."""
    pre = _out(interpret(read_project(SAMPLE), "Preset 1"), "Pre-out 1")
    assert (pre["level_file_db"], pre["level_db"]) == (-14.5, -2.5), pre
    r5 = _out(interpret(read_project(TUN), "Preset 5"), "Analog 1")
    assert (r5["level_file_db"], r5["level_db"]) == (-18.6, -6.6), r5


def _check_delay_totals_are_the_screens():
    """The anchor read in TüN's screen for Preset 1 of the TüN-saved file: totals 15.47 / 16.46 / 14.29 / 17.08 /
    13.75 ms on Analog 1-5 and 3.61 ms on the pre-outs, from `Extra_Delay x 96 + (Nmax - Nown)` samples, a distance
    being `round(inches x 64/9)` samples. Nothing is clamped or rounded there."""
    r = interpret(read_project(TUN), "Preset 1")
    want = {"Analog 1": 15.47, "Analog 2": 16.46, "Analog 3": 14.29, "Analog 4": 17.08, "Analog 5": 13.75,
            "Pre-out 1": 3.61, "Pre-out 2": 3.61}
    for row, ms in want.items():
        o = _out(r, row)
        assert round(o["delay_ms"], 2) == ms, (row, o["delay_ms"], ms)
        assert not o["clamped"] and not o["extra_rounded"], o
    assert [_out(r, "Analog %d" % n)["distance_samples"] for n in range(1, 6)] == [347, 319, 280, 258, 238]
    assert _out(r, "Analog 1")["delay_samples"] == 1485 and _out(r, "Pre-out 1")["delay_samples"] == 347
    assert _pkg().MAX_SAMPLES == 1940


def _check_off_grid_delays_are_rounded_with_a_note():
    """The structure sample holds 1.4 ms on Analog 5 in Preset 2 and Preset 4: 134.4 samples, off the 96 kHz grid --
    taken to the nearest sample, 134, and the reading says so."""
    s = read_project(SAMPLE)
    for name in ("Preset 2", "Preset 4"):
        r = interpret(s, name)
        o = _out(r, "Analog 5")
        assert o["extra_rounded"] and o["extra_samples"] == 134 and o["delay_samples"] == 134, (name, o)
        assert any("Analog 5" in n and "134.4" in n and "rounded" in n for n in r["notes"]), r["notes"]
    o = _out(interpret(s, "Preset 3"), "Analog 5")
    assert not o["extra_rounded"] and o["extra_samples"] == 134, o


def _check_a_total_past_the_limit_is_flagged_clamped():
    """A total above 1940 samples is flagged: the DSP clamps it with nothing on its screen to say so. The parsed tree
    is changed in memory; no file is made."""
    p = read_project(TUN)
    s = next(e for e in p.root.iter("Settings") if e.get("Preset_Id") == "0" and e.get("Extra_Delay") == "15.46875")
    s.set("Extra_Delay", "20.5")                       # 1968 samples of extra delay alone
    r = interpret(p, "Preset 1")
    o = _out(r, "Analog 1")
    assert o["clamped"] and o["delay_samples"] == 1968, o
    assert any("Analog 1" in n and "clamp" in n for n in r["notes"]), r["notes"]
    assert not _out(r, "Analog 2")["clamped"]


def _check_the_mapping_reaches_l_hi():
    """The anchor: row `Analog 4` is the file's `analog` 3, which the owner named `L hi`. The owner's name is shown,
    never used to map."""
    o = _out(interpret(read_project(TUN), "Preset 1"), "Analog 4")
    assert (o["class"], o["index"], o["name"]) == ("analog", 3, "L hi"), o
    assert (o["polarity"], o["high_pass"]["family"], o["high_pass"]["slope_db_oct"]) == ("NORM", "BW", 36), o


def _check_crossovers():
    r = interpret(read_project(TUN), "Preset 1")
    a2 = _out(r, "Analog 2")
    assert (a2["high_pass"]["state"], a2["high_pass"]["family"], a2["high_pass"]["slope_db_oct"],
            a2["high_pass"]["frequency_hz"]) == ("on", "LR", 48, 111.0), a2["high_pass"]
    assert a2["low_pass"]["frequency_hz"] == 174.0 and a2["polarity"] == "INV", a2
    a1 = _out(r, "Analog 1")
    assert a1["low_pass"]["state"] == "off" and a1["low_pass"]["slope_db_oct"] is None, a1["low_pass"]
    p1 = _out(r, "Pre-out 1")
    assert (p1["low_pass"]["family"], p1["low_pass"]["slope_db_oct"]) == ("BW", 6), p1["low_pass"]


def _check_eq_shelves_and_skips():
    """`High_Shelf` makes band 9 a high shelf whatever its frequency; `Low_Shelf` band 0 a low shelf, said unconfirmed;
    bands of no frequency or no Q (`Freq=0`/`Q=0`) are skipped and named; a 0 dB band does nothing (a band switched
    off on its own is read bypassed: `_check_a_band_switched_off_is_read_bypassed`)."""
    r = interpret(read_project(TUN), "Preset 1")
    a1 = _out(r, "Analog 1")["eq"]
    b0 = next(b for b in a1["bands"] if b["index"] == 0)
    assert (b0["type"], b0["gain_db"], b0["shelf_unconfirmed"]) == ("LSH", -8.0, True), b0
    a4 = _out(r, "Analog 4")["eq"]
    b9 = next(b for b in a4["bands"] if b["index"] == 9)
    assert (b9["type"], b9["frequency_hz"], b9["gain_db"]) == ("HSH", 3563.594970703125, -7.0), b9
    assert next(b for b in a4["bands"] if b["index"] == 0)["type"] == "LSH"
    assert all(b["type"] == "PK" for b in a4["bands"] if b["index"] not in (0, 9)), a4
    sp = _out(r, "S/PDIF out 1")["eq"]
    assert sp["active"] == [] and len(sp["skipped"]) == 10, sp
    assert all("no frequency" in why for _i, why in sp["skipped"]), sp["skipped"]
    a5 = _out(r, "Analog 5")["eq"]
    assert sorted(b["index"] for b in a5["bands"] if b["state"] == "neutral") == [1, 6, 9], a5
    assert [b["index"] for b in a5["active"]] == [0, 2, 3, 4, 5, 7, 8], a5["active"]


def _check_routing_and_all_pass_are_named():
    """An output no mixer input feeds in the preset is silent, and said; an all-pass that is off keeps values that do
    nothing, said as not read; one that is on is read."""
    t = read_project(TUN)
    r = interpret(t, "Preset 6")
    assert not _out(r, "Analog 5")["routed"] and _out(r, "Analog 1")["routed"], r
    assert any("Analog 5" in n and "silent" in n for n in r["notes"]), r["notes"]
    assert not _out(interpret(t, "Preset 1"), "Pre-out 2")["routed"]
    r2 = interpret(t, "Preset 2")
    ap = _out(r2, "Analog 2")["all_pass"]
    assert (ap["on"], ap["frequency_hz"], ap["q"]) == (True, 300.0, 2.0), ap
    off = _out(r2, "Analog 1")["all_pass"]
    assert off["on"] is False and off["frequency_hz"] is None, off


def _check_another_device_type_is_refused():
    """A `Device_Type` other than `vx_700_5` is refused, `model`, saying why -- on the parsed tree changed in memory
    and on bytes that say so; no file is made."""
    pkg = _pkg()
    p = read_project(TUN)
    p.root.find("Device_Type").set("Device_Type", "vx_800_8")
    for attempt in (lambda: interpret(p, "Preset 1"),
                    lambda: pkg.parse_project(p.data.replace(b'"vx_700_5"', b'"vx_800_8"'), "other.vx5proj")):
        try:
            attempt()
        except VxError as exc:
            assert exc.kind == "model" and "vx_800_8" in str(exc) and "vx_700_5" in str(exc), str(exc)
        else:
            raise AssertionError("another device type was read")
    assert pkg.describe("vx_800_8") == {"dev": "vx_800_8", "vendor": "JL Audio", "name": None, "verified": False,
                                        "layout": None}
    assert pkg.describe("vx_700_5")["name"] == "JL Audio VX700/5" and pkg.describe("vx_700_5")["layout"]


def _check_xml_with_entities_is_refused():
    """Parsed with no entity expansion and no network: a DOCTYPE other than the plain `<!DOCTYPE vx_xml>`, an internal
    or an external entity, is refused (`xml`), as are bytes that are no XML, another root, and a name that is not a
    `.vx5proj`. All in memory."""
    pkg = _pkg()
    with open(TUN, "rb") as fh:
        good = fh.read()
    body = good[good.index(b"<VXAllData>"):]
    bad = {
        "laughs": b'<!DOCTYPE vx_xml [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;">]>' + body.replace(
            b'name="Sample project"', b'name="&b;"'),
        "external": b'<!DOCTYPE vx_xml [<!ENTITY x SYSTEM "file:///etc/passwd">]>' + body.replace(
            b'name="Sample project"', b'name="&x;"'),
        "remote dtd": b'<!DOCTYPE vx_xml SYSTEM "http://example.invalid/vx.dtd">' + body,
        "two doctypes": b"<!DOCTYPE vx_xml>\n<!DOCTYPE vx_xml>\n" + body,
        "not xml": b"\x00\x01 not a project",
        "cut": good[:len(good) // 2],
    }
    for what, data in bad.items():
        try:
            pkg.parse_project(data, "x.vx5proj")
        except VxError as exc:
            assert exc.kind in ("xml", "format"), (what, exc.kind, str(exc))
        else:
            raise AssertionError("%s was read" % what)
    try:
        pkg.parse_project(good.replace(b"<VXAllData>", b"<Other>").replace(b"</VXAllData>", b"</Other>"), "x.vx5proj")
    except VxError as exc:
        assert exc.kind == "format", exc.kind
    else:
        raise AssertionError("another root was read")
    assert pkg.parse_project(body, "no-doctype.vx5proj").presets, "a file with no DOCTYPE at all is refused"
    try:
        read_project(os.path.join(_TESTDATA, "VX700-5-sample.txt"))
    except VxError as exc:
        assert exc.kind == "model", exc.kind
    else:
        raise AssertionError("a name that is not a .vx5proj was read")


def _eq_node(project, preset_id, cls, idx):
    return next(e for pr in project.root.find("Equalizers") if pr.get("Preset_Id") == preset_id
                for e in pr if e.get("Class") == cls and e.get("Local_Index") == str(idx))


def _check_a_band_switched_off_is_read_bypassed():
    """A band of the file switched off on its own (`Band/@Enabled="0"`, with a frequency and a Q) is read, `bypassed`:
    neither active nor skipped, its values kept, said in the notes. Changed on the parsed tree in memory."""
    p = read_project(TUN)
    band = next(b for b in _eq_node(p, "0", "analog", 3) if b.get("Index") == "5")
    band.set("Enabled", "0")
    r = interpret(p, "Preset 1")
    eq = _out(r, "Analog 4")["eq"]
    b5 = next(b for b in eq["bands"] if b["index"] == 5)
    assert (b5["state"], b5["enabled"], b5["gain_db"]) == ("bypassed", False, -4.2), b5
    assert [b["index"] for b in eq["bypassed"]] == [5], eq["bypassed"]
    assert 5 not in [b["index"] for b in eq["active"]] and 5 not in [i for i, _w in eq["skipped"]], eq
    assert any("Analog 4" in n and "bypassed" in n for n in r["notes"]), r["notes"]


def _check_a_missing_equalizer_is_a_format_error():
    """An output with no `Equalizer` in the preset is a `format` refusal, as a missing `Settings` is -- never an empty
    EQ. The node is removed from the parsed tree in memory."""
    p = read_project(TUN)
    node = _eq_node(p, "0", "analog", 3)
    next(pr for pr in p.root.find("Equalizers") if pr.get("Preset_Id") == "0").remove(node)
    try:
        interpret(p, "Preset 1")
    except VxError as exc:
        assert exc.kind == "format" and "Analog 4" in str(exc), (exc.kind, str(exc))
    else:
        raise AssertionError("an output with no EQ was read")


def _check_a_file_over_the_limit_is_format_not_changed():
    """A file over the size limit is `format` (exit 2), said before anything is hashed -- not `changed` (exit 3). The
    limit is lowered in memory; the file is not touched."""
    pkg = _pkg()
    real = pkg.MAX_BYTES
    pkg.MAX_BYTES = 1024
    try:
        try:
            read_project(TUN)
        except VxError as exc:
            assert exc.kind == "format", exc.kind
        else:
            raise AssertionError("a file over the limit was read")
        assert main(["read", TUN]) == 2
    finally:
        pkg.MAX_BYTES = real


def _check_a_rounded_delay_is_said_on_its_output():
    """The note that an off-grid delay was rounded is on the output itself (`delay_note`), so compare-file, attest and
    propose can say it; an output on the grid has none."""
    r = interpret(read_project(SAMPLE), "Preset 2")
    a5 = _out(r, "Analog 5")
    assert a5["delay_note"] and "rounded to 134 samples" in a5["delay_note"], a5["delay_note"]
    assert _out(r, "Analog 1")["delay_note"] is None, _out(r, "Analog 1")["delay_note"]


def _check_one_preset_needs_no_name_and_a_shared_name_is_refused():
    """A file of one preset is read with no name; a name two presets share is refused, `file_preset`, the names
    listed -- never one of them picked. Both made on the parsed tree in memory."""
    pkg = _pkg()
    p = read_project(TUN)
    group = p.root.find("Presets/Enabled")
    for node in [n for n in group.findall("Preset") if n.get("Name") != "Preset 1"]:
        group.remove(node)
    p.presets = pkg._presets(p.root)
    r = interpret(p)
    assert r["preset"] == {"id": "0", "name": "Preset 1"} and r["presets"] == ["Preset 1"], (r["preset"], r["presets"])
    p = read_project(TUN)
    next(n for n in p.root.iter("Preset") if n.get("Name") == "Preset 2").set("Name", "Preset 1")
    p.presets = pkg._presets(p.root)
    try:
        interpret(p, "Preset 1")
    except VxError as exc:
        assert exc.kind == "file_preset" and "2 presets named" in str(exc), (exc.kind, str(exc))
        assert exc.presets == ["Preset 1", "Preset 1", "Preset 3", "Preset 4", "Preset 5", "Preset 6"], exc.presets
    else:
        raise AssertionError("a name two presets share was read")


def _check_an_eq_switched_off_keeps_its_bands():
    """An EQ switched off as a whole (`Equalizer/@Enabled="0"`) is `enabled: false` and keeps its bands read as they
    are stored -- not skipped: what is stored comes back when it is switched on --, said in the notes. A skipped band's
    reason reads as a phrase of its own. Changed on the parsed tree in memory."""
    p = read_project(TUN)
    _eq_node(p, "0", "analog", 0).set("Enabled", "0")
    r = interpret(p, "Preset 1")
    eq = _out(r, "Analog 1")["eq"]
    assert eq["enabled"] is False and len(eq["active"]) == 10 and eq["skipped"] == [], eq
    assert any("Analog 1" in n and "EQ is switched off" in n for n in r["notes"]), r["notes"]
    sp = _out(r, "S/PDIF out 1")["eq"]
    assert all(why.startswith("no frequency or no Q") for _i, why in sp["skipped"]), sp["skipped"]


def _check_a_change_while_read_is_refused():
    """The file is hashed before it is read and after: bytes that are not what was hashed are `changed` (exit 3). The
    change is made in memory, the read made to return other bytes; the file is not touched."""
    pkg = _pkg()
    real = pkg._read_bytes
    pkg._read_bytes = lambda path: real(path) + b" "
    try:
        try:
            read_project(TUN)
        except VxError as exc:
            assert exc.kind == "changed", exc.kind
        else:
            raise AssertionError("bytes other than the ones hashed were read")
        assert main(["read", TUN]) == 3
    finally:
        pkg._read_bytes = real


def _check_the_command_line():
    """`read`: the warning first and the credit last; a file of several presets with none named lists them, exit 0; a
    name not in the file is exit 4 with the names; a file not there exit 2; usage exit 2."""
    import contextlib
    import io
    pkg = _pkg()

    def run(*argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()
    code, out, _err = run("read", TUN)
    assert code == 0 and out.startswith(pkg.WARNING) and out.rstrip().endswith(pkg.CREDIT), out[:400]
    assert "Preset 6" in out and "--file-preset" in out, out
    code, out, _err = run("read", TUN, "--file-preset", "Preset 1", "--json")
    got = json.loads(out)
    assert code == 0 and got["credit"] == pkg.CREDIT and got["warning"] == pkg.WARNING, got.keys()
    assert got["preset"]["name"] == "Preset 1" and len(got["outputs"]) == 9, got["preset"]
    code, out, _err = run("read", TUN, "--file-preset", "Preset 1")
    assert code == 0 and "Analog 4" in out and "L hi" in out and "17.08" in out and "-2" in out, out
    code, out, err = run("read", TUN, "--file-preset", "Nope")
    assert code == 4 and not out and "file_preset" in err and "Preset 6" in err, (code, err)
    assert run("read", os.path.join(_TESTDATA, "none.vx5proj"))[0] == 2
    assert run("read")[0] == 2 and run("show", TUN)[0] == 2


def _check_the_credit_and_the_warnings():
    """The credit names the author in English; no licence line; the warning in English and in Ukrainian."""
    pkg = _pkg()
    assert "Konstantin" in pkg.CREDIT and "licen" not in pkg.CREDIT.lower(), pkg.CREDIT
    assert pkg.WARNING and pkg.WARNING_UK and pkg.WARNING != pkg.WARNING_UK
    assert "TüN" in pkg.WARNING, pkg.WARNING


def _check_never_writes():
    """The reader's source holds no write call: the library whole, and this file above the selftest mark. The scan
    fails if it read nothing."""
    with open(os.path.join(_PKG, "__init__.py"), encoding="utf-8") as fh:
        lib = fh.read()
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        src = fh.read()
    assert src.count(_MARK) == 2, "the selftest mark is not where the scan expects it"
    code = lib + src[:src.index("\n" + _MARK)]
    assert "def read_project(" in code and "def interpret(" in code and len(code) > 6000, "the scan read no reader"
    quote = chr(34)
    banned = [quote + m + quote for m in ("w", "wb", "x", "xb", "a", "ab", "w+", "r+", "rb+", "wt", "at")]
    banned += [chr(39) + m + chr(39) for m in ("w", "wb", "x", "xb", "a", "ab")]
    banned += ["write_bytes", "write_text", ".write(", "os.rename", "os.replace", "shutil", "os.remove", "unlink",
               "tempfile", "os.makedirs", "os.mkdir", "ElementTree.write", "tostring", "urlopen", "socket"]
    found = [b for b in banned if b in code]
    assert not found, "the reader holds %s" % found


def _check_reading_leaves_the_files_as_they_were():
    import hashlib

    def state():
        out = {}
        for name in sorted(os.listdir(_TESTDATA)):
            with open(os.path.join(_TESTDATA, name), "rb") as fh:
                out[name] = hashlib.sha256(fh.read()).hexdigest()
        return out
    before = state()
    for path in (TUN, SAMPLE):
        p = read_project(path)
        for x in p.presets:
            summary(interpret(p, x["name"]))
    assert state() == before


def selftest():
    import contextlib
    import io
    checks = (_check_the_tun_file_is_the_authors, _check_the_rows_are_the_profiles, _check_presets_by_name_valet_skipped,
              _check_presets_are_matched_by_name_not_id, _check_level_is_the_screens,
              _check_delay_totals_are_the_screens, _check_off_grid_delays_are_rounded_with_a_note,
              _check_a_total_past_the_limit_is_flagged_clamped, _check_the_mapping_reaches_l_hi, _check_crossovers,
              _check_eq_shelves_and_skips, _check_routing_and_all_pass_are_named, _check_another_device_type_is_refused,
              _check_xml_with_entities_is_refused, _check_a_change_while_read_is_refused, _check_the_command_line,
              _check_the_credit_and_the_warnings, _check_never_writes, _check_reading_leaves_the_files_as_they_were,
              _check_a_band_switched_off_is_read_bypassed, _check_a_missing_equalizer_is_a_format_error,
              _check_a_file_over_the_limit_is_format_not_changed, _check_a_rounded_delay_is_said_on_its_output,
              _check_one_preset_needs_no_name_and_a_shared_name_is_refused, _check_an_eq_switched_off_keeps_its_bands)
    failures = []
    for check in checks:
        try:
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                check()
        except Exception as exc:  # noqa: BLE001 -- every failure is reported, none stops the others
            failures.append("%s: %s: %s" % (check.__name__, type(exc).__name__, exc))
    for line in failures:
        print("FAIL " + line)
    if failures:
        print("jl_vx5proj selftest: %d of %d checks failed" % (len(failures), len(checks)))
        return 1
    print("jl_vx5proj selftest OK -- %d checks on %s and %s" % (len(checks), os.path.basename(TUN),
                                                               os.path.basename(SAMPLE)))
    return 0


if __name__ == "__main__":
    # skill #21: a code page must not destroy a result. `console` is rew_tool's, one folder up: on the path when run
    # by path (the block at the top) and under `-m` from rew_tool; put there for any other way in.
    _TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _TOOL not in sys.path:
        sys.path.insert(0, _TOOL)
    import console
    console.install()
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    sys.exit(main(sys.argv[1:]))
