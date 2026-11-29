#!/usr/bin/env python3
"""Unify Slicer pre-build step (OrcaSlicer 2.5 base).
Since the move to OrcaSlicer 2.5.3 all Unify changes live directly in the source and the profiles,
so the only build-time step left is the version/build stamp shown on the splash screen and in About.
Step UNIFY_VERSION up for each released build (0.9.1, 0.9.2, ...; 1.0.0 = finished)."""
import datetime, pathlib, subprocess

UNIFY_VERSION = "0.9.1"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def _git(*args):
    try:
        return subprocess.check_output(["git", "-C", str(ROOT)] + list(args), text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""


build_no  = _git("rev-list", "--count", "HEAD") or "0"
build_sha = _git("rev-parse", "--short", "HEAD") or "local"
build_dt  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
(ROOT / "src/slic3r/GUI/UnifyBuildInfo.hpp").write_text(
    "#pragma once\n// Written by unify/prebuild.py at build time.\n"
    f'#define UNIFY_VERSION "{UNIFY_VERSION}"\n'
    f'#define UNIFY_BUILD_NUMBER "{build_no}"\n'
    f'#define UNIFY_BUILD_STAMP "{UNIFY_VERSION} Beta (build {build_no}, {build_dt}, {build_sha})"\n', encoding="utf-8")
print(f"Unify Slicer {UNIFY_VERSION} Beta (build {build_no}, {build_sha})")
