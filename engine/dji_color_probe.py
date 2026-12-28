"""Read-only Pocket 4P color evidence and LUT routing; no rendering or approval."""
import argparse
import json
from pathlib import Path
import subprocess

LUT_DIR = Path(__file__).resolve().parents[1] / "process/stage-3-final-color-mix/assets/lut"
LUTS = {
    "D-Log": "DJI OSMO Pocket 4P D-Log to Rec.709 V2.0 size33.cube",
    "D-Log2": "DJI OSMO Pocket 4P D-Log2 to Rec.709 V1.0 size65.cube",
}
PROFILES = {"D-Log": "D-Log", "D-Log2": "D-Log2", "Normal": "Rec.709",
            "Rec.709": "Rec.709", "Rec.2100 HLG": "Rec.2100 HLG", "D-Log M": "D-Log M"}
KEYS = {"gamma": "ColorGammaSxS", "model": "CameraModel", "lens": "LensType",
        "exposure_index": "ExposureInde", "white_balance": "WhiteBalance",
        "version": "SupVersion"}


def ffprobe_evidence(data):
    tags = data.get("format", {}).get("tags", {})
    return [{"field": field, "source": "ffprobe",
             "key": "com.dji.camera." + suffix, "value": tags["com.dji.camera." + suffix]}
            for field, suffix in KEYS.items() if "com.dji.camera." + suffix in tags]


def exiftool_evidence(output):
    # -G1 -a -s preserves repeated lines (e.g. white balance); don't discard
    # conflicting gamma entries by converting to a dict.
    evidence = []
    for line in output.splitlines():
        if ":" not in line:
            continue
        label, value = line.split(":", 1)
        parts = label.split()
        if len(parts) != 2 or parts[0] not in ("[Keys]", "[QuickTime]"):
            continue
        for field, suffix in KEYS.items():
            if parts[1] == "DjiCamera" + suffix:
                evidence.append({"field": field, "source": "exiftool",
                                 "key": label.strip(), "value": value.strip()})
    return evidence


def classify(evidence):
    def values(field):
        return {str(row["value"]).strip() for row in evidence if row["field"] == field}
    gammas = values("gamma")
    models = values("model")
    normalized = {PROFILES.get(g, "unknown") for g in gammas}
    profile, action, reason = "unknown", "BLOCKED", "GAMMA_MISSING"
    if gammas:
        if len(normalized) != 1 or len(gammas) > 1 and "unknown" in normalized:
            reason = "GAMMA_CONFLICT"
        else:
            profile = next(iter(normalized))
            if profile == "unknown":
                reason = "GAMMA_UNRECOGNIZED"
            elif models != {"PP-041"}:
                reason = "CAMERA_UNVERIFIED"
            elif profile in LUTS:
                action, reason = "APPLY_OFFICIAL_LUT", "PROFILE_CONFIRMED"
            elif profile == "Rec.709":
                action, reason = "BYPASS_LUT", "PROFILE_CONFIRMED"
            else:
                reason = "PROFILE_UNSUPPORTED"
    return {"color_profile": profile, "color_profile_source": sorted(
        {row["source"] for row in evidence if row["field"] == "gamma"}),
        "color_evidence": evidence, "action": action, "reason": reason,
        "lut_filename": LUTS[profile] if action == "APPLY_OFFICIAL_LUT" else None}


def probe(path):
    path = Path(path).resolve(strict=True)
    evidence, diagnostics, video = [], {}, []
    for name, command in (
        ("ffprobe", ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]),
        ("exiftool", ["exiftool", "-G1", "-a", "-s", "-u", *["-DjiCamera" + s for s in KEYS.values()], str(path)]),
    ):
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True, timeout=60)
            if name == "ffprobe":
                data = json.loads(result.stdout)
                evidence.extend(ffprobe_evidence(data))
                video = [{k: s.get(k) for k in ("index", "color_range", "color_space", "color_transfer", "color_primaries", "pix_fmt")}
                         for s in data.get("streams", []) if s.get("codec_type") == "video"]
            else:
                evidence.extend(exiftool_evidence(result.stdout))
            diagnostics[name] = {"status": "READ", "stderr": result.stderr.strip()}
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            diagnostics[name] = {"status": "UNAVAILABLE_OR_FAILED", "error": str(exc)}
    plan = classify(evidence)
    if plan["lut_filename"] and not (LUT_DIR / plan["lut_filename"]).is_file():
        plan.update(action="BLOCKED", reason="TECHNICAL_LUT_MISSING")
    return {"source_path": str(path), **plan, "detected_color_metadata": video,
            "diagnostics": diagnostics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    results = []
    for filename in args.files:
        try:
            results.append(probe(filename))
        except OSError as exc:
            results.append({"source_path": filename, "action": "BLOCKED", "reason": str(exc)})
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 1 if any(row["action"] == "BLOCKED" for row in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
