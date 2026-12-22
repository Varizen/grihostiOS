#!/usr/bin/env bash
# Build the GrihostiOS Android beta APK and publish it to downloads/.
#
# Usage:  ./android/build-apk.sh [version]
# Requires: JDK 17, Android SDK 34, Gradle 8.9 on PATH (or GRADLE_BIN set).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-1.0.0-beta}"
GRADLE="${GRADLE_BIN:-gradle}"

cd "$ROOT/android"
"$GRADLE" assembleRelease --no-daemon

APK="app/build/outputs/apk/release/app-release.apk"
if [ ! -f "$APK" ]; then
  echo "Build did not produce $APK" >&2
  exit 1
fi

mkdir -p "$ROOT/downloads"
OUT="$ROOT/downloads/grihosti-android-${VERSION}.apk"
cp "$APK" "$OUT"

echo "Published: $OUT"
echo "Size:      $(wc -c < "$OUT") bytes"
echo "SHA-256:   $(sha256sum "$OUT" | cut -d' ' -f1)"
