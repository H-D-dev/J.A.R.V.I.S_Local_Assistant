import difflib
import os
import re
import threading
import time
import webbrowser
import xml.etree.ElementTree as ET
from datetime import datetime

import pyautogui
import pygetwindow as gw
import pyperclip
import pyttsx3
import requests
import speech_recognition as sr

from client import ask_gemini, ask_gemini_with_screen, generate_editor_payload
from config_manager import load_config, scan_desktop_shortcuts

try:
    import pythoncom
except ImportError:
    pythoncom = None

pyautogui.FAILSAFE = True

r = sr.Recognizer()
_tts_lock = threading.Lock()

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

    substring_hits = [c for c in candidates if q in c]
    if substring_hits:
        return min(substring_hits, key=len)

    matches = difflib.get_close_matches(q, candidates, n=1, cutoff=cutoff)
    return matches[0] if matches else None

def _normalize_command(raw_cmd: str) -> str:
    """Cleans repeated typo characters, splits stuck verbs, and fixes misspelled verbs."""
    cleaned = re.sub(r"\s+", " ", raw_cmd.lower().strip())
    if not cleaned:
        return ""

    collapsed = re.sub(r"(.)\1{2,}", r"\1\1", cleaned)

    if _best_match(collapsed, ["shutdown", "shut down", "close jarvis"], cutoff=0.72):
        return "shutdown"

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

    search_terms = [resolved_query]
    if resolved_query in custom_shortcuts:
        target_val = custom_shortcuts[resolved_query]
        if target_val.startswith(("http://", "https://")):
            search_terms.extend(["chrome", "edge", "brave", "firefox", "opera"])
        else:
            exe_stem = os.path.splitext(os.path.basename(target_val))[0].lower()
            if exe_stem:
                search_terms.append(exe_stem)

    all_windows = [
        w for w in gw.getAllWindows()
        if w.title.strip() and "j.a.r.v.i.s." not in w.title.lower()
    ]
    closed_any = False

    for win in all_windows:
        w_title_lower = win.title.lower()
        if any(term in w_title_lower for term in search_terms):
            try:
                win.close()
                closed_any = True
            except Exception:
                pass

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

def _detect_editor_action(cmd: str) -> str | None:
    """Detects whether the command wants Jarvis to fix code, solve questions, or type text."""
    # Mode 1: Fix code directly in editor
    if any(p in cmd for p in [
        "fix the code", "fix this code", "fix code", "correct the code",
        "correct this code", "debug the code", "debug this code", "fix my code"
    ]):
        return "fix_code"

    # Mode 2A: Solve ALL questions shown on screen (with typo tolerance like "slove all tte questions")
    if any(w in cmd for w in ["question", "questions"]) and any(
        w in cmd for w in ["all", "every", "each", "both"]
    ) and any(
        _best_match(tok, ["solve", "answer", "write"], cutoff=0.72) for tok in cmd.split()
    ):
        return "solve_all"

    # Mode 2B: Solve a single specific question shown on screen
    if any(w in cmd for w in ["question", "screen"]) and any(
        _best_match(tok, ["solve", "answer"], cutoff=0.75) for tok in cmd.split()
    ):
        return "solve_single"

    # Mode 3: Draft / type text at the cursor with a 5-second placement window
    if any(p in cmd for p in [
        "write it", "type it", "paste it", "write this", "type this",
        "draft an email", "draft the email", "write an email", "write the email",
        "in the editor", "in notepad", "in vs code", "at the cursor"
    ]) or (cmd.startswith(("write ", "type ", "draft ")) and any(w in cmd for w in ["email", "essay", "paragraph", "about", "letter", "note", "code"])):
        return "write_text"

    return None

def _focus_target_editor(click_center: bool = True):
    """Finds the visible editor/document window beneath Jarvis, activates it, and focuses its text area."""
    editor_keywords = [
        "visual studio code", "notepad", "idle", "pycharm", "sublime",
        "word", "docs", "chrome", "edge", "brave", "firefox", "opera"
    ]
    candidates = [
        w for w in gw.getAllWindows()
        if w.title.strip()
        and w.visible
        and not w.isMinimized
        and "j.a.r.v.i.s." not in w.title.lower()
    ]

    target_win = None
    # 1. Prefer known code/text editors or browsers first
    for win in candidates:
        title_l = win.title.lower()
        if any(k in title_l for k in editor_keywords):
            target_win = win
            break

    # 2. Otherwise pick the top-most visible non-Jarvis window
    if target_win is None and candidates:
        target_win = candidates[0]

    if target_win is not None:
        try:
            target_win.activate()
            time.sleep(0.25)
        except Exception:
            pyautogui.hotkey("alt", "tab")
            time.sleep(0.25)

        if click_center and target_win.width > 100 and target_win.height > 100:
            # Click safely inside the editor pane (slightly right of sidebar/line numbers)
            click_x = target_win.left + int(target_win.width * 0.55)
            click_y = target_win.top + int(target_win.height * 0.45)
            pyautogui.click(click_x, click_y)
            time.sleep(0.15)
    else:
        pyautogui.hotkey("alt", "tab")
        time.sleep(0.25)

