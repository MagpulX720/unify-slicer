# Unify Slicer

Unify Slicer is a macOS build of **OrcaSlicer 2.5.3** (derived from Bambu Studio / PrusaSlicer), focused on the Snapmaker U1, with:

- the **Snapmaker U1** machine, process and filament profiles from OrcaSlicer 2.5.3, plus the U1 resonance fast check in the start G-code and adaptive bed mesh;
- **Unify house presets** for the U1 0.4 nozzle (`resources/profiles/Snapmaker`): PLA 0.20 Balanced, PLA 0.12 Fine Detail, PLA 0.20 Articulated (no supports), Silk PLA 0.20 Shine, PETG 0.20 Balanced, PETG 0.24 Strong, plus Unify PLA / Unify PETG / Eryone Silk PLA Silver filaments. Slow down for curled perimeters is off;
- **every Bambu Lab printer OrcaSlicer 2.5.3 supports**: A1 mini, A1, A2L, P1P, P1S, P2S, X1, X1 Carbon, X1E, X2D, H2D, H2D Pro, H2S, H2C;
- Unify features: **Overhang layer height** (thinner layers at overhangs), **Inner wall overhang slowdown**, the **Adaptive** wall generator, **smarter bridge direction**, and the **U1 resonance fast check** with its result log (Calibration > Resonance check log);
- its own settings folder (`~/Library/Application Support/Unify_Slicer`) so it never clashes with OrcaSlicer or Snapmaker Orca.

Unify's changes are committed directly in the source (search for "Unify Slicer"), so a new OrcaSlicer release can be merged with git. `unify/prebuild.py` writes the version stamp (step `UNIFY_VERSION` up for each release); `unify/branding/brand_orca.py` regenerates the U logo images.

Build: run **Actions > Build Unify Slicer (macOS)** (or push to `main`), or build locally with `unify/build_local_mac.sh`. The DMG appears under Releases. Licensed AGPL-3.0 like OrcaSlicer.
