#!/usr/bin/env python3
"""Grade native-wallpaper signals in one saved HakiOS boot log."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys


TARGET = (1080, 2340, 3.0)
TARGET_CLASS = "360w-780h@3x~iphone"
PROCESSES = {"backboardd", "collectionsposter", "mobileassetd", "paperboard", "posterboard",
             "preferences", "springboard", "syncdefaultsd", "windowserver"}
LOOKUP = re.compile(r"(?P<kind>failed lookup|failed activation): name = (?P<service>[^,]+),.*?"
                    r"requestor = (?P<process>[^\[]+)\[\d+\], error = (?P<error>\d+)")
DISPLAY = re.compile(r"StartWindowServer: main display info:.*?size:\{(\d+),(\d+)\} scale:(\d+(?:\.\d+)?)")
MATCH = re.compile(r"(?:Looking for default wallpaper .*?logicalScreenClass: '|wallpaper-probe: .*?logicalScreenClass=')([^']+)'")
VARIANT_OPEN = re.compile(r"wallpaper-probe: (\w+)\[(\d+)\] open ([^\r\n]+)")
SNAPSHOT = re.compile(r"hakios: layers: .*?contents <CGImage [^>]+>.*?width = (\d+), height = (\d+).*?of UIImageView")
SURFACE = re.compile(r"MiniIOSurface: (CollectionsPoster|PosterBoard|SpringBoard|backboardd)\[(\d+)\] "
                     r"created surface (\d+): (\d+)x(\d+) '(\w{4})'")
XPC_EXIT = re.compile(r"\((?:user|pid|system)/[^)]*?([\w.]+) \[(\d+)\]\).*?exited due to (SIG\w+)")
WALLPAPER_ERROR = re.compile(r"No wallpaper (?:bundle|collection|configuration file) found|"
                            r"No 'Wallpaper\.plist' file found|Could not decode 'Wallpaper\.plist'|"
                            r"Failed to (?:get default|create synthesized) wallpaper|"
                            r"Failed to update static descriptors for com\.apple\.WallpaperKit\.CollectionsPoster|"
                            r"Failed to load (?:homeConfig|complication layout) .*?CollectionsPoster|"
                            r"\(CollectionsPoster\)\).*?file doesn't exist for definition|"
                            r"CollectionsPoster finished refresh and found new descriptors.*?proactive timed out",
                            re.I)
GFX_OR_PANIC = re.compile(r"\bpanic\(cpu|\bGPU hang\b|\bTHE KERNEL HUNG\b|"
                          r"Failed to initialize Metal or OpenGLES contexts!|fbflip: flush wait timed out", re.I)


def analyze(log):
    lookup = defaultdict(list)
    modes, classes, surfaces, crashes, wallpaper_errors, graphics_errors = [], [], [], [], [], []
    opened_paths, snapshots = [], []
    for number, line in enumerate(log.splitlines(), 1):
        if item := LOOKUP.search(line):
            kind, service, process, error = item.groups()
            if process.lower() in PROCESSES:
                lookup[kind, service, process, int(error)].append(number)
        if item := DISPLAY.search(line):
            width, height, scale = item.groups()
            modes.append({"line": number, "pixels": [int(width), int(height)], "scale": float(scale)})
        if item := MATCH.search(line):
            classes.append({"line": number, "class": item[1]})
        if item := VARIANT_OPEN.search(line):
            process, pid, opened = item.groups()
            opened_paths.append({"line": number, "process": process, "pid": int(pid), "path": opened})
        if item := SNAPSHOT.search(line):
            width, height = item.groups()
            snapshots.append({"line": number, "pixels": [int(width), int(height)]})
        if item := SURFACE.search(line):
            process, pid, sid, width, height, fmt = item.groups()
            surfaces.append({"line": number, "process": process, "pid": int(pid), "surface": int(sid),
                             "pixels": [int(width), int(height)], "format": fmt})
        if item := XPC_EXIT.search(line):
            label, pid, signal = item.groups()
            process = label.rsplit(".", 1)[-1]
            if process.lower() in PROCESSES and signal not in {"SIGTERM", "SIGKILL"}:
                crashes.append({"line": number, "process": process, "pid": int(pid), "signal": signal})
        if item := WALLPAPER_ERROR.search(line):
            wallpaper_errors.append({"line": number, "reason": item[0]})
        if item := GFX_OR_PANIC.search(line):
            graphics_errors.append({"line": number, "reason": item[0]})

    relevant = re.compile(r"wallpaper|poster|paperboard|mobileasset|extensionkit|pluginkit", re.I)
    cellular_only = re.compile(r"^com\.apple\.commcenter(?:\.coretelephony)?\.xpc$", re.I)
    lookups = [{"kind": kind, "service": service, "process": process, "error": error, "lines": lines,
                "wallpaper_chain": bool(
                    relevant.search(service)
                    or (process.lower() in {"collectionsposter", "paperboard"})
                    or (process.lower() == "mobileassetd" and not cellular_only.match(service))
                )}
               for (kind, service, process, error), lines in sorted(lookup.items())]
    abnormal = [surface for surface in surfaces if surface["process"] == "CollectionsPoster"
                and min(surface["pixels"]) <= 1]
    blockers = []
    if any(tuple((*mode["pixels"], mode["scale"])) != TARGET for mode in modes):
        blockers.append("WindowServer display geometry differs from 1080x2340 @3x")
    if any(entry["class"] != TARGET_CLASS for entry in classes):
        blockers.append("WallpaperKit requested a different logical screen class")
    if abnormal:
        blockers.append("unexplained empty or one-pixel CollectionsPoster surface")
    if any(entry["wallpaper_chain"] for entry in lookups):
        blockers.append("wallpaper-chain IPC failure")
    if crashes or wallpaper_errors or graphics_errors:
        blockers.append("process, wallpaper, or graphics error")

    has_direct_native_surface = any(
        surface["process"] == "CollectionsPoster" and surface["pixels"] == list(TARGET[:2])
        for surface in surfaces
    )
    has_layered_native_composite = (
        any(surface["process"] == "CollectionsPoster" and min(surface["pixels"]) > 1 for surface in surfaces)
        and any(surface["process"] == "backboardd" and surface["pixels"] == list(TARGET[:2]) for surface in surfaces)
        and any(snap["pixels"] == list(TARGET[:2]) for snap in snapshots)
    )
    missing = []
    if not modes:
        missing.append("WindowServer display geometry")
    if not classes:
        missing.append("WallpaperKit logical class selection")
    if not (has_direct_native_surface or has_layered_native_composite):
        missing.append("native-sized CollectionsPoster surface")
    return {
        "log_status": "BLOCKED" if blockers else "UNVERIFIED" if missing else "SIGNALS_PRESENT",
        "blockers": blockers, "missing": missing, "display": modes, "requested_classes": classes,
        "opened_variants": opened_paths, "snapshots": snapshots,
        "surfaces": surfaces, "lookup_and_activation_errors": lookups, "crashes": crashes,
        "wallpaper_errors": wallpaper_errors, "graphics_errors": graphics_errors,
        "visible_output_and_persistence": "UNVERIFIED",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.log.read_bytes()
    report = analyze(raw.decode("utf-8-sig", errors="replace").replace("\0", ""))
    report["log_sha256"] = hashlib.sha256(raw).hexdigest()
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(report["log_status"])
    return {"SIGNALS_PRESENT": 0, "UNVERIFIED": 1, "BLOCKED": 2}[report["log_status"]]


if __name__ == "__main__":
    sys.exit(main())
