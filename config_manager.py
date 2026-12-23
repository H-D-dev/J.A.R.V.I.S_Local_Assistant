import glob
import json
import os
import sys

def get_app_dir() -> str:
    """Returns the folder where Jarvis.exe (or main.py) is located."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(get_app_dir(), "config.json")

DEFAULT_CONFIG = {
    "assistant_name": "Jarvis",
    "voice_gender": "Male",
    "Gemini_API": "",
    "news_API": "",
    "music": {},
    "custom_shortcuts": {},
    "allow_auto_write": False
}

_cached_config: dict | None = None
_cached_mtime: float = -1.0

def _read_existing_file() -> dict | None:
    """Safely reads config.json directly without triggering save_config."""
    if not os.path.exists(CONFIG_PATH):
        return None
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return None

def save_config(
    gemini_api: str,
    news_api: str = "",
    music_dict: dict | None = None,
    custom_shortcuts_dict: dict | None = None,
    allow_auto_write: bool | None = None,
    assistant_name: str | None = None,
    voice_gender: str | None = None
) -> dict:
    """Saves updated assistant settings to config.json and refreshes the memory cache."""
    global _cached_config, _cached_mtime
    existing = _read_existing_file() or DEFAULT_CONFIG

    if assistant_name is not None:
        final_name = assistant_name.strip() or "Jarvis"
    else:
        final_name = str(existing.get("assistant_name", "Jarvis")).strip() or "Jarvis"

    if voice_gender is not None:
        final_gender = voice_gender.strip().title() if voice_gender.strip().lower() in ("male", "female") else "Male"
    else:
        raw_g = str(existing.get("voice_gender", "Male")).strip().title()
        final_gender = raw_g if raw_g in ("Male", "Female") else "Male"

    if music_dict is not None:
        cleaned_music = {
            k.lower().strip(): v.strip()
            for k, v in music_dict.items()
            if k.strip() and v.strip()
        }
    else:
        existing_music = existing.get("music")
        cleaned_music = existing_music if isinstance(existing_music, dict) else {}

    if custom_shortcuts_dict is not None:
        cleaned_shortcuts = {
            k.lower().strip(): v.strip().strip('"')
            for k, v in custom_shortcuts_dict.items()
            if k.strip() and v.strip()
        }
    else:
        existing_shortcuts = existing.get("custom_shortcuts")
        cleaned_shortcuts = existing_shortcuts if isinstance(existing_shortcuts, dict) else {}

    if allow_auto_write is not None:
        final_auto_write = bool(allow_auto_write)
    else:
        final_auto_write = bool(existing.get("allow_auto_write", False))

    updated = {
        "assistant_name": final_name,
        "voice_gender": final_gender,
        "Gemini_API": gemini_api.strip(),
        "news_API": news_api.strip(),
        "music": cleaned_music,
        "custom_shortcuts": cleaned_shortcuts,
        "allow_auto_write": final_auto_write
    }
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(updated, f, indent=4)

    _cached_config = dict(updated)
    try:
        _cached_mtime = os.path.getmtime(CONFIG_PATH)
    except OSError:
        _cached_mtime = -1.0
    return updated

def load_config() -> dict:
    """Loads settings from memory cache or config.json, creating it if missing."""
    global _cached_config, _cached_mtime
    try:
        if os.path.exists(CONFIG_PATH):
            mtime = os.path.getmtime(CONFIG_PATH)
            if _cached_config is not None and mtime == _cached_mtime:
                return dict(_cached_config)
    except OSError:
        mtime = -1.0

    data = _read_existing_file()
    if data is not None:
        raw_g = str(data.get("voice_gender", "Male")).strip().title()
        parsed = {
            "assistant_name": str(data.get("assistant_name", "Jarvis")).strip() or "Jarvis",
            "voice_gender": raw_g if raw_g in ("Male", "Female") else "Male",
            "Gemini_API": str(data.get("Gemini_API", "")).strip(),
            "news_API": str(data.get("news_API", "")).strip(),
            "music": data.get("music") if isinstance(data.get("music"), dict) else {},
            "custom_shortcuts": data.get("custom_shortcuts") if isinstance(data.get("custom_shortcuts"), dict) else {},
            "allow_auto_write": bool(data.get("allow_auto_write", False))
        }
        _cached_config = dict(parsed)
        _cached_mtime = mtime
        return parsed

    return save_config("", "", {}, {}, False, "Jarvis", "Male")

def scan_desktop_shortcuts() -> dict[str, str]:
    """Scans Desktop and Start Menu folders for .lnk and .url shortcuts."""
    discovered = {}
    search_folders = [
        os.path.expandvars(r"%USERPROFILE%\Desktop"),
        os.path.expandvars(r"%PUBLIC%\Desktop"),
        os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs"),
        os.path.expandvars(r"%ProgramData%\Microsoft\Windows\Start Menu\Programs"),
    ]

    for folder in search_folders:
        if not os.path.exists(folder):
            continue
        for ext in ("*.lnk", "*.url"):
            pattern = os.path.join(folder, "**", ext)
            for file_path in glob.glob(pattern, recursive=True):
                base_name = os.path.splitext(os.path.basename(file_path))[0].lower().strip()
                if not base_name or "uninstall" in base_name or "readme" in base_name:
                    continue
                if base_name not in discovered:
                    discovered[base_name] = file_path

    return discovered