def _paste_or_type_text(content: str):
    """Reliably pastes text via clipboard, with automatic direct-typing fallback."""
    clipboard_ok = False
    try:
        pyperclip.copy(content)
        time.sleep(0.15)
        if pyperclip.paste() == content:
            clipboard_ok = True
    except Exception:
        clipboard_ok = False

    if clipboard_ok:
        pyautogui.keyDown("ctrl")
        time.sleep(0.05)
        pyautogui.press("v")
        time.sleep(0.05)
        pyautogui.keyUp("ctrl")
    else:
        pyautogui.write(content, interval=0.004)


def _focus_target_editor(click_center: bool = True) -> bool:
    """Finds the visible editor/document window beneath Jarvis and activates it. Returns True if found."""
    editor_keywords = [
        "visual studio code", "notepad", "idle", "pycharm", "sublime",
        "word", "docs", "chrome", "edge", "brave", "firefox", "opera"
    ]
    candidates = [
        w for w in gw.getAllWindows()
        if w.title.strip()
        and w.visible
        and not w.isMinimized
        and "j.a.r.v.i.s." not in w.title.lower()
    ]

    target_win = None
    for win in candidates:
        title_l = win.title.lower()
        if any(k in title_l for k in editor_keywords):
            target_win = win
            break

    if target_win is None and candidates:
        target_win = candidates[0]

    if target_win is None:
        return False

    try:
        target_win.activate()
        time.sleep(0.3)
    except Exception:
        pyautogui.hotkey("alt", "tab")
        time.sleep(0.3)

    # Double-check that Jarvis is NOT the active foreground window
    active = gw.getActiveWindow()
    if active and "j.a.r.v.i.s." in active.title.lower():
        pyautogui.hotkey("alt", "tab")
        time.sleep(0.3)

    if click_center and target_win.width > 100 and target_win.height > 100:
        click_x = target_win.left + int(target_win.width * 0.55)
        click_y = target_win.top + int(target_win.height * 0.45)
        pyautogui.click(click_x, click_y)
        time.sleep(0.15)

    return True


def _apply_text_to_active_editor(mode: str, content: str, on_hide_ui=None, on_show_ui=None, on_log=None):
    """Minimizes Jarvis, activates the underlying editor, and pastes the generated code or text."""
    try:
        if on_hide_ui:
            on_hide_ui()
            # Wait up to 1.5s until Windows confirms the Jarvis window is minimized
            for _ in range(15):
                time.sleep(0.1)
                jarvis_wins = [w for w in gw.getAllWindows() if "j.a.r.v.i.s." in w.title.lower()]
                if not jarvis_wins or jarvis_wins[0].isMinimized:
                    break

        # For write_text, keep existing cursor position (click_center=False); for code/solve, click editor pane
        found_editor = _focus_target_editor(click_center=(mode != "write_text"))
        if not found_editor:
            if on_show_ui:
                on_show_ui()
            speak("Please open a text editor like Notepad or VS Code first so I know where to write.", on_log)
            return

        if mode == "write_text":
            _paste_or_type_text(content)
            time.sleep(0.25)
            if on_show_ui:
                on_show_ui()
            speak("I have written the text into your active editor.", on_log)
            return

        if mode in ("fix_code", "solve_all"):
            pyautogui.keyDown("ctrl")
            pyautogui.press("a")
            pyautogui.keyUp("ctrl")
            time.sleep(0.15)
            _paste_or_type_text(content)
            time.sleep(0.25)
            if on_show_ui:
                on_show_ui()
            if mode == "fix_code":
                speak("I have replaced the code with the corrected version.", on_log)
            else:
                speak("I have solved all the questions and written each answer below its question.", on_log)

        elif mode == "solve_single":
            pyautogui.press("down")
            pyautogui.press("end")
            pyautogui.press("enter")
            pyautogui.press("enter")
            time.sleep(0.15)
            _paste_or_type_text(content)
            time.sleep(0.25)
            if on_show_ui:
                on_show_ui()
            speak("I have written the answer below the question.", on_log)

    except Exception as e:
        if on_show_ui:
            on_show_ui()
        speak(f"Sorry, an error occurred while writing to the editor: {e}", on_log)





