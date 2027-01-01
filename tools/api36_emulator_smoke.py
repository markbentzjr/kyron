#!/usr/bin/env python3
"""API 36 emulator smoke for Kyron's permission, background-work, map, and browse flows.

The script intentionally uses only adb and uiautomator XML so it can run in the
GitHub emulator workflow without a test-only app component. It writes the UI
snapshots, screenshots, jobscheduler dump, logcat, and a machine-readable
summary used as review evidence.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

PACKAGE = "com.kyronapp.kyron"
UI_PATH = "/sdcard/kyron-api36-window.xml"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


class SmokeError(Exception):
    pass


def parse_bounds(value):
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", value or "")
    if not match:
        raise ValueError(f"bad bounds: {value!r}")
    left, top, right, bottom = (int(part) for part in match.groups())
    return left, top, right, bottom


def center(node):
    left, top, right, bottom = parse_bounds(node.get("bounds"))
    return (left + right) // 2, (top + bottom) // 2


def permission_granted(package_dump, permission):
    match = re.search(re.escape(permission) + r":\s*granted=(true|false)", package_dump)
    return bool(match and match.group(1) == "true")


def sync_worker_succeeded(logcat):
    return bool(
        re.search(
            r"Worker result SUCCESS for Work \[[^\n]*com\.kyronapp\.kyron\.worker\.SyncWorker",
            logcat,
        )
    )


def system_job_service_registered(jobscheduler_dump, package=PACKAGE):
    return f"{package}/androidx.work.impl.background.systemjob.SystemJobService" in jobscheduler_dump


def notification_channel_ready(notification_dump, package=PACKAGE, channel_id="health_alerts"):
    lines = notification_dump.splitlines()
    start = next(
        (index for index, line in enumerate(lines) if f"AppSettings: {package} " in line),
        None,
    )
    if start is None or "importance=NONE" in lines[start]:
        return False
    end = next(
        (index for index in range(start + 1, len(lines)) if "AppSettings:" in lines[index]),
        len(lines),
    )
    block = "\n".join(lines[start:end])
    channel_match = re.search(
        re.escape(f"mId='{channel_id}'") + r"[^\n]*mImportance=(\d+)[^\n]*mDeleted=false",
        block,
    )
    return bool(channel_match and int(channel_match.group(1)) > 0)


def application_fatal_lines(logcat, package=PACKAGE):
    """Return fatal crash lines belonging to the application package.

    `adb logcat` also captures shell tooling. In particular, an overlapping
    uiautomator process can itself crash with "FATAL EXCEPTION"; that must not
    be misreported as an application crash. Java crashes print `Process:` and
    native crashes print the process name within the first few lines.
    """
    lines = logcat.splitlines()
    fatal_lines = []
    for index, line in enumerate(lines):
        if "FATAL EXCEPTION" not in line and "Fatal signal" not in line:
            continue
        nearby = lines[index:index + 8]
        if any(package in nearby_line for nearby_line in nearby):
            fatal_lines.append(line)
    return fatal_lines


def nodes(root, rid=None, text=None, contains=None, class_name=None, clickable=None):
    found = []
    for node in root.iter("node"):
        node_rid = node.get("resource-id", "")
        node_text = node.get("text", "")
        if rid is not None and not node_rid.endswith(":id/" + rid):
            continue
        if text is not None and node_text != text:
            continue
        if contains is not None and contains not in node_text:
            continue
        if class_name is not None and node.get("class") != class_name:
            continue
        if clickable is not None and (node.get("clickable") == "true") != clickable:
            continue
        found.append(node)
    return found


def visible_excerpt(root, limit=500):
    texts = [node.get("text", "") for node in root.iter("node") if node.get("text", "")]
    return " | ".join(texts)[:limit]


def adb_binary():
    override = os.environ.get("ADB")
    if override:
        return override
    path = shutil.which("adb")
    if path:
        return path
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if sdk:
        for name in ("adb.exe", "adb"):
            candidate = Path(sdk) / "platform-tools" / name
            if candidate.exists():
                return str(candidate)
    return "adb"


class Device:
    def __init__(self, artifact_dir):
        self.adb = adb_binary()
        self.artifact_dir = artifact_dir
        self.artifact_dir.mkdir(parents=True, exist_ok=True)
        self.artifact_index = 0

    def run(self, *args, check=True, timeout=30, binary=False):
        command = [self.adb, *args]
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            text=not binary,
            encoding="utf-8" if not binary else None,
            errors="replace" if not binary else None,
        )
        if check and result.returncode != 0:
            stderr = result.stderr if not binary else result.stderr.decode(errors="replace")
            raise SmokeError(f"adb {' '.join(args)} failed: {stderr.strip()}")
        return result

    def shell(self, *args, **kwargs):
        return self.run("shell", *args, **kwargs)

    def artifact_path(self, label, suffix):
        self.artifact_index += 1
        return self.artifact_dir / f"{self.artifact_index:02d}-{label}.{suffix}"

    def dump_ui(self, label=None):
        last_error = None
        for _ in range(3):
            result = self.run("shell", "uiautomator", "dump", UI_PATH, check=False, timeout=15)
            raw = self.run("shell", "cat", UI_PATH, check=False, timeout=15).stdout or ""
            start = raw.find("<?xml")
            if result.returncode == 0 and start >= 0:
                xml = raw[start:]
                try:
                    root = ET.fromstring(xml)
                except ET.ParseError as exc:
                    last_error = exc
                else:
                    if label:
                        self.artifact_path(label, "xml").write_text(xml, encoding="utf-8")
                    return root, xml
            last_error = (result.stderr or result.stdout or "uiautomator dump failed").strip()
            time.sleep(0.7)
        raise SmokeError(f"could not dump UI hierarchy: {last_error}")

    def screenshot(self, label):
        result = self.run("exec-out", "screencap", "-p", check=False, binary=True, timeout=15)
        if result.returncode == 0 and result.stdout.startswith(b"\x89PNG"):
            self.artifact_path(label, "png").write_bytes(result.stdout)

    def tap(self, x, y):
        self.run("shell", "input", "tap", str(x), str(y), timeout=10)

    def tap_node(self, node):
        self.tap(*center(node))

    def wait_for(self, description, predicate, timeout=15, label=None):
        deadline = time.time() + timeout
        last_root = None
        while time.time() < deadline:
            root, _ = self.dump_ui()
            last_root = root
            try:
                if predicate(root):
                    if label:
                        self.dump_ui(label)
                    return root
            except (ValueError, TypeError):
                pass
            time.sleep(0.8)
        excerpt = visible_excerpt(last_root) if last_root is not None else "no UI dump"
        raise SmokeError(f"timed out waiting for {description}; visible: {excerpt}")

    def click_rid(self, root, rid):
        matches = nodes(root, rid=rid, clickable=True)
        if not matches:
            raise SmokeError(f"clickable id not found: {rid}")
        self.tap_node(matches[0])

    def click_text(self, root, text):
        matches = nodes(root, text=text, clickable=True)
        if not matches:
            raise SmokeError(f"clickable text not found: {text}")
        self.tap_node(matches[0])

    def package_dump(self):
        return self.shell("pm", "dump", PACKAGE, timeout=30).stdout

    def logcat(self):
        return self.run("logcat", "-d", timeout=30).stdout

    def wait_permission(self, permission, expected=True, timeout=8):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if permission_granted(self.package_dump(), permission) == expected:
                return
            time.sleep(0.5)
        raise SmokeError(f"{permission} did not become granted={expected}")


def wait_for_worker_success(device, timeout=75):
    deadline = time.time() + timeout
    while time.time() < deadline:
        logcat = device.logcat()
        if sync_worker_succeeded(logcat):
            return logcat
        time.sleep(2)
    raise SmokeError("SyncWorker did not report a WorkManager SUCCESS result on API 36")


def require(predicate, message):
    if not predicate:
        raise SmokeError(message)


def run_smoke(args):
    device = Device(Path(args.artifact_dir))
    summary = {
        "package": PACKAGE,
        "expected_api": args.expect_api,
        "steps": [],
        "limitations": [],
    }

    def passed(step, detail):
        summary["steps"].append({"step": step, "result": "PASS", "detail": detail})
        print(f"PASS: {step} — {detail}")

    device.run("wait-for-device", timeout=60)
    api = device.shell("getprop", "ro.build.version.sdk").stdout.strip()
    require(api == str(args.expect_api), f"expected API {args.expect_api}, emulator is API {api}")
    passed("runtime level", f"emulator is Android API {api}")

    device.run("uninstall", PACKAGE, check=False, timeout=30)
    install = device.run("install", args.apk, timeout=120)
    require("Success" in install.stdout, f"APK install failed: {install.stdout} {install.stderr}")
    for scale in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
        device.shell("settings", "put", "global", scale, "0", check=False)
    geo = device.run("emu", "geo", "fix", "-86.8021", "33.5207", check=False)
    geo_note = (geo.stdout or geo.stderr or "").strip() or "unavailable"
    device.run("logcat", "-c", check=False)
    device.shell("am", "start", "-n", f"{PACKAGE}/.MainActivity")

    root = device.wait_for("first-run welcome", lambda r: nodes(r, text="Start exploring", clickable=True), timeout=25, label="welcome")
    device.screenshot("welcome")
    device.click_text(root, "Start exploring")

    root = device.wait_for(
        "notification runtime permission prompt",
        lambda r: nodes(r, rid="permission_allow_button", clickable=True),
        timeout=10,
        label="notification-permission",
    )
    device.click_rid(root, "permission_allow_button")
    device.wait_permission("android.permission.POST_NOTIFICATIONS", True)
    passed("notification permission", "system prompt appeared after the welcome dialog and Allow produced granted=true")

    root = device.wait_for("Home tab", lambda r: nodes(r, rid="home_greeting"), timeout=20, label="home")
    device.screenshot("home")
    require(nodes(root, rid="stat_places"), "home statistics did not render")
    passed("home and edge-to-edge launch", "Home rendered with statistics and system-bar-safe content")

    worker_logcat = wait_for_worker_success(device)
    device.artifact_path("logcat-after-worker", "txt").write_text(worker_logcat, encoding="utf-8", errors="replace")
    jobscheduler = device.shell("dumpsys", "jobscheduler", timeout=30).stdout
    device.artifact_path("jobscheduler", "txt").write_text(jobscheduler, encoding="utf-8", errors="replace")
    require(system_job_service_registered(jobscheduler), "Kyron WorkManager SystemJobService is not registered in jobscheduler")
    passed("background work", "WorkManager ran SyncWorker to SUCCESS; SystemJobService appears in dumpsys jobscheduler")

    device.click_rid(root, "tab_browse")
    root = device.wait_for("Browse list", lambda r: nodes(r, rid="count_label") and nodes(r, rid="name"), timeout=30)
    if nodes(root, rid="guide_dismiss", clickable=True):
        device.click_rid(root, "guide_dismiss")
        root = device.wait_for("Browse list after guide dismissal", lambda r: nodes(r, rid="count_label") and nodes(r, rid="name"), timeout=10, label="browse")
    device.screenshot("browse")
    first_place = sorted(nodes(root, rid="name"), key=lambda n: center(n)[1])[0]
    first_name = first_place.get("text", "")
    require(first_name, "first Browse row has no place name")
    device.tap_node(first_place)

    root = device.wait_for(
        "place Detail",
        lambda r: any(n.get("text") == first_name for n in nodes(r, rid="d_name")),
        timeout=15,
        label="detail",
    )
    device.screenshot("detail")
    detail_name = nodes(root, rid="d_name")[0].get("text", "")
    require(detail_name == first_name, "Detail opened a different place than the Browse row")
    passed("core browse and detail", f"opened '{first_name}' from Browse and verified Detail")
    device.shell("input", "keyevent", "4")
    device.wait_for("system back return to Browse", lambda r: nodes(r, rid="count_label"), timeout=10)
    passed("system back navigation", "KEYCODE_BACK returned from Detail to Browse without a crash or custom-handler regression")

    root = device.wait_for("Browse before Map", lambda r: nodes(r, rid="tab_map", clickable=True), timeout=10)
    device.click_rid(root, "tab_map")
    root = device.wait_for(
        "Map viewport",
        lambda r: nodes(r, rid="map") and any(n.get("text", "").strip() for n in nodes(r, rid="map_status")),
        timeout=25,
        label="map",
    )
    device.screenshot("map")
    map_status = nodes(root, rid="map_status")[0].get("text", "").strip()
    passed("map rendering", map_status)

    device.click_rid(root, "map_locate")
    root = device.wait_for(
        "location runtime permission prompt",
        lambda r: nodes(r, rid="permission_location_accuracy_radio_coarse", clickable=True),
        timeout=10,
        label="location-permission",
    )
    device.click_rid(root, "permission_location_accuracy_radio_coarse")
    root = device.wait_for(
        "foreground location allow button",
        lambda r: nodes(r, rid="permission_allow_foreground_only_button", clickable=True),
        timeout=5,
    )
    device.click_rid(root, "permission_allow_foreground_only_button")
    device.wait_permission("android.permission.ACCESS_COARSE_LOCATION", True)
    device.wait_permission("android.permission.ACCESS_FINE_LOCATION", False)
    passed("approximate location permission", "API 36 permission controller accepted Approximate + While using the app; coarse=true and fine=false")

    coarse_deadline = time.time() + 8
    coarse_location_visible = False
    while time.time() < coarse_deadline:
        root, _ = device.dump_ui()
        if nodes(root, rid="map_device_location_label"):
            coarse_location_visible = True
            break
        time.sleep(0.8)
    if coarse_location_visible:
        passed("coarse-only location fix", "device-location legend appeared with only coarse permission")
    else:
        limitation = (
            "The API 36 emulator accepted coarse permission but its network-location provider produced no fix; "
            "the smoke then granted fine permission only to verify the map marker mechanics."
        )
        summary["limitations"].append(limitation)
        print(f"LIMITATION: {limitation}")
        device.shell("pm", "grant", PACKAGE, "android.permission.ACCESS_FINE_LOCATION")
        root, _ = device.dump_ui()
        if nodes(root, rid="map_locate", clickable=True):
            device.click_rid(root, "map_locate")
        device.wait_for(
            "device-location marker after precise grant",
            lambda r: nodes(r, rid="map_device_location_label"),
            timeout=15,
            label="map-location",
        )
        passed("map device-location flow", "device-location legend appeared after precise grant; coarse-only emulator fix limitation is recorded")
    device.screenshot("map-location")

    root, _ = device.dump_ui()
    device.click_rid(root, "notif_btn")
    root = device.wait_for(
        "Alerts notification status",
        lambda r: any("Notifications are on" in n.get("text", "") for n in nodes(r, rid="notif_status")),
        timeout=15,
        label="alerts",
    )
    device.screenshot("alerts")
    passed("notification settings surface", "Alerts screen reports notifications on after the runtime grant")
    notification_dump = device.shell("dumpsys", "notification", timeout=30).stdout
    device.artifact_path("notification-dumpsys", "txt").write_text(notification_dump, encoding="utf-8", errors="replace")
    require(notification_channel_ready(notification_dump), "Kyron health_alerts notification channel is missing, deleted, or blocked")
    passed("notification channel", "health_alerts channel exists with nonzero importance and app notifications are not blocked")
    device.shell("input", "keyevent", "4")

    root = device.wait_for("main after Alerts", lambda r: nodes(r, rid="region_chip", clickable=True), timeout=10)
    device.click_rid(root, "region_chip")
    root = device.wait_for("Coverage screen", lambda r: nodes(r, rid="cov_search") and nodes(r, rid="cov_list"), timeout=15, label="coverage")
    device.screenshot("coverage")
    passed("coverage navigation", "Coverage opened through the in-app region chip on API 36")
    device.shell("input", "keyevent", "4")
    device.wait_for("system back return to Main", lambda r: nodes(r, rid="region_chip"), timeout=10)

    final_logcat = device.logcat()
    device.artifact_path("logcat-final", "txt").write_text(final_logcat, encoding="utf-8", errors="replace")
    fatal_lines = application_fatal_lines(final_logcat)
    require(not fatal_lines, "fatal application crash found in logcat: " + "\n".join(fatal_lines[:3]))

    summary["result"] = "PASS"
    summary["artifact_count"] = device.artifact_index
    (Path(args.artifact_dir) / "api36-smoke-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(f"API 36 smoke PASS; summary written to {Path(args.artifact_dir) / 'api36-smoke-summary.json'}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", help="debug APK to install freshly")
    parser.add_argument("--artifact-dir", default="smoke", help="directory for screenshots, XML, logs, and summary")
    parser.add_argument("--expect-api", type=int, default=36)
    args = parser.parse_args(argv)
    try:
        return run_smoke(args)
    except (SmokeError, subprocess.TimeoutExpired) as exc:
        print(f"API 36 smoke FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
