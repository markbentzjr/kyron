#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 6 ]; then
  echo "Usage: verify_release_install_upgrade.sh PREVIOUS_APK CANDIDATE_APK PACKAGE EXPECTED_VERSION_NAME EXPECTED_VERSION_CODE REPORT" >&2
  exit 2
fi

previous_apk=$1
candidate_apk=$2
package=$3
expected_name=$4
expected_code=$5
report=$6

require_file() {
  [ -f "$1" ] || { echo "Missing file: $1" >&2; exit 1; }
}
require_file "$previous_apk"
require_file "$candidate_apk"

adb wait-for-device
adb shell pm uninstall "$package" >/dev/null 2>&1 || true

previous_install=$(adb install "$previous_apk" 2>&1) || {
  echo "$previous_install" >"$report"
  echo "Previous release install command failed" >&2
  exit 1
}
printf '%s\n' "$previous_install" | grep -q 'Success' || {
  printf 'PREVIOUS INSTALL FAILED\n%s\n' "$previous_install" >"$report"
  echo "Previous release did not install" >&2
  exit 1
}

adb shell monkey -p "$package" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1 || true
sleep 5
previous_dump=$(adb shell dumpsys package "$package")
previous_package_excerpt=$(printf '%s\n' "$previous_dump" | sed -n '/Package \[/,/versionName=/p' | head -30)

upgrade_install=$(adb install -r "$candidate_apk" 2>&1) || {
  printf 'PREVIOUS INSTALL\n%s\n\nUPGRADE INSTALL COMMAND FAILED\n%s\n' "$previous_install" "$upgrade_install" >"$report"
  echo "Candidate upgrade install command failed" >&2
  exit 1
}
printf '%s\n' "$upgrade_install" | grep -q 'Success' || {
  printf 'PREVIOUS INSTALL\n%s\n\nUPGRADE INSTALL FAILED\n%s\n' "$previous_install" "$upgrade_install" >"$report"
  echo "Candidate did not install as an upgrade" >&2
  exit 1
}

adb shell am start -n "$package/.MainActivity" >/dev/null 2>&1 || true
sleep 8
current_dump=$(adb shell dumpsys package "$package")
current_package_excerpt=$(printf '%s\n' "$current_dump" | sed -n '/Package \[/,/versionName=/p' | head -30)
actual_code=$(printf '%s\n' "$current_dump" | sed -n 's/.*versionCode=\([0-9][0-9]*\).*/\1/p' | head -1)
actual_name=$(printf '%s\n' "$current_dump" | sed -n 's/.*versionName=\([^ ]*\).*/\1/p' | head -1)
pid=$(adb shell pidof "$package" 2>/dev/null | tr -d '\r' || true)

{
  echo "previous_install=$(printf '%s' "$previous_install" | tr '\n' ' ')"
  echo "previous_package_excerpt:"
  printf '%s\n' "$previous_package_excerpt"
  echo "upgrade_install=$(printf '%s' "$upgrade_install" | tr '\n' ' ')"
  echo "installed_version_code=$actual_code"
  echo "installed_version_name=$actual_name"
  echo "post_upgrade_package_excerpt:"
  printf '%s\n' "$current_package_excerpt"
  echo "post_upgrade_pid=${pid:-none}"
} >"$report"

[ "$actual_code" = "$expected_code" ] || { echo "Expected versionCode $expected_code, got $actual_code" >&2; exit 1; }
[ "$actual_name" = "$expected_name" ] || { echo "Expected versionName $expected_name, got $actual_name" >&2; exit 1; }
[ -n "$pid" ] || { echo "App process did not remain running after post-upgrade launch" >&2; exit 1; }
echo "install_upgrade=pass" >>"$report"
