# Unify Slicer (Dec 2026): Inner wall overhang slowdown - more inner walls on steeper overhangs.
# Runs from apply_unify_phase3.py after apply_unify_nov20.py (which adds the original setting) and before
# apply_unify_ui_check.py. Level 1 is the original setting (first inner wall). Levels 2 and 3 each have a start
# angle (0 = off), how many inner walls to slow (1-5, counted from the outer wall) and a speed in mm/s or %
# (0 = same as the first inner wall). The slowest speed that applies wins. Logic: src/libslic3r/UnifyInnerWall.hpp

print("Inner wall overhang slowdown: levels 2 and 3 (more inner walls on steeper overhangs)")

_LV_DEFAULTS = {2: (65, 2, "50%"), 3: (0, 3, "40%")}
_LV_KEYS = []
for _n in (2, 3):
    _LV_KEYS += [f"unify_inner_wall_level{_n}_angle", f"unify_inner_wall_level{_n}_walls", f"unify_inner_wall_level{_n}_speed"]


def _iw_edit(rel, old, new, marker):
    """Insert/replace once; skip when already applied; stop the build when the anchor is missing or not unique."""
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if marker in s:
        return
    n = s.count(old)
    if n != 1:
        sys.exit(f"ERROR (inner wall levels): anchor found {n} times in {rel}:\n{old[:200]}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print(f"  + {rel}")


# --- config keys -------------------------------------------------------------------------------------------------
_iw_edit("src/libslic3r/PrintConfig.hpp",
         "    ((ConfigOptionPercent,             unify_inner_wall_slowdown_auto_min))\n",
         "    ((ConfigOptionPercent,             unify_inner_wall_slowdown_auto_min))\n"
         "    // Unify Slicer: inner wall slowdown levels 2 and 3 (more inner walls on steeper overhangs)\n"
         + "".join(f"    ((ConfigOptionFloat,               unify_inner_wall_level{n}_angle))\n"
                   f"    ((ConfigOptionInt,                 unify_inner_wall_level{n}_walls))\n"
                   f"    ((ConfigOptionFloatOrPercent,      unify_inner_wall_level{n}_speed))\n" for n in (2, 3)),
         "unify_inner_wall_level2_angle))")

_defs = "\n    // Unify Slicer: inner wall slowdown levels 2 and 3 (more inner walls on steeper overhangs)\n"
for _n, (_a, _w, _sp) in _LV_DEFAULTS.items():
    _pct = _sp.endswith("%")
    _val = _sp.rstrip("%")
    _defs += f'''
    def = this->add("unify_inner_wall_level{_n}_angle", coFloat);
    def->label = L("Level {_n} start angle");
    def->category = L("Speed");
    def->tooltip = L("Level {_n}: from this overhang angle (degrees from vertical) and steeper, more inner walls slow down. "
                     "0 = off. Min 0, max 85. Use a steeper angle for each level, e.g. level 1 at 50, level 2 at 65, level 3 at 75.");
    def->sidetext = L("°");
    def->min = 0;
    def->max = 85;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat({_a}));

    def = this->add("unify_inner_wall_level{_n}_walls", coInt);
    def->label = L("Level {_n} inner walls");
    def->category = L("Speed");
    def->tooltip = L("Level {_n}: how many inner walls to slow down, counted from the outer wall (2 = the first and second inner wall). "
                     "Min 1, max 5. Walls the part does not have are skipped.");
    def->sidetext = L("walls");
    def->min = 1;
    def->max = 5;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionInt({_w}));

    def = this->add("unify_inner_wall_level{_n}_speed", coFloatOrPercent);
    def->label = L("Level {_n} speed");
    def->category = L("Speed");
    def->tooltip = L("Level {_n}: speed of the slowed inner walls. Type a number for mm/s (e.g. 30) or add % for a % of the "
                     "normal inner wall speed (e.g. 50%). 0 = same speed as the first inner wall (Manual % or the Auto curve). "
                     "Where levels overlap, the slowest speed is used.");
    def->sidetext = L("mm/s/%");
    def->ratio_over = "inner_wall_speed";
    def->min = 0;
    def->max = 1000;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloatOrPercent({_val}, {"true" if _pct else "false"}));
'''

_pc = ROOT / "src/libslic3r/PrintConfig.cpp"
_s = _pc.read_text(encoding="utf-8")
if 'this->add("unify_inner_wall_level2_angle"' not in _s:
    _i = _s.find('this->add("unify_inner_wall_slowdown_auto_min"')
    _j = _s.find("set_default_value(", _i) if _i != -1 else -1
    _k = _s.find("\n", _j) if _j != -1 else -1
    if _k == -1:
        sys.exit("ERROR (inner wall levels): unify_inner_wall_slowdown_auto_min not found in PrintConfig.cpp")
    _s = _s[:_k + 1] + _defs + _s[_k + 1:]
    _pc.write_text(_s, encoding="utf-8")
    print("  + src/libslic3r/PrintConfig.cpp")
# the level 1 tooltip mentions the new levels
_iw_edit("src/libslic3r/PrintConfig.cpp",
         "Angles are measured from vertical (0 = straight wall), like the other overhang settings.\");",
         "Angles are measured from vertical (0 = straight wall), like the other overhang settings. "
         "Levels 2 and 3 slow more inner walls on steeper overhangs.\");",
         "Levels 2 and 3 slow more inner walls on steeper overhangs.")

# presets + slicing invalidation
_iw_edit("src/libslic3r/Preset.cpp",
         '"unify_inner_wall_slowdown_auto_min",',
         '"unify_inner_wall_slowdown_auto_min", ' + ", ".join(f'"{k}"' for k in _LV_KEYS) + ",",
         '"unify_inner_wall_level2_angle"')
_iw_edit("src/libslic3r/PrintObject.cpp",
         "            || opt_key == \"unify_inner_wall_slowdown_auto_min\"\n",
         "            || opt_key == \"unify_inner_wall_slowdown_auto_min\"\n"
         + "".join(f"            || opt_key == \"{k}\"\n" for k in _LV_KEYS),
         "opt_key == \"unify_inner_wall_level2_angle\"")

# --- G-code: pass the levels ---------------------------------------------------------------------------------------
_iw_edit("src/libslic3r/GCode.cpp",
         "        static thread_local unify_inner_wall::LayerCache unify_iw_cache;\n",
         "        static thread_local unify_inner_wall::LayerCache unify_iw_cache;\n"
         "        // Unify Slicer: levels 2 and 3 - more inner walls on steeper overhangs\n"
         "        std::vector<unify_inner_wall::Level> unify_iw_levels;\n"
         + "".join(f"        unify_iw_levels.push_back({{ m_config.unify_inner_wall_level{n}_angle.value, m_config.unify_inner_wall_level{n}_walls.value,\n"
                   f"                                    m_config.unify_inner_wall_level{n}_speed.value, m_config.unify_inner_wall_level{n}_speed.percent }});\n"
                   for n in (2, 3)),
         "std::vector<unify_inner_wall::Level> unify_iw_levels;")
_iw_edit("src/libslic3r/GCode.cpp",
         "m_config.unify_inner_wall_slowdown_auto_min.value, unify_iw_cache))",
         "m_config.unify_inner_wall_slowdown_auto_min.value, unify_iw_cache, unify_iw_levels))",
         "unify_iw_cache, unify_iw_levels))")

# --- settings page -------------------------------------------------------------------------------------------------
_iw_edit("src/slic3r/GUI/Tab.cpp",
         "        unify_iw_og->append_single_option_line(\"unify_inner_wall_slowdown_auto_min\");\n",
         "        unify_iw_og->append_single_option_line(\"unify_inner_wall_slowdown_auto_min\");\n"
         + "".join(f"        unify_iw_og->append_single_option_line(\"{k}\");\n" for k in _LV_KEYS),
         "append_single_option_line(\"unify_inner_wall_level2_angle\")")
_iw_edit("src/slic3r/GUI/ConfigManipulation.cpp",
         "        toggle_line(\"unify_inner_wall_slowdown_auto_min\", iw == UnifyInnerWallSlowdown::Auto);\n",
         "        toggle_line(\"unify_inner_wall_slowdown_auto_min\", iw == UnifyInnerWallSlowdown::Auto);\n"
         "        // levels 2 and 3: shown when the slowdown is on; walls/speed greyed out while the level's angle is 0 (off)\n"
         "        for (int n = 2; n <= 3; ++n) {\n"
         "            const std::string p  = \"unify_inner_wall_level\" + std::to_string(n) + \"_\";\n"
         "            const bool        on = config->opt_float(p + \"angle\") > 0.;\n"
         "            toggle_line(p + \"angle\", iw != UnifyInnerWallSlowdown::Off);\n"
         "            toggle_line(p + \"walls\", iw != UnifyInnerWallSlowdown::Off);\n"
         "            toggle_line(p + \"speed\", iw != UnifyInnerWallSlowdown::Off);\n"
         "            toggle_field(p + \"walls\", on);\n"
         "            toggle_field(p + \"speed\", on);\n"
         "        }\n",
         "levels 2 and 3: shown when the slowdown is on")
