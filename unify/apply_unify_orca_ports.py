#!/usr/bin/env python3
"""Unify Slicer: Dec 2026 batch - U1 tool-change squirt fix + features ported from OrcaSlicer 2.5.3.
Run from apply_unify.py (uses its edit()). Idempotent: every edit has a marker.
  1. U1 tool change: no pre-extrude beside the prime tower (the tower primes the new toolhead instead).
  2. Per-feature flow ratios (OrcaSlicer "Set other flow ratios").
  3. Top / bottom layer direction (OrcaSlicer): fixed angle for top and bottom solid infill.
"""

print("Applying Unify Slicer Dec 2026 batch (Orca ports + U1 tool-change fix)")

# ---------------------------------------------------------------------------------------------
# 1. U1 tool-change squirt fix
# The U1 change_filament_gcode runs SM_PRINT_PREEXTRUDE_FILAMENT right after the new toolhead is
# picked up - while it still waits at the park spot beside the prime tower - so the primed filament
# lands on the bed next to the tower. With a prime tower the tower already primes the new toolhead
# (unretract + purge on the tower), so the pre-extrude only runs when there is no prime tower.
# ---------------------------------------------------------------------------------------------
_anchor = "# Report and record the revision only when it changes."
PREEXTRUDE = r"""# Unify Slicer: U1 tool change - pre-extrude only without a prime tower (no squirt beside the tower).
file(GLOB _u1_machines_pe LIST_DIRECTORIES false "${DST}/Snapmaker/machine/Snapmaker U1 (*nozzle).json" "${DST}/Snapmaker/machine/fdm_U1.json")
foreach(_mf IN LISTS _u1_machines_pe)
    file(READ "${_mf}" _mj)
    string(REPLACE "previous_extruder != next_extruder and initial_extruder != next_extruder then" "previous_extruder != next_extruder and initial_extruder != next_extruder and not enable_prime_tower then" _mj "${_mj}")
    file(WRITE "${_mf}" "${_mj}")
endforeach()
message(STATUS "Unify Slicer: U1 tool-change pre-extrude moved onto the prime tower")

"""
edit("cmake/SyncSnapmakerProfiles.cmake", _anchor, PREEXTRUDE + _anchor, "U1 tool change - pre-extrude only without a prime tower")

# ---------------------------------------------------------------------------------------------
# 2. Per-feature flow ratios (from OrcaSlicer 2.5.3)
# ---------------------------------------------------------------------------------------------
edit("src/libslic3r/PrintConfig.hpp",
     "    ((ConfigOptionBool,                enable_support))\n",
     "    ((ConfigOptionBool,                enable_support))\n"
     "    // Unify Slicer (from OrcaSlicer): other flow ratios, used when set_other_flow_ratios is on\n"
     "    ((ConfigOptionBool,                set_other_flow_ratios))\n"
     "    ((ConfigOptionFloat,               support_flow_ratio))\n"
     "    ((ConfigOptionFloat,               support_interface_flow_ratio))\n",
     "((ConfigOptionBool,                set_other_flow_ratios))")
edit("src/libslic3r/PrintConfig.hpp",
     "    ((ConfigOptionFloat,                bottom_solid_infill_flow_ratio))\n",
     "    ((ConfigOptionFloat,                bottom_solid_infill_flow_ratio))\n"
     "    // Unify Slicer (from OrcaSlicer): other flow ratios, used when set_other_flow_ratios is on\n"
     "    ((ConfigOptionFloat,                first_layer_flow_ratio))\n"
     "    ((ConfigOptionFloat,                outer_wall_flow_ratio))\n"
     "    ((ConfigOptionFloat,                inner_wall_flow_ratio))\n"
     "    ((ConfigOptionFloat,                overhang_flow_ratio))\n"
     "    ((ConfigOptionFloat,                sparse_infill_flow_ratio))\n"
     "    ((ConfigOptionFloat,                internal_solid_infill_flow_ratio))\n"
     "    ((ConfigOptionFloat,                gap_fill_flow_ratio))\n"
     "    // Unify Slicer (from OrcaSlicer): fixed top / bottom solid infill direction (-1 = off)\n"
     "    ((ConfigOptionFloat,                top_layer_direction))\n"
     "    ((ConfigOptionFloat,                bottom_layer_direction))\n",
     "((ConfigOptionFloat,                outer_wall_flow_ratio))")
