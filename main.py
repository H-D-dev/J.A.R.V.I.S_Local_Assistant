import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import threading
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import pygetwindow as gw
from client import ask_gemini, ask_gemini_with_screen
from config_manager import load_config

try:
    import pythoncom
except ImportError:
    pythoncom = None

r = sr.Recognizer()
_tts_lock = threading.Lock()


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


def closing_app(app_name: str, on_log=None):
    if not app_name:
        speak("Please tell me which application to close.", on_log)
        return

    closed = False
    for window in gw.getAllWindows():
        if app_name.lower() in window.title.lower():
            window.close()
            closed = True
    if closed:
        speak(f"Closing {app_name}", on_log)
    else:
        speak(f"{app_name} is not open right now", on_log)


def _launch_shortcut_or_web(shortcut_path: str, fallback_url: str):
    """Opens a Windows shortcut if it exists on this PC, otherwise opens the web URL."""
    expanded_path = os.path.expandvars(shortcut_path)
    if os.path.exists(expanded_path):
        os.startfile(expanded_path)
    else:
        webbrowser.open_new_tab(fallback_url)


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
    """Processes a single voice command using live settings from config.json."""
    cmd = c.lower().strip()
    config = load_config()

    if "open google" in cmd or "opengoogle" in cmd:
        webbrowser.open_new_tab("https://google.com")
        speak("Opening Google", on_log)

    elif "open youtube" in cmd or "openyoutube" in cmd:
        _launch_shortcut_or_web(
            r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Chrome Apps\YouTube.lnk",
            "https://youtube.com"
        )
        speak("Opening YouTube", on_log)

    elif cmd.startswith("close"):
        app_name = cmd.removeprefix("close").strip()
        closing_app(app_name, on_log)

    elif "open snipping tool" in cmd:
        snip_path = os.path.expandvars(
            r"%ProgramData%\Microsoft\Windows\Start Menu\Programs\Accessories\Snipping Tool.lnk"
        )
        if os.path.exists(snip_path):
            os.startfile(snip_path)
        else:
            os.system("start ms-screenclip:")
        speak("Opening Snipping Tool", on_log)

    elif cmd.startswith("play"):
        song = cmd.removeprefix("play").strip()
        music_dict = config.get("music", {})
        if song in music_dict:
            speak(f"Playing {song}", on_log)
            webbrowser.open(music_dict[song])
        else:
            speak(f"The song {song} is not in your library. You can add it in Settings.", on_log)

    elif "news" in cmd:
        newsapi = config.get("news_API", "").strip()
        if not newsapi:
            speak("News API key is not set. You can add it anytime in Settings.", on_log)
            return

        base_url = "https://newsapi.org"
        india_endpoint = base_url + "/v2/everything"
        world_endpoint = base_url + "/v2/top-headlines"

        # 1. Major India Headlines
        speak("Here are the major news headlines from India.", on_log)
        try:
            r_india = requests.get(
                india_endpoint,
                params={
                    "q": "India",
                    "sortBy": "publishedAt",
                    "language": "en",
                    "apiKey": newsapi,
                    "pageSize": 3
                },
                timeout=10
            )
            if r_india.status_code == 200:
                for i, article in enumerate(r_india.json().get("articles", []), start=1):
                    title = article.get("title")
                    if title:
                        clean_title = title.rsplit(" - ", 1)[0]
                        speak(f"{i}. {clean_title}", on_log)
            else:
                speak("Sorry, I could not fetch India news right now. Please check your News API key.", on_log)
        except Exception:
            speak("Sorry, there was a network error fetching India news.", on_log)

        # 2. Major World Headlines
        speak("And here are the major news headlines from around the world.", on_log)
        try:
            r_world = requests.get(
                world_endpoint,
                params={
                    "country": "us",
                    "apiKey": newsapi,
                    "pageSize": 3
                },
                timeout=10
            )
            if r_world.status_code == 200:
                for i, article in enumerate(r_world.json().get("articles", []), start=1):
                    title = article.get("title")
                    if title:
                        clean_title = title.rsplit(" - ", 1)[0]
                        speak(f"{i}. {clean_title}", on_log)
            else:
                speak("Sorry, I could not fetch world news right now.", on_log)
        except Exception:
            speak("Sorry, there was a network error fetching world news.", on_log)

    elif "time" in cmd:
        current_time = datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}", on_log)

    elif "date" in cmd or "day" in cmd:
        current_date = datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {current_date}", on_log)

    elif "open whatsapp" in cmd:
        _launch_shortcut_or_web(
            r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Chrome Apps\WhatsApp Web.lnk",
            "https://whatsapp.com"
        )
        speak("Opening WhatsApp", on_log)

    elif any(phrase in cmd for phrase in ["shutdown pc", "shut down pc", "shutdown computer", "shut down computer"]):
        speak("Shutting down your PC in 5 seconds. Goodbye sir.", on_log)
        os.system("shutdown /s /t 5")
        os._exit(0)

    elif "shutdown" in cmd or "shut down" in cmd:
        speak("Thank you sir for using me, have a nice day. System shut down successful.", on_log)
        for window in gw.getAllWindows():
            if "visual studio code" in window.title.lower():
                window.close()
        if on_shutdown:
            on_shutdown()
        else:
            os._exit(0)

    elif any(word in cmd for word in ["screen", "what am i looking at", "read this", "explain this", "fix this error"]):
        speak("Let me take a look at your screen.", on_log)
        answer = ask_gemini_with_screen(c)
        speak(answer, on_log)

    else:
        answer = ask_gemini(c)
        speak(answer, on_log)


def run_voice_loop(stop_event: threading.Event, on_status=None, on_log=None, on_shutdown=None):
    """Background voice loop controlled by the UI Start/Stop button."""
    def set_status(text, color="#94A3B8"):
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
            if word.lower().strip() == "jarvis":
                set_status("Active — Speak your command...", "#22C55E")
                speak("Yes, how can I help you sir?", on_log)
                speak("Please speak", on_log)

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

    set_status("Idle", "#93AFD6")


if __name__ == "__main__":
    dummy_stop = threading.Event()
    try:
        run_voice_loop(dummy_stop)
    except KeyboardInterrupt:
        dummy_stop.set()



















