# Unify Slicer (Dec 7 2026): Overhang layer height + prime tower fixes.
# 1) Crash "WipeTowerIntegration::append_tcr2 unexpected toolchange": with Independent support layer height on
#    (the Snapmaker U1 profiles turn it on), the support interface lands on a support-only layer between two thin
#    overhang layers. The prime tower skips support-only layers, but the G-code still switches to the interface
#    filament there, so the tower plan and the G-code disagree. Fix: when Overhang layer height and the prime tower
#    are both on, supports follow the object's layers (as if Independent support layer height were off).
# 2) Huge prime tower with thin overhang layers: every tool change primes a fixed volume, and the tower is sized for
#    its thinnest layer. Fix: when Overhang layer height is on, the prime on a thinner-than-normal layer is scaled by
#    layer height / normal layer height (never below 50%), so the tower keeps its normal size.
# Runs at the end of apply_unify_toolchange.py (uses apply_unify.py's edit()).

print("Overhang layer height + prime tower: supports follow object layers, prime scaled on thin layers")

M = "Unify Slicer: OLH + prime tower"

# Helper used by the support code.
edit("src/libslic3r/PrintConfig.hpp",
     "} // namespace Slic3r\n",
     "// " + M + " - supports follow the object's layers when Overhang layer height and the prime tower are both on,\n"
     "// otherwise support-only layers make tool changes the prime tower never planned (append_tcr2 error).\n"
     "inline bool unify_independent_support_layers(const PrintConfig &print_config, const PrintObjectConfig &object_config)\n"
     "{\n"
     "    return print_config.independent_support_layer_height.value &&\n"
     "           !(print_config.enable_prime_tower.value && object_config.unify_overhang_layers.value);\n"
     "}\n"
     "\n"
     "} // namespace Slic3r\n",
     "unify_independent_support_layers(")

edit("src/libslic3r/Slicing.cpp",
     "    if (!print_config.independent_support_layer_height) {\n"
     "        params.gap_raft_object =",
     "    if (!unify_independent_support_layers(print_config, object_config)) { // " + M + "\n"
     "        params.gap_raft_object =",
     M + "\n        params.gap_raft_object")

edit("src/libslic3r/Support/SupportParameters.hpp",
     "independent_layer_height = print_config.independent_support_layer_height;",
     "independent_layer_height = unify_independent_support_layers(print_config, object_config); // " + M,
     "unify_independent_support_layers(print_config, object_config); // ")

edit("src/libslic3r/Support/SupportMaterial.hpp",
     "!m_print_config->independent_support_layer_height.value; }",
     "!unify_independent_support_layers(*m_print_config, *m_object_config); } // " + M,
     "unify_independent_support_layers(*m_print_config")

edit("src/libslic3r/Support/SupportMaterial.cpp",
     "        // BBS: need to consider adaptive layer heights\n"
     "        if (print_config.independent_support_layer_height) {\n",
     "        // BBS: need to consider adaptive layer heights\n"
     "        const bool unify_isl = unify_independent_support_layers(print_config, object_config); // " + M + "\n"
     "        if (unify_isl) {\n",
     "const bool unify_isl =")
edit("src/libslic3r/Support/SupportMaterial.cpp",
     "SupportMaterialInternal::has_bridging_extrusions(layer) && print_config.independent_support_layer_height) {",
     "SupportMaterialInternal::has_bridging_extrusions(layer) && unify_isl) {",
     "has_bridging_extrusions(layer) && unify_isl)")
edit("src/libslic3r/Support/SupportMaterial.cpp",
     "            if (!print_config.independent_support_layer_height)\n                bridging_height =",
     "            if (!unify_isl)\n                bridging_height =",
     "if (!unify_isl)\n                bridging_height")
edit("src/libslic3r/Support/SupportMaterial.cpp",
     "bridging_layer->height = print_config.independent_support_layer_height ? 0. : object_config.layer_height;",
     "bridging_layer->height = unify_isl ? 0. : object_config.layer_height;",
     "bridging_layer->height = unify_isl ?")
edit("src/libslic3r/Support/SupportMaterial.cpp",
     "    if (object.print()->config().independent_support_layer_height) {\n        // If the layer is extruded with no bridging flow",
     "    if (unify_independent_support_layers(object.print()->config(), object.config())) { // " + M + "\n        // If the layer is extruded with no bridging flow",
     "unify_independent_support_layers(object.print()->config(), object.config())")

# Turning the prime tower on/off now changes how supports are layered when Overhang layer height is on.
edit("src/libslic3r/Print.cpp",
     "            || opt_key == \"graphic_effect_plate_temp\"\n            || opt_key == \"enable_prime_tower\"\n",
     "            || opt_key == \"graphic_effect_plate_temp\"\n",
     "// " + M + ": prime tower toggle")
edit("src/libslic3r/Print.cpp",
     "        } else if (opt_key == \"filament_soluble\"\n                || opt_key == \"filament_is_support\"\n",
     "        } else if (opt_key == \"enable_prime_tower\") { // " + M + ": prime tower toggle (support layering)\n"
     "            steps.emplace_back(psWipeTower);\n            steps.emplace_back(psSkirtBrim);\n"
     "            osteps.emplace_back(posSupportMaterial);\n            osteps.emplace_back(posSimplifySupportPath);\n"
     "        } else if (opt_key == \"filament_soluble\"\n                || opt_key == \"filament_is_support\"\n",
     "} else if (opt_key == \"enable_prime_tower\") { // ")

# Prime less on thinner overhang layers (WipeTower2 / non-Bambu printers such as the U1).
edit("src/libslic3r/Print.cpp",
     "                        // request a toolchange at the wipe tower with at least volume_to_wipe purging amount\n"
     "                        wipe_tower.plan_toolchange((float) layer_tools.print_z, (float) layer_tools.wipe_tower_layer_height,\n"
     "                                                   current_extruder_id, extruder_id, volume_to_wipe);\n",
     "                        // " + M + " - Overhang layer height: prime less on thinner layers so the tower keeps its\n"
     "                        // normal size (prime scales with layer height / normal layer height, never below 50%).\n"
     "                        if (!first_layer && !(m_config.purge_in_prime_tower && m_config.single_extruder_multi_material)) {\n"
     "                            double unify_nominal_h = 0.;\n"
     "                            for (const PrintObject *unify_obj : m_objects)\n"
     "                                if (unify_obj->config().unify_overhang_layers.value)\n"
     "                                    unify_nominal_h = std::max(unify_nominal_h, unify_obj->config().layer_height.value);\n"
     "                            const double unify_h = layer_tools.wipe_tower_layer_height;\n"
     "                            if (unify_nominal_h > EPSILON && unify_h > EPSILON && unify_h < unify_nominal_h - EPSILON)\n"
     "                                volume_to_wipe *= float(std::max(0.5, unify_h / unify_nominal_h));\n"
     "                        }\n"
     "                        // request a toolchange at the wipe tower with at least volume_to_wipe purging amount\n"
     "                        wipe_tower.plan_toolchange((float) layer_tools.print_z, (float) layer_tools.wipe_tower_layer_height,\n"
     "                                                   current_extruder_id, extruder_id, volume_to_wipe);\n",
     "Overhang layer height: prime less on thinner layers")