def processcommand(
    c: str,
    on_log=None,
    on_shutdown=None,
    on_request_permission=None,
    on_hide_ui=None,
    on_show_ui=None
):
    """Processes voice or typed commands with fuzzy matching, auto-apps, and screen writing."""
    if _is_unintelligible(c):
        speak("Sorry, I can't understand the command.", on_log)
        return

    cmd = _normalize_command(c)
    config = load_config()
    custom_shortcuts = config.get("custom_shortcuts") or {}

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

    # --- 2. SCREEN AUTO-WRITE / CODE FIX / QUESTION SOLVER ---
    editor_mode = _detect_editor_action(cmd)
    if editor_mode:
        if editor_mode in ("fix_code", "solve_all", "solve_single"):
            speak("Let me inspect your screen.", on_log)
            if on_hide_ui:
                on_hide_ui()
                time.sleep(0.45)

        success, payload = generate_editor_payload(editor_mode, c)

        if editor_mode in ("fix_code", "solve_all", "solve_single") and on_show_ui:
            on_show_ui()

        if not success:
            speak(payload, on_log)
            return

        if config.get("allow_auto_write", False):
            _apply_text_to_active_editor(
                editor_mode, payload, on_hide_ui=on_hide_ui, on_show_ui=on_show_ui, on_log=on_log
            )
        else:
            action_descriptions = {
                "fix_code": "overwrite the code in your editor with the fixed version",
                "solve_all": "write the answers below all questions in your editor",
                "solve_single": "write the answer below the question in your editor",
                "write_text": "type the generated text at your cursor after a 5-second countdown"
            }
            desc = action_descriptions[editor_mode]

            if on_request_permission:
                speak(f"Permission required to {desc}. Please confirm on screen.", on_log)

                def _on_approved():
                    threading.Thread(
                        target=_apply_text_to_active_editor,
                        args=(editor_mode, payload),
                        kwargs={"on_hide_ui": on_hide_ui, "on_show_ui": on_show_ui, "on_log": on_log},
                        daemon=True
                    ).start()

                on_request_permission(desc, _on_approved)
            else:
                speak("Auto-write permission is disabled. Enable it in Settings first.", on_log)
        return

    # --- 3. UNIVERSAL OPEN COMMAND ---
    elif cmd == "open" or cmd.startswith("open "):
        target_query = cmd.removeprefix("open").strip()
        if not target_query:
            speak("Please tell me what you would like to open.", on_log)
            return

        target_query = COMMON_ALIASES.get(target_query, target_query)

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

    # --- 4. UNIVERSAL CLOSE COMMAND ---
    elif cmd == "close" or cmd.startswith("close "):
        app_query = cmd.removeprefix("close").strip()
        if not app_query:
            speak("Please tell me which application to close.", on_log)
            return

        app_query = COMMON_ALIASES.get(app_query, app_query)
        all_known = list(DISCOVERED_APPS.keys()) + list(custom_shortcuts.keys()) + list(BUILTIN_WEB_APPS.keys())
        matched_known = _best_match(app_query, all_known, cutoff=0.65)
        closing_app(matched_known or app_query, custom_shortcuts=custom_shortcuts, on_log=on_log)

    # --- 5. PLAY MUSIC ---
    elif cmd == "play" or cmd.startswith("play "):
        song_query = cmd.removeprefix("play").strip()
        if not song_query:
            speak("Please tell me which song to play.", on_log)
            return

        music_dict = config.get("music") or {}
        matched_song = _best_match(song_query, list(music_dict.keys()), cutoff=0.60)
        if matched_song:
            speak(f"Playing {matched_song.title()}", on_log)
            webbrowser.open(music_dict[matched_song])
        else:
            speak(f"The song {song_query} is not in your library. You can add it in Settings.", on_log)

    # --- 6. NEWS BRIEFINGS ---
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

    # --- 7. TIME & DATE ---
    elif "time" in cmd and len(cmd.split()) <= 5:
        current_time = datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}", on_log)

    elif ("date" in cmd or "day" in cmd) and len(cmd.split()) <= 5:
        current_date = datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {current_date}", on_log)

    # --- 8. SCREEN VISION (READ-ONLY EXPLANATION) ---
    elif any(word in cmd for word in ["screen", "what am i looking at", "read this", "explain this", "fix this error"]):
        speak("Let me take a look at your screen.", on_log)
        if on_hide_ui:
            on_hide_ui()
            time.sleep(0.45)
        answer = ask_gemini_with_screen(c)
        if on_show_ui:
            on_show_ui()
        speak(answer, on_log)

    # --- 9. GENERAL CONVERSATION / QUESTIONS ---
    else:
        answer = ask_gemini(c)
        speak(answer, on_log)

def run_voice_loop(
    stop_event: threading.Event,
    on_status=None,
    on_log=None,
    on_shutdown=None,
    on_request_permission=None,
    on_hide_ui=None,
    on_show_ui=None
):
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
                processcommand(
                    command,
                    on_log=on_log,
                    on_shutdown=on_shutdown,
                    on_request_permission=on_request_permission,
                    on_hide_ui=on_hide_ui,
                    on_show_ui=on_show_ui
                )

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
