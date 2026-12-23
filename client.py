import re
import time
from google import genai
from google.genai import errors, types
from PIL import ImageGrab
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
            f"You are {assistant_name}, a smart desktop voice assistant. "
            "Answer every question clearly in 2 to 3 short sentences. "
            "If you are told to give an answer to a long question then answer it accordingly. "
            "Do not use asterisks, bullet points, or hashtags because your reply will be spoken aloud."
        ),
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
            http_options=types.HttpOptions(timeout=25000),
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

        for attempt in range(2):
            try:
                response = chat_session.send_message(question)
                return response.text.replace("*", "").strip()
            except errors.ServerError as e:
                last_error = _format_api_error(e)
                time.sleep(1.5 * (attempt + 1))
                _start_chat(client, model_name)
            except errors.APIError as e:
                last_error = _format_api_error(e)
                chat_session = None
                break
            except Exception as e:
                return _format_api_error(e)

    return last_error

def ask_gemini_with_screen(prompt: str) -> str:
    client = _get_client()
    if client is None:
        return "Gemini API key is missing. Please add it in Settings first."

    assistant_name = load_config().get("assistant_name", "Jarvis").strip() or "Jarvis"

    try:
        screenshot = ImageGrab.grab()
        screenshot.thumbnail((1600, 900))
    except Exception as e:
        return f"Sorry, I could not capture the screen: {e}"

    last_error = "Unable to analyze the screen right now."

    for model_name in FAST_MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        screenshot,
                        f"You are {assistant_name}, a helpful desktop assistant. Look at the user's screen and answer concisely in 2-3 sentences: {prompt}"
                    ]
                )
                return response.text.replace("*", "").strip()
            except errors.ServerError as e:
                last_error = _format_api_error(e)
                time.sleep(1.5 * (attempt + 1))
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
            "Do NOT include conversational filler like 'Here is your text:' or markdown code fences. "
            f"User request: {user_prompt}"
        )
        for model_name in FAST_MODELS:
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=[instruction]
                    )
                    return True, _strip_code_fences(response.text)
                except errors.ServerError as e:
                    last_err = _format_api_error(e)
                    time.sleep(1.5 * (attempt + 1))
                except Exception as e:
                    last_err = _format_api_error(e)
                    break
        return False, last_err

    try:
        screenshot = ImageGrab.grab()
        screenshot.thumbnail((1920, 1080))
    except Exception as e:
        return False, f"Could not capture the screen: {e}"

    if mode == "fix_code":
        instruction = (
            "Look carefully at the code editor visible on the user's screen. "
            "If there is NO code or code editor clearly visible on the screen, reply ONLY with: NO_EDITOR_VISIBLE\n"
            "Otherwise, fix all syntax and logic bugs in the visible code so it produces the intended output. "
            "Output ONLY the complete corrected code with proper indentation. "
            "Do NOT include explanations, comments about changes, or markdown backticks. "
            f"User request: {user_prompt}"
        )
    elif mode == "solve_all":
        instruction = (
            "Look carefully at the text editor, notepad, IDLE, or document visible on the user's screen. "
            "If there are NO readable questions or open text editor visible on the screen, reply ONLY with: NO_EDITOR_VISIBLE\n"
            "Otherwise, transcribe ALL the visible questions in their exact original order, and directly beneath EACH question "
            "insert a blank line and write a clear, accurate 'Answer:' for that specific question, followed by a blank line before the next question. "
            "Output ONLY the complete document containing every question followed by its respective answer. "
            "Do NOT include conversational intro/outro text or markdown code fences. "
            f"User request: {user_prompt}"
        )
    else:
        instruction = (
            "Look carefully at the text editor, notepad, IDLE, or document visible on the user's screen. "
            "If there is NO readable question or open text editor visible on the screen, reply ONLY with: NO_EDITOR_VISIBLE\n"
            "Otherwise, find the specific question requested by the user and write a clear, accurate answer ready to be pasted below that question. "
            "Output ONLY the answer text (or code if it is a coding question) without repeating the question or adding conversational filler. "
            f"User request: {user_prompt}"
        )

    for model_name in FAST_MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[screenshot, instruction]
                )
                result = _strip_code_fences(response.text)
                if "NO_EDITOR_VISIBLE" in result:
                    return False, "I cannot see an open editor or question clearly on your screen. Please show the editor properly and try again."
                return True, result
            except errors.ServerError as e:
                last_err = _format_api_error(e)
                time.sleep(1.5 * (attempt + 1))
            except Exception as e:
                last_err = _format_api_error(e)
                break

    return False, last_err
