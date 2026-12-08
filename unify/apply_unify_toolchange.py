# Unify Slicer (Dec 7 2026): U1 tool change, round 2 - move to the prime tower BEFORE the unretract (like OrcaSlicer).
# Snapmaker Orca's append_tcr2 unretracts the new toolhead right after it is picked up, wherever the toolchange
# macro left it, and only then travels to the tower: the unretract lands on the bed as a blob beside the tower.
# OrcaSlicer travels to the tower start first, then restores Z and unretracts there. Same here.
# Runs from apply_unify_phase3.py after apply_unify_orca_ports.py (uses apply_unify.py's edit()).

print("U1 tool change round 2: travel to the prime tower before the unretract (like OrcaSlicer)")

edit("src/libslic3r/GCode.cpp",
     "    if (gcodegen.config().enable_prime_tower) {\n"
     "        float extra_unretract = 0.f;\n",
     "    // Unify Slicer: U1 tool change round 2 (like OrcaSlicer) - go to the tower start before the unretract,\n"
     "    // so the new toolhead primes on the tower and not on the bed where the toolchange macro left it.\n"
     "    if (!has_detour_bbox && !tcr.priming && needs_toolchange && gcodegen.config().enable_prime_tower) {\n"
     "        const Point unify_tc_target = wipe_tower_point_to_object_point(gcodegen, tool_change_start_pos + plate_origin_2d);\n"
     "        toolchange_gcode_str += gcodegen.writer().travel_to_xy(gcodegen.point_to_gcode(unify_tc_target), \"Unify: move to the prime tower before unretract\");\n"
     "        gcodegen.set_last_pos(unify_tc_target);\n"
     "    }\n"
     "\n"
     "    if (gcodegen.config().enable_prime_tower) {\n"
     "        float extra_unretract = 0.f;\n",
     "Unify Slicer: U1 tool change round 2 (like OrcaSlicer)")

# --- Dec 7 2026: Overhang layer height + prime tower (append_tcr2 crash, huge tower on thin layers) ---
_olh = ROOT / "unify" / "apply_unify_olh_tower.py"
if _olh.exists():
    exec(compile(_olh.read_text(encoding="utf-8"), str(_olh), "exec"))

# --- Dec 8 2026: wall direction removed, Overhang layer height re-slice on plate changes + skip notice ---
_d8 = ROOT / "unify" / "apply_unify_dec8.py"
if _d8.exists():
    exec(compile(_d8.read_text(encoding="utf-8"), str(_d8), "exec"))