FLOW_DEFS = """    // Unify Slicer (from OrcaSlicer 2.5.3): per-feature flow ratios
    def = this->add("set_other_flow_ratios", coBool);
    def->label = L("Set other flow ratios");
    def->category = L("Advanced");
    def->tooltip = L("Change flow ratios for other extrusion path types.");
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionBool(false));

    def = this->add("first_layer_flow_ratio", coFloat);
    def->label = L("First layer flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material on the first layer for the extrusion path roles listed in this section.\\n\\n"
                     "For the first layer, the actual flow ratio for each path role (does not affect brims and skirts) will be multiplied by this value.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("outer_wall_flow_ratio", coFloat);
    def->label = L("Outer wall flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for outer walls.\\n\\n"
                     "The actual outer wall flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("inner_wall_flow_ratio", coFloat);
    def->label = L("Inner wall flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for inner walls.\\n\\n"
                     "The actual inner wall flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("overhang_flow_ratio", coFloat);
    def->label = L("Overhang flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for overhangs.\\n\\n"
                     "The actual overhang flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("sparse_infill_flow_ratio", coFloat);
    def->label = L("Sparse infill flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for sparse infill.\\n\\n"
                     "The actual sparse infill flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("internal_solid_infill_flow_ratio", coFloat);
    def->label = L("Internal solid infill flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for internal solid infill.\\n\\n"
                     "The actual internal solid infill flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("gap_fill_flow_ratio", coFloat);
    def->label = L("Gap fill flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for filling the gaps.\\n\\n"
                     "The actual gap filling flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("support_flow_ratio", coFloat);
    def->label = L("Support flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for support.\\n\\n"
                     "The actual support flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

    def = this->add("support_interface_flow_ratio", coFloat);
    def->label = L("Support interface flow ratio");
    def->category = L("Advanced");
    def->tooltip = L("This factor affects the amount of material for the support interface.\\n\\n"
                     "The actual support interface flow used is calculated by multiplying this value by the filament flow ratio, and if set, the object's flow ratio.");
    def->min = 0;
    def->max = 2;
    def->mode = comAdvanced;
    def->set_default_value(new ConfigOptionFloat(1));

"""
edit("src/libslic3r/PrintConfig.cpp",
     '    def = this->add("bottom_solid_infill_flow_ratio", coFloat);\n',
     FLOW_DEFS + '    def = this->add("bottom_solid_infill_flow_ratio", coFloat);\n',
     'this->add("set_other_flow_ratios", coBool)')
edit("src/libslic3r/GCode.cpp",
     "    else if (sloped)\n        _mm3_per_mm *= m_config.scarf_joint_flow_ratio;\n",
     "    else if (sloped)\n        _mm3_per_mm *= m_config.scarf_joint_flow_ratio;\n"
     "    // Unify Slicer (from OrcaSlicer): per-feature flow ratios\n"
     "    if (m_config.set_other_flow_ratios) {\n"
     "        if (path.role() == erExternalPerimeter)\n"
     "            _mm3_per_mm *= m_config.outer_wall_flow_ratio;\n"
     "        else if (path.role() == erPerimeter)\n"
     "            _mm3_per_mm *= m_config.inner_wall_flow_ratio;\n"
     "        else if (path.role() == erOverhangPerimeter)\n"
     "            _mm3_per_mm *= m_config.overhang_flow_ratio;\n"
     "        else if (path.role() == erInternalInfill)\n"
     "            _mm3_per_mm *= m_config.sparse_infill_flow_ratio;\n"
     "        else if (path.role() == erSolidInfill)\n"
     "            _mm3_per_mm *= m_config.internal_solid_infill_flow_ratio;\n"
     "        else if (path.role() == erGapFill)\n"
     "            _mm3_per_mm *= m_config.gap_fill_flow_ratio;\n"
     "        else if (path.role() == erSupportMaterial)\n"
     "            _mm3_per_mm *= m_config.support_flow_ratio;\n"
     "        else if (path.role() == erSupportMaterialInterface)\n"
     "            _mm3_per_mm *= m_config.support_interface_flow_ratio;\n"
     "        // first layer (not brim / skirt)\n"
     "        if (this->on_first_layer() && path.role() != erBrim && path.role() != erSkirt)\n"
     "            _mm3_per_mm *= m_config.first_layer_flow_ratio;\n"
     "    }\n",
     "Unify Slicer (from OrcaSlicer): per-feature flow ratios")
