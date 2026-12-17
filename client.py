import time
from google import genai
from google.genai import errors, types
from My_API import Gemini_API as ai_API
from PIL import ImageGrab


# Paste your Gemini API key here
API_KEY = "ai_API"

ai_client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(timeout=15000),
)

JARVIS_CONFIG = types.GenerateContentConfig(
    system_instruction=(
        "You are Jarvis, a smart voice assistant. "
        "Answer every question clearly in 2 to 3 short sentences. "
        "If you are told to give a answer to a  long question then answers it accordingly"
        "Do not use asterisks, bullet points, or hashtags because your reply will be spoken aloud."
    ),
)

chat_session = None


def _start_chat(model_name):
    global chat_session
    chat_session = ai_client.chats.create(
        model=model_name,
        config=JARVIS_CONFIG,
    )


def ask_gemini(question: str) -> str:
    global chat_session
    models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]

    for model_name in models:
        if chat_session is None:
            _start_chat(model_name)

        for attempt in range(2):
            try:
                response = chat_session.send_message(question)
                return response.text.replace("*", "").strip()
            except errors.ServerError:
                time.sleep(2 * (attempt + 1))
                _start_chat(model_name)
            except errors.APIError as e:
                print(f"Model {model_name} error: {e.message}")
                chat_session = None
                break
            except Exception as e:
                return f"Sorry, there was a connection error: {e}"

    return "Sorry, the AI servers are busy right now. Please try again."


def ask_gemini_with_screen(prompt: str) -> str:  #For screen awarness
    models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
    
    try:
        screenshot = ImageGrab.grab()
        screenshot.thumbnail((1280, 720))
    except Exception as e:
        return f"Sorry, I could not capture the screen: {e}"

    for model_name in models:
        try:
            response = ai_client.models.generate_content(
                model=model_name,
                contents=[
                    screenshot,
                    f"You are Jarvis, a helpful desktop assistant. Look at the user's screen and answer concisely in 2-3 sentences: {prompt}"
                ]
            )
            return response.text.replace("*", "").strip()
        except Exception as e:
            print(f"Screen model {model_name} error: {e}")

    return "Sorry, the AI servers are busy right now. Please try again."




