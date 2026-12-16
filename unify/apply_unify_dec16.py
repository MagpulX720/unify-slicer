# Unify Slicer (Dec 16 2026) - runs at the end of apply_unify_dec8.py (uses apply_unify.py's edit()).
# Filament sync from the U1: a slot is matched to a system preset by its exact name ("<vendor> <type> <subtype>"),
# then to "Generic <type>". When neither matched (unknown brand, empty slot reported as "NONE", or a type with no
# Generic preset) the slot kept whatever preset it had before, which could be any preset (e.g. AMOLEN PLA SILK).
# Now it falls back to the system Generic PLA preset.

print("Dec 16: filament sync falls back to Generic PLA")

edit("src/slic3r/GUI/Plater.cpp",
     "        if ((to_lower(type) == to_lower(filament_type)) && \n"
     "                (to_lower(base) == to_lower(generic_base))) {\n"
     "            return &preset;\n"
     "        }\n"
     "    }\n"
     "\n"
     "    return nullptr;\n",
     "        if ((to_lower(type) == to_lower(filament_type)) && \n"
     "                (to_lower(base) == to_lower(generic_base))) {\n"
     "            return &preset;\n"
     "        }\n"
     "    }\n"
     "\n"
     "    // Unify Slicer (Dec 16): nothing matched - use Generic PLA, not whatever preset the slot had before.\n"
     "    for (auto& preset : preset_bundle->filaments) {\n"
     "        if (preset.is_compatible && preset.is_system && to_lower(extract_base_filament_name(preset.name)) == \"generic pla\") {\n"
     "            BOOST_LOG_TRIVIAL(info) << \"Unify filament sync: no preset for '\" << filament_name << \"' (\" << filament_type << \"), using \" << preset.name;\n"
     "            return &preset;\n"
     "        }\n"
     "    }\n"
     "\n"
     "    return nullptr;\n",
     "Unify Slicer (Dec 16): nothing matched")
