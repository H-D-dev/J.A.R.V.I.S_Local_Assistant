import difflib
import os
import re
import threading
import webbrowser
import xml.etree.ElementTree as ET
from datetime import datetime

import pygetwindow as gw
import pyttsx3
import requests
import speech_recognition as sr

from client import ask_gemini, ask_gemini_with_screen
from config_manager import load_config, scan_desktop_shortcuts

try:
    import pythoncom
except ImportError:
    pythoncom = None

r = sr.Recognizer()
_tts_lock = threading.Lock()

# Auto-scan Desktop and Start Menu apps once on startup
DISCOVERED_APPS = scan_desktop_shortcuts()

BUILTIN_WEB_APPS = {
    "google": "https://google.com",
    "youtube": "https://youtube.com",
    "whatsapp": "https://whatsapp.com",
}

COMMON_ALIASES = {
    "vscode": "visual studio code",
    "vs code": "visual studio code",
    "yt": "youtube",
    "wa": "whatsapp",
    "chrome": "google chrome",
    "edge": "microsoft edge",
}

def refresh_discovered_apps():
    """Refreshes the list of auto-detected Desktop/Start Menu shortcuts."""
    global DISCOVERED_APPS
    DISCOVERED_APPS = scan_desktop_shortcuts()
    return DISCOVERED_APPS

def speak(text: str, on_log=None):
    """Speaks text aloud safely across background threads and logs it to the UI."""
    if on_log:
        on_log("Jarvis", text)
    else:
        print(f"Jarvis: {text}")

    with _tts_lock:
        if pythoncom is not None:
            pythoncom.CoInitialize()
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        finally:
            if pythoncom is not None:
                pythoncom.CoUninitialize()

def _best_match(query: str, candidates: list[str], cutoff: float = 0.62) -> str | None:
    """Finds the closest matching string from candidates using fuzzy matching."""
    q = COMMON_ALIASES.get(query.lower().strip(), query.lower().strip())
    if not q or not candidates:
        return None
    if q in candidates:
        return q

    # Check if query is a clear substring of any candidate (e.g., "chrome" -> "google chrome")
    substring_hits = [c for c in candidates if q in c]
    if substring_hits:
        return min(substring_hits, key=len)

    # Fuzzy similarity match for typos / speech errors (e.g., "googlee" -> "google")
    matches = difflib.get_close_matches(q, candidates, n=1, cutoff=cutoff)
    return matches[0] if matches else None

def _normalize_command(raw_cmd: str) -> str:
   
    cleaned = re.sub(r"\s+", " ", raw_cmd.lower().strip())
    if not cleaned:
        return ""

    # Collapse 3+ repeated letters (e.g., "goooogle" -> "google", "oopen" -> "open")
    collapsed = re.sub(r"(.)\1{2,}", r"\1\1", cleaned)

    # Catch multi-word shutdown typos like "shtut down", "shut sown", "shutt down"
    if _best_match(collapsed, ["shutdown", "shut down", "close jarvis"], cutoff=0.72):
        return "shutdown"

    # Split stuck-together commands like "opengoogle" or "closechrome"
    for prefix in ("open", "close", "play"):
        if collapsed.startswith(prefix) and len(collapsed) > len(prefix) and collapsed[len(prefix)] != " ":
            collapsed = f"{prefix} {collapsed[len(prefix):]}"
            break

    parts = collapsed.split(" ", 1)
    first_word = parts[0]
    rest = parts[1] if len(parts) > 1 else ""

    action_verbs = ["open", "close", "play", "news", "time", "date", "shutdown"]
    matched_verb = _best_match(first_word, action_verbs, cutoff=0.72)

    if matched_verb:
        return f"{matched_verb} {rest}".strip()
    return collapsed


def _is_unintelligible(text: str) -> bool:
    """Detects random keyboard mash or completely garbled speech with no real words."""
    letters_only = re.sub(r"[^a-zA-Z]", "", text)
    if len(letters_only) < 2:
        return True
    vowels = sum(1 for ch in letters_only.lower() if ch in "aeiouy")
    if len(letters_only) >= 4 and vowels == 0:
        return True
    return False

def _launch_target(target: str):
    """Opens either a web URL or a local file/shortcut path."""
    if target.startswith(("http://", "https://")):
        webbrowser.open_new_tab(target)
    else:
        expanded = os.path.expandvars(target)
        os.startfile(expanded)

