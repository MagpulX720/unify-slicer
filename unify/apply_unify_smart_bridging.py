# Unify Slicer: Smart Bridging (issue #22, Dec 2026).
#   - Wave overhangs engine ported from OrcaSlicer-WaveOverhangs (https://github.com/dennisklappe/OrcaSlicer-WaveOverhangs,
#     AGPL-3.0; wave algorithm by Janis A. Andersons, arc-overhang by Steven McCulloch, Orca port by Dennis Klappe).
#   - Unify changes: sorting by real anchored edges (2+ sides -> bridge, 1 side -> waves), minimum angle (75 deg),
#     automatic wave flow by nozzle, cooling by time (short rings slow down), warnings (big wave areas, PETG/ABS/ASA/PC),
#     same plastic per bridge line at any layer height, bridge line end retract, "Smart bridging" settings page.
# The changes are one patch (smart_bridging/smart_bridging.diff.xz.b85.part0-3 = xz + base85 of one git diff, split in parts, to keep the repo small) made against the sources as the earlier Unify scripts
# leave them, so this runs after them. Run from apply_unify.py (ROOT); skipped when already applied.
import subprocess, base64, lzma, tempfile, os
_sb_marker = ROOT / "src" / "libslic3r" / "WaveOverhangs" / "WaveOverhangs.cpp"
_sb_dir = ROOT / "unify" / "smart_bridging"
if _sb_marker.exists():
    print("Smart Bridging (#22): already applied")
else:
    print("Applying Smart Bridging (#22): bridge improvements + wave overhangs")
    _parts = sorted(_sb_dir.glob("smart_bridging.diff.xz.b85.part*"))
    _diff = lzma.decompress(base64.b85decode("".join("".join(p.read_text(encoding="ascii").split()) for p in _parts)))
    with tempfile.NamedTemporaryFile("wb", suffix=".diff", delete=False) as _tf:
        _tf.write(_diff)
    _r = subprocess.run(["git", "apply", "--whitespace=nowarn", _tf.name], cwd=str(ROOT), capture_output=True, text=True)
    os.unlink(_tf.name)
    if _r.returncode != 0:
        sys.exit("ERROR: Smart Bridging patch did not apply:\n" + _r.stdout + _r.stderr)
    print("  + Smart Bridging applied (" + str(len(_parts)) + " patch parts)")
