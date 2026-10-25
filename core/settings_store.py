import json
import os

SETTINGS_PATH = os.path.join("data", "settings.json")

DEFAULTS = {
    "conf_thresh": 0.60,
    "camera_index": 0,
    "hold_frames": 8,
    "letter_cooldown_sec": 0.85,
    "tts_enabled": True,
    "theme": "dark",
    "mirror": True,
}


def load_settings():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(SETTINGS_PATH):
        save_settings(DEFAULTS.copy())
        return DEFAULTS.copy()
    with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    out = DEFAULTS.copy()
    out.update({k: data[k] for k in DEFAULTS if k in data})
    return out


def save_settings(data):
    os.makedirs("data", exist_ok=True)
    merged = DEFAULTS.copy()
    merged.update(data)
    merged["conf_thresh"] = float(min(0.95, max(0.40, merged["conf_thresh"])))
    merged["camera_index"] = int(merged["camera_index"])
    merged["hold_frames"] = int(min(30, max(3, merged["hold_frames"])))
    merged["letter_cooldown_sec"] = float(min(3.0, max(0.2, merged["letter_cooldown_sec"])))
    merged["tts_enabled"] = bool(merged["tts_enabled"])
    merged["theme"] = "light" if merged.get("theme") == "light" else "dark"
    merged["mirror"] = bool(merged["mirror"])
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2)
    return merged
