# Unify Slicer (Dec 8 2026): Wave overhangs - OrcaSlicer's own setting names and groups, plus tree support handling.
#  1. Smart bridging page: wave settings in OrcaSlicer-WaveOverhangs' groups and order (General, Detection, Pattern,
#     Corner reinforcement, Motion, Cooling, Floor layers, Debug) and its labels ("Use wave overhangs (Experimental)",
#     "Min wave time"). Seam mode, Spacing mode and Min new area show in Advanced mode, as in OrcaSlicer. Setting keys unchanged.
#  2. "Support unfilled wave overhang areas" now also works with tree / organic supports (ported from slava29r/OrcaSlicer
#     mm-wave, commit 1467ecc): tree supports skip the areas the wave already prints.
# Runs last from apply_unify_phase3.py (after Smart Bridging). Uses apply_unify.py's edit().

import re

print("Wave overhangs: OrcaSlicer names and groups + tree support handling")

_W_MARK = "Unify Slicer: OrcaSlicer wave overhang groups"
_tab = ROOT / "src/slic3r/GUI/Tab.cpp"
_ts = _tab.read_text(encoding="utf-8")
if _W_MARK not in _ts:
    _start = '        optgroup = page->new_optgroup(L("Wave overhangs"), L"param_overhang");\n'
    _end = '        optgroup->append_single_option_line("wave_overhang_debug_gcode");\n'
    if _ts.count(_start) != 1 or _ts.count(_end) != 1:
        sys.exit("ERROR (wave names): Smart bridging wave groups not found in Tab.cpp")
    _i = _ts.index(_start)
    _j = _ts.index(_end, _i) + len(_end)
    _groups = [
        ("General", "param_overhang", ["wave_overhangs", "wave_overhangs_instead_of_bridges",
                                       "support_remaining_areas_after_wave_overhangs", "wave_overhang_min_angle"]),
        ("Detection", "param_overhang", ["wave_overhang_min_length", "wave_overhang_max_iterations"]),
        ("Pattern", "param_overhang", ["wave_overhang_pattern", "wave_overhang_seam_mode", "wave_overhang_outer_perimeters",
                                       "wave_overhang_line_spacing", "wave_overhang_spacing_mode", "wave_overhang_perimeter_overlap",
                                       "wave_overhang_minimum_width", "wave_overhang_min_new_area", "wave_overhang_flow_mm3_per_mm"]),
        ("Corner reinforcement", "param_overhang", ["wave_overhang_corner_taper_enable", "wave_overhang_line_spacing_corner",
                                                    "wave_overhang_corner_taper_distance", "wave_overhang_corner_angle_threshold"]),
        ("Motion", "param_speed", ["wave_overhang_print_speed", "wave_overhang_perimeter_speed", "wave_overhang_travel_speed",
                                   "wave_overhang_end_retract_length"]),
        ("Cooling", "param_cooling_part_fan", ["wave_overhang_fan_speed", "wave_overhang_aux_fan_speed", "wave_overhang_nozzle_temp",
                                               "wave_overhang_min_wave_time", "wave_overhang_min_layer_time"]),
        ("Floor layers", "param_overhang", ["wave_overhang_floor_layers", "wave_overhang_floor_use_hilbert",
                                            "wave_overhang_floor_hilbert_layers", "wave_overhang_floor_hilbert_density",
                                            "wave_overhang_floor_print_speed", "wave_overhang_floor_fan_speed",
                                            "wave_overhang_floor_aux_fan_speed", "wave_overhang_floor_perimeter_speed",
                                            "wave_overhang_floor_speed_ramp"]),
        ("Debug", "param_advanced", ["wave_overhang_debug_gcode"]),
    ]
    _new = f"        // {_W_MARK} and order (General, Detection, Pattern, Corner reinforcement, Motion, Cooling, Floor layers, Debug)\n"
    for _n, (_title, _icon, _keys) in enumerate(_groups):
        if _n:
            _new += "\n"
        _new += f'        optgroup = page->new_optgroup(L("{_title}"), L"{_icon}");\n'
        _new += "".join(f'        optgroup->append_single_option_line("{k}");\n' for k in _keys)
    _old_keys = set(re.findall(r'append_single_option_line\("([a-z0-9_]+)"\)', _ts[_i:_j]))
    _new_keys = set(k for _g in _groups for k in _g[2])
    if _old_keys != _new_keys:
        sys.exit(f"ERROR (wave names): settings differ: {sorted(_old_keys ^ _new_keys)}")
    _tab.write_text(_ts[:_i] + _new + _ts[_j:], encoding="utf-8")
    print("  + src/slic3r/GUI/Tab.cpp")

