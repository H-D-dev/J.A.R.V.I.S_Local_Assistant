import io
import re
import time
from google import genai
from google.genai import errors, types
from PIL import Image, ImageGrab
from config_manager import load_config

FAST_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]

_ai_client = None
_current_api_key = ""
_current_assistant_name = ""
chat_session = None

def _build_config(assistant_name: str) -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=(
            f"You are {assistant_name}, a fast desktop voice assistant. "
            "Answer every question clearly in 1 to 2 short, direct sentences. "
            "If asked for a long explanation or essay, answer accordingly. "
            "Do not use asterisks, bullet points, or hashtags because your reply will be spoken aloud."
        ),
        temperature=0.4,
    )

def _get_client():
    """Returns an active Gemini client, automatically refreshing if the API key or assistant name changed."""
    global _ai_client, _current_api_key, _current_assistant_name, chat_session

    cfg = load_config()
    latest_key = cfg.get("Gemini_API", "").strip()
    latest_name = cfg.get("assistant_name", "Jarvis").strip() or "Jarvis"

    if not latest_key:
        return None

    if _ai_client is None or latest_key != _current_api_key:
        _ai_client = genai.Client(
            api_key=latest_key,
            http_options=types.HttpOptions(timeout=12000),
        )
        _current_api_key = latest_key
        chat_session = None

    if latest_name != _current_assistant_name:
        _current_assistant_name = latest_name
        chat_session = None

    return _ai_client

def _start_chat(client, model_name):
    global chat_session
    assistant_name = load_config().get("assistant_name", "Jarvis").strip() or "Jarvis"
    chat_session = client.chats.create(
        model=model_name,
        config=_build_config(assistant_name),
    )

def _capture_fast_screenshot() -> Image.Image:
    """Captures and compresses the screen as a sharp, lightweight JPEG for low-latency vision."""
    raw = ImageGrab.grab().convert("RGB")
    raw.thumbnail((1280, 720))
    buf = io.BytesIO()
    raw.save(buf, format="JPEG", quality=75, optimize=True)
    buf.seek(0)
    return Image.open(buf)

def _strip_code_fences(text: str) -> str:
    """Removes surrounding ```language ... ``` markdown fences while preserving exact indentation."""
    cleaned = text.strip()
    match = re.match(r"^```[a-zA-Z0-9_+-]*\(\r?\n(.*?)\r\)?\n```$", cleaned, flags=re.DOTALL)
    if match:
        return match.group(1)
    if cleaned.startswith("```") and cleaned.endswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 2:
            return "\n".join(lines[1:-1])
    return cleaned

def _format_api_error(err: Exception) -> str:
    msg = str(err)
    if "API_KEY_INVALID" in msg or "401" in msg or "403" in msg:
        return "Your Gemini API key appears invalid. Please check it in Settings."
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        return "Rate limit reached on your API key. Please wait a few seconds and try again."
    return f"Connection error: {msg}"

def ask_gemini(question: str) -> str:
    global chat_session
    client = _get_client()
    if client is None:
        return "Gemini API key is missing. Please add it in Settings first."

    last_error = "Unable to reach Gemini right now."

    for model_name in FAST_MODELS:
        if chat_session is None:
            _start_chat(client, model_name)

        for _attempt in range(2):
            try:
                response = chat_session.send_message(question)
                return response.text.replace("*", "").strip()
            except errors.ServerError as e:
                last_error = _format_api_error(e)
                time.sleep(0.3)
                _start_chat(client, model_name)
            except errors.APIError as e:
                last_error = _format_api_error(e)
                chat_session = None
                break
            except Exception as e:
                last_error = _format_api_error(e)
                chat_session = None
                break

    return last_error

def ask_gemini_with_screen(prompt: str) -> str:
    client = _get_client()
    if client is None:
        return "Gemini API key is missing. Please add it in Settings first."

    assistant_name = load_config().get("assistant_name", "Jarvis").strip() or "Jarvis"

    try:
        screenshot = _capture_fast_screenshot()
    except Exception as e:
        return f"Sorry, I could not capture the screen: {e}"

    last_error = "Unable to analyze the screen right now."

    for model_name in FAST_MODELS:
        for _attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        screenshot,
                        f"You are {assistant_name}, a fast desktop assistant. Look at the screen and answer concisely in 1-2 sentences: {prompt}"
                    ],
                    config=types.GenerateContentConfig(temperature=0.3)
                )
                return response.text.replace("*", "").strip()
            except errors.ServerError as e:
                last_error = _format_api_error(e)
                time.sleep(0.3)
            except Exception as e:
                last_error = _format_api_error(e)
                break

    return last_error

def generate_editor_payload(mode: str, user_prompt: str) -> tuple[bool, str]:
    """Generates exact code or text to paste into the user's active editor."""
    client = _get_client()
    if client is None:
        return False, "Gemini API key is missing. Please add it in Settings first."

    assistant_name = load_config().get("assistant_name", "Jarvis").strip() or "Jarvis"
    last_err = "Unable to generate content right now."

    if mode == "write_text":
        instruction = (
            f"You are {assistant_name} writing directly into the user's open document or email editor. "
            "Output ONLY the exact requested text/email/essay ready to paste at the cursor. "
            "Do NOT include conversational filler or markdown code fences. "
            f"User request: {user_prompt}"
        )
        for model_name in FAST_MODELS:
            for _attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=[instruction],
                        config=types.GenerateContentConfig(temperature=0.4)
                    )
                    return True, _strip_code_fences(response.text)
                except errors.ServerError as e:
                    last_err = _format_api_error(e)
                    time.sleep(0.3)
                except Exception as e:
                    last_err = _format_api_error(e)
                    break
        return False, last_err

    try:
        screenshot = _capture_fast_screenshot()
    except Exception as e:
        return False, f"Could not capture the screen: {e}"

    if mode == "fix_code":
        instruction = (
            "Look at the code editor on screen. If NO code editor is visible, reply ONLY: NO_EDITOR_VISIBLE\n"
            "Otherwise, fix all bugs in the visible code and output ONLY the complete corrected code with proper indentation. "
            "No explanations, no markdown backticks. "
            f"User request: {user_prompt}"
        )
    elif mode == "solve_all":
        instruction = (
            "Look at the text editor/notepad on screen. If NO readable questions are visible, reply ONLY: NO_EDITOR_VISIBLE\n"
            "Otherwise, write ALL visible questions in order, and directly beneath EACH question add a blank line and a concise, accurate 'Answer: ...' followed by a blank line. "
            "Output ONLY the complete text ready to paste. No intro/outro text, no markdown fences. "
            f"User request: {user_prompt}"
        )
    else:
        instruction = (
            "Look at the text editor/notepad on screen. If NO readable question is visible, reply ONLY: NO_EDITOR_VISIBLE\n"
            "Otherwise, write a clear, concise answer for the requested question ready to paste below it. "
            "Output ONLY the answer text without repeating the question or adding filler. "
            f"User request: {user_prompt}"
        )

    for model_name in FAST_MODELS:
        for _attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[screenshot, instruction],
                    config=types.GenerateContentConfig(temperature=0.2)
                )
                result = _strip_code_fences(response.text)
                if "NO_EDITOR_VISIBLE" in result:
                    return False, "I cannot see an open editor or question clearly on your screen. Please show the editor properly and try again."
                return True, result
            except errors.ServerError as e:
                last_err = _format_api_error(e)
                time.sleep(0.3)
            except Exception as e:
                last_err = _format_api_error(e)
                break

    return False, last_err