_flow_keys = ('"set_other_flow_ratios", "first_layer_flow_ratio", "outer_wall_flow_ratio", "inner_wall_flow_ratio", '
              '"overhang_flow_ratio", "sparse_infill_flow_ratio", "internal_solid_infill_flow_ratio", "gap_fill_flow_ratio", '
              '"support_flow_ratio", "support_interface_flow_ratio", "top_layer_direction", "bottom_layer_direction",')
edit("src/libslic3r/Preset.cpp",
     '"top_solid_infill_flow_ratio","bottom_solid_infill_flow_ratio",',
     '"top_solid_infill_flow_ratio","bottom_solid_infill_flow_ratio",\n     ' + _flow_keys,
     '"set_other_flow_ratios", "first_layer_flow_ratio"')
edit("src/slic3r/GUI/Tab.cpp",
     '        optgroup->append_single_option_line("bottom_solid_infill_flow_ratio", "quality_settings_wall_and_surfaces#surface-flow-ratio");\n',
     '        optgroup->append_single_option_line("bottom_solid_infill_flow_ratio", "quality_settings_wall_and_surfaces#surface-flow-ratio");\n'
     '        // Unify Slicer (from OrcaSlicer): per-feature flow ratios\n'
     '        optgroup->append_single_option_line("set_other_flow_ratios");\n'
     '        optgroup->append_single_option_line("first_layer_flow_ratio");\n'
     '        optgroup->append_single_option_line("outer_wall_flow_ratio");\n'
     '        optgroup->append_single_option_line("inner_wall_flow_ratio");\n'
     '        optgroup->append_single_option_line("overhang_flow_ratio");\n'
     '        optgroup->append_single_option_line("sparse_infill_flow_ratio");\n'
     '        optgroup->append_single_option_line("internal_solid_infill_flow_ratio");\n'
     '        optgroup->append_single_option_line("gap_fill_flow_ratio");\n'
     '        optgroup->append_single_option_line("support_flow_ratio");\n'
     '        optgroup->append_single_option_line("support_interface_flow_ratio");\n',
     'append_single_option_line("set_other_flow_ratios")')
edit("src/slic3r/GUI/ConfigManipulation.cpp",
     '    //Orca: disable infill_direction/solid_infill_direction if sparse_infill_rotate_template/solid_infill_rotate_template is not empty value\n',
     '    // Unify Slicer (from OrcaSlicer): per-feature flow ratios only when "Set other flow ratios" is on\n'
     '    {\n'
     '        const bool has_other_flow = config->opt_bool("set_other_flow_ratios");\n'
     '        for (auto el : {"first_layer_flow_ratio", "outer_wall_flow_ratio", "inner_wall_flow_ratio", "overhang_flow_ratio", "sparse_infill_flow_ratio",\n'
     '                        "internal_solid_infill_flow_ratio", "gap_fill_flow_ratio", "support_flow_ratio", "support_interface_flow_ratio"})\n'
     '            toggle_line(el, has_other_flow);\n'
     '    }\n'
     '    // Unify Slicer (from OrcaSlicer): top / bottom layer direction need top / bottom shells\n'
     '    toggle_field("top_layer_direction", config->opt_int("top_shell_layers") > 0);\n'
     '    toggle_field("bottom_layer_direction", config->opt_int("bottom_shell_layers") > 0);\n'
     '    //Orca: disable infill_direction/solid_infill_direction if sparse_infill_rotate_template/solid_infill_rotate_template is not empty value\n',
     'toggle_line(el, has_other_flow)')

