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
    "Gemini_API": "",
    "news_API": "",
    "music": {
        "believer": "https://youtube.com",
        "rise up": "https://youtube.com"
    },
    "custom_shortcuts": {}
}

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
    custom_shortcuts_dict: dict | None = None
) -> dict:
    """Saves updated API keys, music dictionary, and custom shortcuts to config.json."""
    existing = _read_existing_file() or DEFAULT_CONFIG

    if music_dict is not None:
        cleaned_music = {
            k.lower().strip(): v.strip()
            for k, v in music_dict.items()
            if k.strip() and v.strip()
        }
    else:
        existing_music = existing.get("music")
        cleaned_music = existing_music if isinstance(existing_music, dict) else DEFAULT_CONFIG["music"].copy()

    if custom_shortcuts_dict is not None:
        cleaned_shortcuts = {
            k.lower().strip(): v.strip().strip('"')
            for k, v in custom_shortcuts_dict.items()
            if k.strip() and v.strip()
        }
    else:
        existing_shortcuts = existing.get("custom_shortcuts")
        cleaned_shortcuts = existing_shortcuts if isinstance(existing_shortcuts, dict) else {}

    updated = {
        "Gemini_API": gemini_api.strip(),
        "news_API": news_api.strip(),
        "music": cleaned_music,
        "custom_shortcuts": cleaned_shortcuts
    }
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(updated, f, indent=4)
    return updated

def load_config() -> dict:
    """Loads settings from config.json, creating it if missing or invalid."""
    data = _read_existing_file()
    if data is not None:
        return {
            "Gemini_API": str(data.get("Gemini_API", "")).strip(),
            "news_API": str(data.get("news_API", "")).strip(),
            "music": data.get("music") if isinstance(data.get("music"), dict) else DEFAULT_CONFIG["music"].copy(),
            "custom_shortcuts": data.get("custom_shortcuts") if isinstance(data.get("custom_shortcuts"), dict) else {}
        }

    return save_config("", "", DEFAULT_CONFIG["music"].copy(), {})

def scan_desktop_shortcuts() -> dict[str, str]:
    """Automatically scans Desktop and Start Menu folders for .lnk and .url shortcuts."""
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
                # Skip uninstallers or system helper links
                if not base_name or "uninstall" in base_name or "readme" in base_name:
                    continue
                if base_name not in discovered:
                    discovered[base_name] = file_path

    return discovered

if __name__ == "__main__":
    cfg = load_config()
    apps = scan_desktop_shortcuts()
    print(f"Loaded config. Discovered {len(apps)} desktop/Start Menu apps:")
    print(list(apps.keys())[:15])

