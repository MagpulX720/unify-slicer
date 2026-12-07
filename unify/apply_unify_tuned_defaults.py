# Unify Slicer: Overhang layer height plate check (issue #17).
# The tuned Unify process/filament profiles that used to be made here were removed on Dec 7 2026 (owner's call):
# Unify ships no profiles of its own for now; a basic PLA profile will be added back after more testing.
# The file name is kept so apply_unify_phase3.py runs it unchanged.

print("Applying Unify Overhang layer height plate check (issue #17)")

# --- Issue #17 (Nov 22): Overhang layer height must match on every object of the plate --------------------------
# Objects with different Overhang layer height settings slice on different layer schedules; the owner chose to allow
# only plates where every object uses the same settings, so that case can't happen.
edit("src/libslic3r/Print.cpp",
     "    if (extruders.empty())\n        return { L(\"No extrusions under current settings.\") };\n",
     "    if (extruders.empty())\n        return { L(\"No extrusions under current settings.\") };\n\n"
     "    // Unify Slicer: Overhang layer height must be set the same way for every object on the plate (issue #17)\n"
     "    if (m_objects.size() > 1) {\n"
     "        const PrintObjectConfig &c0 = m_objects.front()->config();\n"
     "        for (const PrintObject *obj : m_objects) {\n"
     "            const PrintObjectConfig &c = obj->config();\n"
     "            const bool differs = c.unify_overhang_layers.value != c0.unify_overhang_layers.value ||\n"
     "                (c0.unify_overhang_layers.value &&\n"
     "                 (c.unify_overhang_layers_manual_min.value != c0.unify_overhang_layers_manual_min.value ||\n"
     "                  std::abs(c.unify_overhang_layers_min.value - c0.unify_overhang_layers_min.value) > EPSILON ||\n"
     "                  c.unify_overhang_layers_manual_steps.value != c0.unify_overhang_layers_manual_steps.value ||\n"
     "                  c.unify_overhang_layers_steps.value != c0.unify_overhang_layers_steps.value));\n"
     "            if (differs)\n"
     "                return { L(\"Overhang layer height must be set the same way for every object on the plate. \"\n"
     "                           \"Match it on all objects (or turn it off on all of them), then slice again.\"),\n"
     "                         obj, \"unify_overhang_layers\" };\n"
     "        }\n"
     "    }\n",
     "Overhang layer height must be set the same way for every object on the plate (issue #17)")