# ---------------------------------------------------------------------------------------------
# 3. Top / bottom layer direction (from OrcaSlicer 2.5.3)
# ---------------------------------------------------------------------------------------------
DIR_DEFS = """    // Unify Slicer (from OrcaSlicer 2.5.3): fixed top / bottom solid infill direction
    def = this->add("top_layer_direction", coFloat);
    def->label = L("Top layer direction");
    def->category = L("Strength");
    def->tooltip = L("Fixed angle for the top solid infill lines.\\nSet to -1 to follow the default solid infill direction.");
    def->sidetext = "°";	// degrees, don't need translation
    def->min = -1;
    def->max = 360;
    def->mode = comSimple;
    def->set_default_value(new ConfigOptionFloat(-1));

    def = this->add("bottom_layer_direction", coFloat);
    def->label = L("Bottom layer direction");
    def->category = L("Strength");
    def->tooltip = L("Fixed angle for the bottom solid infill lines.\\nSet to -1 to follow the default solid infill direction.");
    def->sidetext = "°";	// degrees, don't need translation
    def->min = -1;
    def->max = 360;
    def->mode = comSimple;
    def->set_default_value(new ConfigOptionFloat(-1));

"""
edit("src/libslic3r/PrintConfig.cpp",
     '    def = this->add("solid_infill_direction", coFloat);\n',
     DIR_DEFS + '    def = this->add("solid_infill_direction", coFloat);\n',
     'this->add("top_layer_direction", coFloat)')
edit("src/libslic3r/Fill/Fill.cpp",
     "                } else {\n"
     "                    params.angle = calculate_infill_rotation_angle(layer.object(), layer.id(), region_config.solid_infill_direction.value,\n"
     "                                                                   region_config.solid_infill_rotate_template.value);\n"
     "                    params.is_using_template_angle = !region_config.solid_infill_rotate_template.value.empty();\n"
     "                }\n",
     "                } else {\n"
     "                    // Unify Slicer (from OrcaSlicer): fixed top / bottom layer direction (-1 = follow the solid infill direction)\n"
     "                    const bool unify_top_dir    = surface.is_top() && region_config.top_layer_direction.value >= 0.;\n"
     "                    const bool unify_bottom_dir = surface.is_bottom() && region_config.bottom_layer_direction.value >= 0.;\n"
     "                    if (unify_top_dir || unify_bottom_dir) {\n"
     "                        params.angle = float(Geometry::deg2rad(unify_top_dir ? region_config.top_layer_direction.value : region_config.bottom_layer_direction.value));\n"
     "                        params.is_using_template_angle = true; // fixed angle, no per-layer rotation\n"
     "                    } else {\n"
     "                    params.angle = calculate_infill_rotation_angle(layer.object(), layer.id(), region_config.solid_infill_direction.value,\n"
     "                                                                   region_config.solid_infill_rotate_template.value);\n"
     "                    params.is_using_template_angle = !region_config.solid_infill_rotate_template.value.empty();\n"
     "                    }\n"
     "                }\n",
     "Unify Slicer (from OrcaSlicer): fixed top / bottom layer direction")
edit("src/libslic3r/PrintObject.cpp",
     '            || opt_key == "solid_infill_direction"\n',
     '            || opt_key == "solid_infill_direction"\n'
     '            || opt_key == "top_layer_direction"\n'
     '            || opt_key == "bottom_layer_direction"\n',
     'opt_key == "top_layer_direction"')
edit("src/slic3r/GUI/Tab.cpp",
     '        optgroup->append_single_option_line("solid_infill_direction", "strength_settings_infill#direction");\n',
     '        optgroup->append_single_option_line("solid_infill_direction", "strength_settings_infill#direction");\n'
     '        // Unify Slicer (from OrcaSlicer): fixed top / bottom layer direction\n'
     '        optgroup->append_single_option_line("top_layer_direction");\n'
     '        optgroup->append_single_option_line("bottom_layer_direction");\n',
     'append_single_option_line("top_layer_direction")')
