#!/bin/bash
# Build Unify Slicer locally on an Apple silicon Mac.
# Run in Terminal:  bash <(curl -fsSL https://raw.githubusercontent.com/MagpulX720/unify-slicer/main/unify/build_local_mac.sh)
# Everything goes in ~/unify-build. Progress is logged to ~/unify-build/build.log.
# Safe to re-run: finished steps (dependencies) are skipped.
set -eo pipefail

WORK="$HOME/unify-build"
SRC="$WORK/src"
LOG="$WORK/build.log"
ARCH="$(uname -m)"
mkdir -p "$WORK"
exec > >(tee -a "$LOG") 2>&1
step() { echo; echo "===== [$(date '+%H:%M:%S')] $* ====="; }

step "Unify Slicer local build ($ARCH)"

# Keep the Mac awake until this script ends.
caffeinate -dimsu -w $$ &

step "Xcode"
if [ ! -d /Applications/Xcode.app ]; then
  echo "Xcode.app not found in /Applications. Install it from the App Store, open it once, then re-run."; exit 1
fi
if [ "$(xcode-select -p)" != "/Applications/Xcode.app/Contents/Developer" ]; then
  echo "Pointing command-line tools at Xcode (asks for your Mac password)..."
  sudo xcode-select -s /Applications/Xcode.app
fi
if ! xcodebuild -checkFirstLaunchStatus >/dev/null 2>&1; then
  echo "Accepting Xcode licence / finishing first-launch setup (asks for your Mac password)..."
  sudo xcodebuild -license accept
  sudo xcodebuild -runFirstLaunch
fi
xcodebuild -version

step "Homebrew and build tools"
if ! command -v brew >/dev/null 2>&1; then
  if [ -x /opt/homebrew/bin/brew ]; then eval "$(/opt/homebrew/bin/brew shellenv)"
  else
    echo "Installing Homebrew (asks for your Mac password)..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    eval "$(/opt/homebrew/bin/brew shellenv)"
  fi
fi
brew install git git-lfs automake texinfo libtool gettext pkgconf yasm nasm || true
git lfs install >/dev/null 2>&1 || true

# OrcaSlicer 2.5.3 (Unify's base) builds with CMake 4.3 -> private copy in a venv.
if [ ! -x "$WORK/venv/bin/cmake" ] || ! "$WORK/venv/bin/cmake" --version | grep -q "version 4\.3"; then
  python3 -m venv "$WORK/venv"
  "$WORK/venv/bin/pip" install --upgrade pip >/dev/null
  "$WORK/venv/bin/pip" install "cmake~=4.3.0" ninja
fi
export PATH="$WORK/venv/bin:$PATH"
cmake --version | head -1

step "Get Unify Slicer source"
if [ ! -d "$SRC/.git" ]; then
  git clone --recursive https://github.com/MagpulX720/unify-slicer.git "$SRC"
else
  git -C "$SRC" checkout -- . 2>/dev/null || true
  git -C "$SRC" pull --ff-only
  git -C "$SRC" submodule update --init --recursive
fi
cd "$SRC"
# Work-in-progress files Claude is testing before they are pushed (only when ~/unify-build/overlay/USE_OVERLAY exists).
if [ -f "$WORK/overlay/USE_OVERLAY" ]; then
  echo "Using local test files from $WORK/overlay"
  (cd "$WORK/overlay" && find . -type f ! -name USE_OVERLAY -print | while read -r f; do mkdir -p "$SRC/$(dirname "$f")"; cp "$f" "$SRC/$f"; echo "  overlay: $f"; done)
fi
python3 unify/prebuild.py

# The U logo images are committed (unify/branding/brand_orca.py), nothing to generate here.

step "Build dependencies (first time only, ~45-90 min)"
if [ -f "$WORK/.deps_done_orca2.5" ] && [ -d "deps/build/$ARCH/OrcaSlicer_dep" ]; then
  echo "Already built, skipping."
else
  ZSTD_WAS=0; brew list zstd >/dev/null 2>&1 && ZSTD_WAS=1 && brew unlink zstd || true
  ./build_release_macos.sh -dx -a "$ARCH" -t 10.15
  [ "$ZSTD_WAS" = 1 ] && brew link zstd || true
  touch "$WORK/.deps_done_orca2.5"
fi

step "Build Unify Slicer (~15-30 min)"
./build_release_macos.sh -s -n -x -a "$ARCH" -t 10.15

step "Install to /Applications"
APP_SRC="build/$ARCH/OrcaSlicer/OrcaSlicer.app"
test -d "$APP_SRC"
rm -rf "/Applications/Unify Slicer.app"
cp -R "$APP_SRC" "/Applications/Unify Slicer.app"
PL="/Applications/Unify Slicer.app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleName Unify Slicer" "$PL" || true
/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName Unify Slicer" "$PL" 2>/dev/null || /usr/libexec/PlistBuddy -c "Add :CFBundleDisplayName string Unify Slicer" "$PL"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier local.unify.slicer" "$PL"
codesign --force --deep --sign - "/Applications/Unify Slicer.app"
xattr -dr com.apple.quarantine "/Applications/Unify Slicer.app" 2>/dev/null || true
touch "/Applications/Unify Slicer.app"  # refresh Finder/Dock icon cache

step "DONE - Unify Slicer is in your Applications folder"
echo "UNIFY_BUILD_SUCCESS"