def closing_app(app_query: str, custom_shortcuts: dict | None = None, on_log=None):
    """Closes open windows matching the given app name (with alias and fuzzy support)."""
    if not app_query:
        speak("Please tell me which application to close.", on_log)
        return

    resolved_query = COMMON_ALIASES.get(app_query.lower().strip(), app_query.lower().strip())
    custom_shortcuts = custom_shortcuts or {}

    # Check if the user is closing a custom web shortcut (e.g., "close my portal")
    search_terms = [resolved_query]
    if resolved_query in custom_shortcuts:
        target_val = custom_shortcuts[resolved_query]
        if target_val.startswith(("http://", "https://")):
            # Match either the custom shortcut name or common browsers
            search_terms.extend(["chrome", "edge", "brave", "firefox", "opera"])
        else:
            exe_stem = os.path.splitext(os.path.basename(target_val))[0].lower()
            if exe_stem:
                search_terms.append(exe_stem)

    # Exclude Jarvis's own window so it doesn't abruptly kill itself
    all_windows = [
        w for w in gw.getAllWindows()
        if w.title.strip() and "j.a.r.v.i.s." not in w.title.lower()
    ]
    closed_any = False

    # Direct substring match on open window titles
    for win in all_windows:
        w_title_lower = win.title.lower()
        if any(term in w_title_lower for term in search_terms):
            try:
                win.close()
                closed_any = True
            except Exception:
                pass

    #  Fuzzy match against window title segments 
    if not closed_any and all_windows:
        segment_to_win = {}
        for win in all_windows:
            for part in win.title.split(" - "):
                clean_part = part.lower().strip()
                if clean_part:
                    segment_to_win[clean_part] = win

        matched_seg = _best_match(resolved_query, list(segment_to_win.keys()), cutoff=0.60)
        if matched_seg:
            try:
                segment_to_win[matched_seg].close()
                closed_any = True
            except Exception:
                pass

    if closed_any:
        speak(f"Closing {resolved_query.title()}", on_log)
    else:
        speak(f"{resolved_query.title()} is not open right now.", on_log)

def read_rss_headlines(rss_url: str, count: int = 3, on_log=None):
    resp = requests.get(rss_url, timeout=10)
    if resp.status_code == 200:
        root = ET.fromstring(resp.content)
        items = root.findall(".//item")
        for i, item in enumerate(items[:count], start=1):
            title = item.find("title").text
            if title:
                clean_title = title.rsplit(" - ", 1)[0]
                speak(f"{i}. {clean_title}", on_log)
    else:
        speak("Sorry, I could not fetch those headlines right now.", on_log)