# OrcaSlicer labels
edit("src/libslic3r/PrintConfig.cpp", 'def->label = L("Wave overhangs");', 'def->label = L("Use wave overhangs (Experimental)");',
     'L("Use wave overhangs (Experimental)")')
edit("src/libslic3r/PrintConfig.cpp", 'def->label = L("Min ring time");', 'def->label = L("Min wave time");', 'L("Min wave time")')

# Seam mode, Spacing mode, Min new area: Advanced mode (were Developer only)
_pc = ROOT / "src/libslic3r/PrintConfig.cpp"
_s = _pc.read_text(encoding="utf-8")
_chg = False
for _k in ("wave_overhang_spacing_mode", "wave_overhang_seam_mode", "wave_overhang_min_new_area"):
    _a = _s.find(f'this->add("{_k}"')
    if _a == -1:
        sys.exit(f"ERROR (wave names): {_k} not found in PrintConfig.cpp")
    _b = _s.find("this->add(", _a + 10)
    _m = _s.find("def->mode = comDevelop;", _a, _b)
    if _m != -1:
        _s = _s[:_m] + "def->mode = comAdvanced;" + _s[_m + len("def->mode = comDevelop;"):]
        _chg = True
if _chg:
    _pc.write_text(_s, encoding="utf-8")
    print("  + src/libslic3r/PrintConfig.cpp (Advanced mode)")

# Tree / organic supports: skip the areas the wave already prints
edit("src/libslic3r/Support/TreeSupport.cpp",
     "            sharp_tail_overhangs = diff_ex(sharp_tail_overhangs, blocker);\n        }\n",
     "            sharp_tail_overhangs = diff_ex(sharp_tail_overhangs, blocker);\n        }\n"
     "\n"
     "        // Unify Slicer (from OrcaSlicer mm-wave): with \"Support unfilled wave overhang areas\" on, tree supports\n"
     "        // skip the areas the wave overhangs already print (same as normal supports in SupportMaterial.cpp).\n"
     "        if (!layer->wave_overhang_covered_polygons.empty()) {\n"
     "            bool wave_support_gate = false;\n"
     "            for (size_t ri = 0; ri < m_object->num_printing_regions(); ++ri) {\n"
     "                const PrintRegionConfig &rc = m_object->printing_region(ri).config();\n"
     "                if (rc.wave_overhangs.value && rc.support_remaining_areas_after_wave_overhangs.value) {\n"
     "                    wave_support_gate = true;\n"
     "                    break;\n"
     "                }\n"
     "            }\n"
     "            if (wave_support_gate) {\n"
     "                std::vector<std::pair<ExPolygon, int>> wave_kept;\n"
     "                for (auto& wt : layer->loverhangs_with_type)\n"
     "                    for (auto& d : diff_ex(ExPolygons{ wt.first }, layer->wave_overhang_covered_polygons))\n"
     "                        wave_kept.emplace_back(d, wt.second);\n"
     "                layer->loverhangs_with_type = std::move(wave_kept);\n"
     "                layer->cantilevers = diff_ex(layer->cantilevers, layer->wave_overhang_covered_polygons);\n"
     "                sharp_tail_overhangs = diff_ex(sharp_tail_overhangs, layer->wave_overhang_covered_polygons);\n"
     "            }\n"
     "        }\n",
     "std::vector<std::pair<ExPolygon, int>> wave_kept;")
