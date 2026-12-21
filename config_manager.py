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
    }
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

def save_config(gemini_api: str, news_api: str = "", music_dict: dict | None = None) -> dict:
    """Saves updated API keys and music dictionary to config.json."""
    existing = _read_existing_file() or DEFAULT_CONFIG

    if music_dict is not None:
        cleaned_music = {
            k.lower().strip(): v.strip()
            for k, v in music_dict.items()
            if k.strip() and v.strip()
        }
    else:
        existing_music = existing.get("music")
        cleaned_music = (
            existing_music
            if isinstance(existing_music, dict)
            else DEFAULT_CONFIG["music"].copy()
        )

    updated = {
        "Gemini_API": gemini_api.strip(),
        "news_API": news_api.strip(),
        "music": cleaned_music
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
            "music": (
                data.get("music")
                if isinstance(data.get("music"), dict)
                else DEFAULT_CONFIG["music"].copy()
            )
        }

    # First-time setup: seed from existing local My_API.py / music_library.py if present
    seeded_gemini = ""
    seeded_news = ""
    seeded_music = DEFAULT_CONFIG["music"].copy()

    try:
        import My_API
        seeded_gemini = getattr(My_API, "Gemini_API", "").strip()
        seeded_news = getattr(My_API, "news_API", "").strip()
    except ImportError:
        pass

    try:
        import music_library
        if isinstance(getattr(music_library, "music", None), dict) and music_library.music:
            seeded_music = {
                k.lower().strip(): v.strip()
                for k, v in music_library.music.items()
            }
    except ImportError:
        pass

    return save_config(seeded_gemini, seeded_news, seeded_music)

if __name__ == "__main__":
    cfg = load_config()
    print("Config loaded successfully from:", CONFIG_PATH)
    print("Gemini_API set:", bool(cfg["Gemini_API"]))
    print("news_API set:", bool(cfg["news_API"]))
    print("Songs in library:", list(cfg["music"].keys()))