def processcommand(c: str, on_log=None, on_shutdown=None):
    """Processes voice or typed commands with fuzzy matching and auto-detected apps."""
    if _is_unintelligible(c):
        speak("Sorry, I can't understand the command.", on_log)
        return

    cmd = _normalize_command(c)
    config = load_config()
    custom_shortcuts = config.get("custom_shortcuts", {})

    # --- 1. POWER / SHUTDOWN COMMANDS ---
    if any(phrase in cmd for phrase in ["shutdown pc", "shut down pc", "shutdown computer", "shut down computer"]):
        speak("Shutting down your PC in 5 seconds. Goodbye sir.", on_log)
        os.system("shutdown /s /t 5")
        os._exit(0)

    elif cmd in ("shutdown", "shut down", "exit", "quit", "close jarvis"):
        speak("Thank you sir for using me, have a nice day. System shut down successful.", on_log)
        for window in gw.getAllWindows():
            if "visual studio code" in window.title.lower():
                try:
                    window.close()
                except Exception:
                    pass
        if on_shutdown:
            on_shutdown()
        os._exit(0)


    #  UNIVERSAL OPEN COMMAND 
    elif cmd == "open" or cmd.startswith("open "):
        target_query = cmd.removeprefix("open").strip()
        if not target_query:
            speak("Please tell me what you would like to open.", on_log)
            return

        target_query = COMMON_ALIASES.get(target_query, target_query)

        # Combine all available launch targets (User Custom Shortcuts take highest priority)
        combined_apps: dict[str, str] = {}
        combined_apps.update(DISCOVERED_APPS)
        combined_apps.update(BUILTIN_WEB_APPS)
        combined_apps.update(custom_shortcuts)

        if "snipping" in target_query:
            snip_path = os.path.expandvars(
                r"%ProgramData%\Microsoft\Windows\Start Menu\Programs\Accessories\Snipping Tool.lnk"
            )
            if os.path.exists(snip_path):
                os.startfile(snip_path)
            else:
                os.system("start ms-screenclip:")
            speak("Opening Snipping Tool", on_log)
            return

        matched_app = _best_match(target_query, list(combined_apps.keys()), cutoff=0.60)
        if matched_app:
            try:
                _launch_target(combined_apps[matched_app])
                speak(f"Opening {matched_app.title()}", on_log)
            except Exception as e:
                speak(f"Sorry, I found {matched_app.title()} but could not open it: {e}", on_log)
        else:
            speak(f"Sorry, I couldn't find an app or shortcut matching {target_query}.", on_log)

    # UNIVERSAL CLOSE COMMAND 
    elif cmd == "close" or cmd.startswith("close "):
        app_query = cmd.removeprefix("close").strip()
        if not app_query:
            speak("Please tell me which application to close.", on_log)
            return

        app_query = COMMON_ALIASES.get(app_query, app_query)
        all_known = list(DISCOVERED_APPS.keys()) + list(custom_shortcuts.keys()) + list(BUILTIN_WEB_APPS.keys())
        matched_known = _best_match(app_query, all_known, cutoff=0.65)
        closing_app(matched_known or app_query, custom_shortcuts=custom_shortcuts, on_log=on_log)

    #  PLAY MUSIC 
    elif cmd == "play" or cmd.startswith("play "):
        song_query = cmd.removeprefix("play").strip()
        if not song_query:
            speak("Please tell me which song to play.", on_log)
            return

        music_dict = config.get("music", {})
        matched_song = _best_match(song_query, list(music_dict.keys()), cutoff=0.60)
        if matched_song:
            speak(f"Playing {matched_song.title()}", on_log)
            webbrowser.open(music_dict[matched_song])
        else:
            speak(f"The song {song_query} is not in your library. You can add it in Settings.", on_log)

    # NEWS HEADLINES
    elif "news" in cmd:
        newsapi = config.get("news_API", "").strip()
        if not newsapi:
            speak("News API key is not set. You can add it anytime in Settings.", on_log)
            return

        base_url = "https://newsapi.org"
        india_endpoint = base_url + "/v2/everything"
        world_endpoint = base_url + "/v2/top-headlines"

        speak("Here are the major news headlines from India.", on_log)
        try:
            r_india = requests.get(
                india_endpoint,
                params={"q": "India", "sortBy": "publishedAt", "language": "en", "apiKey": newsapi, "pageSize": 3},
                timeout=10
            )
            if r_india.status_code == 200:
                for i, article in enumerate(r_india.json().get("articles", []), start=1):
                    title = article.get("title")
                    if title:
                        speak(f"{i}. {title.rsplit(' - ', 1)[0]}", on_log)
            else:
                speak("Sorry, I could not fetch India news right now. Please check your News API key.", on_log)
        except Exception:
            speak("Sorry, there was a network error fetching India news.", on_log)

        speak("And here are the major news headlines from around the world.", on_log)
        try:
            r_world = requests.get(
                world_endpoint,
                params={"country": "us", "apiKey": newsapi, "pageSize": 3},
                timeout=10
            )
            if r_world.status_code == 200:
                for i, article in enumerate(r_world.json().get("articles", []), start=1):
                    title = article.get("title")
                    if title:
                        speak(f"{i}. {title.rsplit(' - ', 1)[0]}", on_log)
            else:
                speak("Sorry, I could not fetch world news right now.", on_log)
        except Exception:
            speak("Sorry, there was a network error fetching world news.", on_log)

    # --- 6. TIME & DATE ---
    elif "time" in cmd and len(cmd.split()) <= 5:
        current_time = datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}", on_log)

    elif ("date" in cmd or "day" in cmd) and len(cmd.split()) <= 5:
        current_date = datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {current_date}", on_log)

    # --- 7. SCREEN VISION ---
    elif any(word in cmd for word in ["screen", "what am i looking at", "read this", "explain this", "fix this error"]):
        speak("Let me take a look at your screen.", on_log)
        answer = ask_gemini_with_screen(c)
        speak(answer, on_log)

    # --- 8. GENERAL CONVERSATION / QUESTIONS ---
    else:
        answer = ask_gemini(c)
        speak(answer, on_log)

def run_voice_loop(stop_event: threading.Event, on_status=None, on_log=None, on_shutdown=None):
    """Background voice loop controlled by the UI Start/Stop button."""
    def set_status(text, color="#38BDF8"):
        if on_status:
            on_status(text, color)
        else:
            print(f"[Status] {text}")

    speak("Initializing Jarvis.", on_log)

    while not stop_event.is_set():
        r.pause_threshold = 0.5
        r.dynamic_energy_threshold = True

        try:
            set_status("Listening for 'Jarvis'...", "#38BDF8")
            with sr.Microphone() as source:
                audio = r.listen(source, timeout=4, phrase_time_limit=3)

            if stop_event.is_set():
                break

            word = r.recognize_google(audio, language="en-IN")
            if _best_match(word.lower().strip(), ["jarvis"], cutoff=0.75):
                set_status("Active — Speak your command...", "#10B981")
                speak("Yes, how can I help you sir? Please speak.", on_log)

                with sr.Microphone() as source:
                    audio = r.listen(source, timeout=6, phrase_time_limit=10)

                if stop_event.is_set():
                    break

                command = r.recognize_google(audio, language="en-IN")
                if on_log:
                    on_log("You", command)
                else:
                    print(f"You said: {command}")

                set_status("Thinking...", "#F59E0B")
                processcommand(command, on_log=on_log, on_shutdown=on_shutdown)

        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            continue
        except sr.RequestError:
            speak("Speech recognition service is unavailable. Please check your internet connection.", on_log)
        except Exception as e:
            if not stop_event.is_set():
                print(f"Listener notice: {e}")

    set_status("Ready to start", "#38BDF8")

if __name__ == "__main__":
    dummy_stop = threading.Event()
    try:
        run_voice_loop(dummy_stop)
    except KeyboardInterrupt:
        dummy_stop.set()





