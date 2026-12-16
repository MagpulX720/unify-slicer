# Unify Slicer (Dec 8 2026) - runs at the end of apply_unify_toolchange.py (after apply_unify_olh_tower.py) (uses apply_unify.py's edit() and the
# text constants defined there, e.g. CM_TOGGLES and WALLDIR_DEFS).
# 1) Wall direction feature removed (testing sheet tab 7): the "Alternate every N layers" choice, its five extra
#    settings and the Calibration > Wall direction (Unify) test are gone. Orca's own Wall loop direction
#    (Auto / Counter clockwise / Clockwise) stays. The old keys stay defined but hidden, so presets and 3MFs saved
#    with them still load; "Alternate every N layers" loads as Auto.
# 2) Overhang layer height is skipped when the prime tower is on and the plate has more than one object. The
#    remaining object kept its old layer heights after objects were added or removed (they were only worked out
#    again when a setting changed). Fix: objects using Overhang layer height are sliced again whenever that changes.
# 3) A notice after slicing when Overhang layer height is skipped for that reason.

print("Dec 8: remove wall direction feature, Overhang layer height re-slice on plate changes + skip notice")

M8 = "Unify Slicer (Dec 8)"


def remove(rel, old, new, check_gone):
    """Replace old with new; check_gone must no longer be in the file afterwards (safe to run twice)."""
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if old not in s:
        if check_gone not in s:
            print(f"  = {rel} (already removed)")
            return
        sys.exit(f"ERROR: removal anchor not found in {rel}:\n{old[:160]}")
    s = s.replace(old, new, 1)
    if check_gone in s:
        sys.exit(f"ERROR: {check_gone!r} still in {rel}")
    p.write_text(s, encoding="utf-8")
    print(f"  - {rel}")


# --- 1) Wall direction ------------------------------------------------------------------------------------------
# Calibration menu entries (top bar + macOS menu bar). The separators stay: they now sit above Resonance check log.
for bar, menu in (("top bar", "m_topbar->GetCalibMenu()"), ("menu bar", "calib_menu")):
    remove("src/slic3r/GUI/MainFrame.cpp",
           f"    // Unify Slicer: wall direction test ({bar})\n"
           f"    {'m_topbar->GetCalibMenu()->AppendSeparator();' if menu != 'calib_menu' else 'calib_menu->AppendSeparator();'}\n"
           f"    append_menu_item({menu}, wxID_ANY, _L(\"Wall direction (Unify)\"), _L(\"Compare wall direction options on six towers\"),\n"
           "        [this](wxCommandEvent&) { if (m_plater) unify_calib_wall_direction(m_plater); }, \"\", nullptr,\n"
           "        [this]() {return m_plater->is_view3D_shown();; }, this);\n\n",
           f"    // Unify Slicer: Calibration menu ({bar})\n"
           f"    {'m_topbar->GetCalibMenu()->AppendSeparator();' if menu != 'calib_menu' else 'calib_menu->AppendSeparator();'}\n",
           f"wall direction test ({bar})")
remove("src/slic3r/GUI/MainFrame.cpp", '#include "UnifyCalibration.hpp"\n', "", '#include "UnifyCalibration.hpp"')
remove("src/slic3r/CMakeLists.txt", "    GUI/UnifyCalibration.hpp\n    GUI/UnifyCalibration.cpp\n", "", "GUI/UnifyCalibration.cpp")

# Settings page: the five extra lines, the "Alternate every N layers" choice and their show/hide rules.
remove("src/slic3r/GUI/Tab.cpp",
       "        // Unify Slicer: wall direction options (issue #4)\n"
       "        optgroup->append_single_option_line(\"wall_direction_alternate_layers\");\n"
       "        optgroup->append_single_option_line(\"wall_direction_start_cw\");\n"
       "        optgroup->append_single_option_line(\"wall_direction_outer\");\n"
       "        optgroup->append_single_option_line(\"wall_direction_inner\");\n"
       "        optgroup->append_single_option_line(\"wall_direction_holes\");\n",
       "", "append_single_option_line(\"wall_direction_alternate_layers\")")
remove("src/slic3r/GUI/ConfigManipulation.cpp", CM_TOGGLES, "\n", "Unify Slicer: wall direction options (issue #4)")
remove("src/libslic3r/PrintConfig.cpp",
       "    // Unify Slicer: alternating wall direction (issue #4)\n"
       "    def->enum_values.push_back(\"alternate_n\");\n"
       "    def->enum_labels.push_back(L(\"Alternate every N layers\"));\n",
       "", "def->enum_values.push_back(\"alternate_n\")")
