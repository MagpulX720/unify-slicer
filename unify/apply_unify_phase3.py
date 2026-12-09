# Unify Slicer phase 3, issue #3: smarter automatic bridge direction.
# (The long / unanchored bridge warning and the Preview "Bridge check" window were removed - back to Orca's default.)
# Run from apply_unify.py (uses its edit() helper); idempotent like the rest.

# --- option: smarter auto direction (region, default on) ---
edit("src/libslic3r/PrintConfig.hpp",
     "    ((ConfigOptionFloat,                bridge_angle))\n",
     "    ((ConfigOptionFloat,                bridge_angle))\n"
     "    // Unify Slicer: smarter automatic bridge direction (issue #3)\n"
     "    ((ConfigOptionBool,                 unify_bridge_smart_direction))\n",
     "unify_bridge_smart_direction))")
edit("src/libslic3r/PrintConfig.cpp",
     "    def = this->add(\"bridge_density\", coPercent);\n",
     r"""    // Unify Slicer: smarter automatic bridge direction (issue #3)
    def = this->add("unify_bridge_smart_direction", coBool);
    def->label = L("Smarter bridge direction");
    def->category = L("Strength");
    def->tooltip = L("When the bridge direction is automatic (0), Unify tries every 5 degrees for each bridge area and picks the "
                     "direction where every bridge line rests on solid material at both ends with the shortest span. "
                     "Turn off to use Orca's own automatic direction.");
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionBool(true));

    def = this->add("bridge_density", coPercent);
""",
     "this->add(\"unify_bridge_smart_direction\", coBool)")
edit("src/libslic3r/Preset.cpp",
     "\"bridge_angle\",\"internal_bridge_angle\",",
     "\"bridge_angle\",\"internal_bridge_angle\",\"unify_bridge_smart_direction\",",
     "\"unify_bridge_smart_direction\"")
edit("src/libslic3r/PrintObject.cpp",
     "            || opt_key == \"bridge_angle\"\n",
     "            || opt_key == \"bridge_angle\"\n            || opt_key == \"unify_bridge_smart_direction\"\n",
     "opt_key == \"unify_bridge_smart_direction\"")
edit("src/slic3r/GUI/Tab.cpp",
     "        optgroup->append_single_option_line(\"bridge_angle\", \"strength_settings_advanced#bridge-infill-direction\");\n",
     "        optgroup->append_single_option_line(\"bridge_angle\", \"strength_settings_advanced#bridge-infill-direction\");\n"
     "        optgroup->append_single_option_line(\"unify_bridge_smart_direction\"); // Unify Slicer (issue #3)\n",
     "append_single_option_line(\"unify_bridge_smart_direction\")")

# --- smarter direction in the active process_external_surfaces() ---
edit("src/libslic3r/LayerRegion.cpp", '#include "SVG.hpp"\n', '#include "SVG.hpp"\n#include "UnifyBridge.hpp"\n', '#include "UnifyBridge.hpp"')
edit("src/libslic3r/LayerRegion.cpp",
     """                else {
                    auto [bridging_dir, unsupported_dist] = detect_bridging_direction(to_polygons(initial), to_polygons(lower_layer->lslices));
                    bridges[idx_last].bridge_angle = PI + std::atan2(bridging_dir.y(), bridging_dir.x());
                }
""",
     """                else {
                    auto [bridging_dir, unsupported_dist] = detect_bridging_direction(to_polygons(initial), to_polygons(lower_layer->lslices));
                    bridges[idx_last].bridge_angle = PI + std::atan2(bridging_dir.y(), bridging_dir.x());
                    // Unify Slicer: smarter auto direction per bridge area (issue #3)
                    if (lower_layer != nullptr && this->region().config().unify_bridge_smart_direction.value) {
                        unify_bridge::Finder finder(initial, lower_layer->lslices, this->bridging_flow(frInfill, object_config.thick_bridges).scaled_spacing());
                        if (const unify_bridge::Eval ev = finder.best(bridges[idx_last].bridge_angle); ev.valid)
                            bridges[idx_last].bridge_angle = ev.angle;
                    }
                }
""",
     "Unify Slicer: smarter auto direction per bridge area")

# --- Friday Nov 20 build (version 0.9.0 Beta, inner wall slowdown, 10 degree overhang steps, resonance log file) ---
_n20 = ROOT / "unify" / "apply_unify_nov20.py"
if _n20.exists():
    exec(compile(_n20.read_text(encoding="utf-8"), str(_n20), "exec"))

# --- Nov 21: Overhang layer height transition layers (3 by default, manual 0-10, fewer where they don't fit) ---
_tr = ROOT / "unify" / "apply_unify_transition.py"
if _tr.exists():
    exec(compile(_tr.read_text(encoding="utf-8"), str(_tr), "exec"))

# --- Nov 22: Overhang speed by angle removed ---
_ro = ROOT / "unify" / "apply_unify_remove_ohangle.py"
if _ro.exists():
    exec(compile(_ro.read_text(encoding="utf-8"), str(_ro), "exec"))

# --- Nov 22: tuned defaults for the Unify profiles + Silk PLA and Eryone presets ---
_td = ROOT / "unify" / "apply_unify_tuned_defaults.py"
if _td.exists():
    exec(compile(_td.read_text(encoding="utf-8"), str(_td), "exec"))

# --- Nov 22: Adaptive wall generator (issue #19) ---
_aw = ROOT / "unify" / "apply_unify_adaptive_walls.py"
if _aw.exists():
    exec(compile(_aw.read_text(encoding="utf-8"), str(_aw), "exec"))

# --- Dec 2026: inner wall slowdown levels 2 and 3 (more inner walls on steeper overhangs) ---
_iwl = ROOT / "unify" / "apply_unify_iw_levels.py"
if _iwl.exists():
    exec(compile(_iwl.read_text(encoding="utf-8"), str(_iwl), "exec"))

# --- settings box check: short unit texts inside boxes (runs last) ---
_uic = ROOT / "unify" / "apply_unify_ui_check.py"
if _uic.exists():
    exec(compile(_uic.read_text(encoding="utf-8"), str(_uic), "exec"))

# --- Dec 2026: U1 tool-change squirt fix + features ported from OrcaSlicer 2.5.3 (after the box check) ---
_op = ROOT / "unify" / "apply_unify_orca_ports.py"
if _op.exists():
    exec(compile(_op.read_text(encoding="utf-8"), str(_op), "exec"))

# --- Dec 7 2026: Smart Bridging (#22) - bridge improvements + wave overhangs (one patch; runs last) ---
_sb = ROOT / "unify" / "apply_unify_smart_bridging.py"
if _sb.exists():
    exec(compile(_sb.read_text(encoding="utf-8"), str(_sb), "exec"))

# --- Dec 7 2026: U1 tool change round 2 - travel to the prime tower before the unretract (like OrcaSlicer) ---
_tc = ROOT / "unify" / "apply_unify_toolchange.py"
if _tc.exists():
    exec(compile(_tc.read_text(encoding="utf-8"), str(_tc), "exec"))

# --- Dec 8 2026: Wave overhangs with OrcaSlicer's setting names and groups + tree support handling (runs last) ---
_wo = ROOT / "unify" / "apply_unify_wave_orca.py"
if _wo.exists():
    exec(compile(_wo.read_text(encoding="utf-8"), str(_wo), "exec"))