# Old presets / 3MFs: both alternate choices load as Auto (Orca's default).
remove("src/libslic3r/PrintConfig.cpp",
       "    // Unify Slicer: \"Alternate every layer\" was removed; load it as \"Alternate every N layers\" (N defaults to 2)\n"
       "    if (opt_key == \"wall_direction\" && value == \"alternate\")\n        value = \"alternate_n\";\n",
       "    // " + M8 + ": the wall direction feature was removed; both alternate choices load as Auto\n"
       "    if (opt_key == \"wall_direction\" && (value == \"alternate\" || value == \"alternate_n\"))\n        value = \"auto\";\n",
       "value = \"alternate_n\";")
# The hidden keys can no longer change anything: the per-wall-type scope is not applied any more.
for coll in ("entities", "extrusion_coll"):
    remove("src/libslic3r/PerimeterGenerator.cpp",
           f"unify_apply_wall_direction_scope({coll}, *config, wall_direction);\n",
           f"// {M8}: wall direction scope removed\n",
           f"unify_apply_wall_direction_scope({coll},")
remove("src/libslic3r/PerimeterGenerator.cpp",
       "\nstatic void unify_apply_wall_direction_scope(",
       "\n[[maybe_unused]] static void unify_apply_wall_direction_scope(",
       "\nstatic void unify_apply_wall_direction_scope(")

# --- 2) Re-slice Overhang layer height objects when the plate changes --------------------------------------------
edit("src/libslic3r/Print.hpp",
     "    WipeTowerData                           m_wipe_tower_data {m_tool_ordering};\n",
     "    WipeTowerData                           m_wipe_tower_data {m_tool_ordering};\n"
     "    // " + M8 + ": prime tower on + more than one object at the last apply (Overhang layer height is skipped then)\n"
     "    bool                                    m_unify_olh_multi { false };\n",
     "m_unify_olh_multi")
edit("src/libslic3r/PrintApply.cpp",
     "    // Update SlicingParameters for each object where the SlicingParameters is not valid.\n",
     "    // " + M8 + ": Overhang layer height is skipped when the prime tower is on and the plate has more than one\n"
     "    // object. Slice objects that use it again whenever that changes (objects added or removed, tower on/off), so\n"
     "    // they never keep layer heights worked out for the old plate.\n"
     "    {\n"
     "        const bool unify_olh_multi = this->has_wipe_tower() && m_objects.size() > 1;\n"
     "        if (unify_olh_multi != m_unify_olh_multi) {\n"
     "            for (PrintObject *object : m_objects)\n"
     "                if (object->config().unify_overhang_layers.value)\n"
     "                    update_apply_status(object->invalidate_all_steps());\n"
     "            m_unify_olh_multi = unify_olh_multi;\n"
     "        }\n"
     "    }\n\n"
     "    // Update SlicingParameters for each object where the SlicingParameters is not valid.\n",
     "const bool unify_olh_multi")

# --- 3) Notice when Overhang layer height is skipped ---------------------------------------------------------------
edit("src/libslic3r/PrintObject.cpp",
     "                L(\"Overhang layer height works best with Reverse on even turned on (Quality > Overhangs).\"));\n    }\n",
     "                L(\"Overhang layer height works best with Reverse on even turned on (Quality > Overhangs).\"));\n    }\n"
     "    // " + M8 + ": say so when Overhang layer height is skipped (prime tower on + more than one object)\n"
     "    if (m_config.unify_overhang_layers.value && m_print->has_wipe_tower() && m_print->objects().size() > 1)\n"
     "        this->active_step_add_warning(PrintStateBase::WarningLevel::NON_CRITICAL,\n"
     "            L(\"Overhang layer height is off for this plate: with the prime tower on, every object must use the same layers. \"\n"
     "              \"Put the object on its own plate to use it.\"));\n",
     "Overhang layer height is off for this plate")

# --- Dec 16 2026: filament sync falls back to Generic PLA ---
_d16 = ROOT / "unify" / "apply_unify_dec16.py"
if _d16.exists():
    exec(compile(_d16.read_text(encoding="utf-8"), str(_d16), "exec"))
