<div align="center">

# 🤖 J.A.R.V.I.S. AI
### *Personal Multimodal Voice & Screen-Aware Desktop Assistant*

<kbd>🐍 Python 3.10+</kbd> &nbsp;
<kbd>🧠 Google Gemini AI</kbd> &nbsp;
<kbd>👁️ Screen Vision</kbd> &nbsp;
<kbd>📰 Live NewsAPI</kbd> &nbsp;
<kbd>🪟 Windows Automation</kbd> &nbsp;
<kbd>🔒 Private Repo</kbd>

---

> **Hands-Free PC Control** • **Real-Time Screen Analysis**

</div>

---

## 👋 Welcome to J.A.R.V.I.S.

Hey! Welcome to the private repository for **J.A.R.V.I.S.** — a custom-built Python desktop assistant.

It listens quietly in the background (`en-IN` speech recognition) until you say **"Jarvis"**, then executes Windows commands, reads live India & World news, plays songs from your custom music library, or uses **Google Gemini** to answer questions and **see what is on your screen**.

---

## 📂 Project Structure

```text
Mega Project 1 Jarvis/
├── main.py                     # Core voice loop, wake-word listener & command router
├── client.py                   # Google Gemini AI & multimodal screen-vision logic
├── music_library_template.py   # Template for your song links (Rename to music_library.py!)
├── My_API_template.py          # Template for your secret API keys (Rename to My_API.py!)
├── main_packages_setup.txt     # All required Python libraries for installation
└── README.md                   # Setup & usage guide
```

---

## 🎙️ Voice Command Cheatsheet

Say **"Jarvis"**, wait for *"Yes, how can I help you sir?"* and *"Please speak"*, then say any command below:

| Category | Voice Command | What Jarvis Does |
| :--- | :--- | :--- |
| **👁️ Screen Vision** | *"What am I looking at?"* / *"Explain this"* / *"Fix this error"* / *"Read this"* | Captures your screen and analyzes it with Gemini (`ask_gemini_with_screen`). |
| **🧠 AI Assistant** | *Ask any general question* | Sends your prompt straight to Google Gemini (`ask_gemini`). |
| **📰 Live News** | *"Tell me the news"* | Reads the top 3 **India** headlines and top 3 **World** headlines aloud. |
| **🎵 Music Library** | *"Play `<song name>`"* | Looks up the song in `music_library.py` and opens it in your browser. |
| **🌐 Web & Apps** | *"Open Google"* / *"Open YouTube"* / *"Open WhatsApp"* / *"Open Snipping Tool"* | Launches the requested website or desktop app. |
| **❌ Window Control** | *"Close `<app name>`"* | Closes any open window matching that name (e.g., *"Close Chrome"*). |
| **🕒 Time & Date** | *"What is the time?"* / *"What is today's date?"* | Speaks the current time or full date. |
| **🛑 Exit & Power** | *"Shutdown"* / *"Shutdown PC"* | **"Shutdown"** closes VS Code & exits Jarvis. **"Shutdown PC"** turns off your PC in 5s! |

---

## 🚀 Step-by-Step Setup Guide

### Step 1: Clone & Install Dependencies
Open your terminal in VS Code and run these commands in order:

```bash
# 1. Clone this private repository
git clone <PASTE_REPO_URL_HERE>
cd "Mega Project 1 Jarvis"

# 2. Create and activate a virtual environment (Windows)
python -m venv .venv
.venv\Scripts\activate

# 3. Install all required packages from main_packages_setup.txt
pip install -r main_packages_setup.txt
```

> **💡 Windows Mic Tip:** If `PyAudio` gives an error during installation, run `pip install pipwin` followed by `pipwin install pyaudio`.

---

### Step 2: Get Your Free API Keys 🔑
For security, private API keys are excluded from GitHub. Generate your own free keys in ~2 minutes:

<details>
<summary><b>👉 Click to expand: 1. Get your Google AI Studio (Gemini) API Key</b></summary>
<br>

1. Visit **Google AI Studio** (`google.com`).
2. Sign in with your Google account.
3. Click **"Get API key"** → **"Create API key"** and copy the key.
</details>

<details>
<summary><b>👉 Click to expand: 2. Get your NewsAPI Key</b></summary>
<br>

1. Visit **NewsAPI** (`newsapi.org`).
2. Click **"Get API Key"** and register for a free developer account.
3. Copy your API key from your account dashboard.
</details>

---

### Step 3: Rename Template Files & Add Your Details ⚙️
Before running Jarvis, rename the **two template files** in the project folder so `main.py` and `client.py` can import them:

1. **Configure API Keys:**
   * Rename **`My_API_template.py`** → **`My_API.py`**
   * Open `My_API.py` and paste your keys inside the quotes:
     ```python
     # My_API.py
     GEMINI_API_KEY = "paste_your_google_ai_studio_key_here"
     news_API = "paste_your_newsapi_key_here"
     ```

2. **Configure Your Music Library:**
   * Rename **`music_library_template.py`** → **`music_library.py`**
   * Open `music_library.py` and add your favorite song names (in lowercase) mapped to their YouTube links:
     ```python
     # music_library.py
     music = {
         "rise up": "https://youtube.com...",
     }
     ```

*(Both `My_API.py` and `music_library.py` are ignored by Git so your keys and personal playlist stay private on your PC).*

---

### Step 4: Quick Windows Shortcut Check 🖥️
In `main.py`, a few commands open desktop shortcuts located under `C:\Users\MY PC\...`:
* **YouTube** (`"open youtube"`)
* **WhatsApp** (`"open whatsapp"`)
* **Snipping Tool** (`"open snipping tool"`)

If your Windows username is different from `MY PC`, simply update `MY PC` in `main.py` to your own Windows username (or replace `os.startfile(...)` with `webbrowser.open("https://youtube.com")`).

---

## ▶️ How to Run Jarvis

1. Make sure `(.venv)` is active in your terminal and your microphone/speakers are connected.
2. Run:
   ```bash
   python main.py
   ```
3. Wait until you hear *"Initializing Jarvis"* and see **`Listening....`** in the terminal.
4. Say **"Jarvis"** clearly and give your command!

---

## 🛠️ Troubleshooting

<details>
<summary><b>News command says "Sorry, I could not fetch India news right now"</b></summary>
<br>

- Open `My_API.py` and verify that `news_API` is spelled with exact capitalization and has no extra spaces inside the quotes.
- Make sure your PC is connected to the internet.
</details>

<details>
<summary><b>FileNotFoundError when opening YouTube or WhatsApp</b></summary>
<br>

- Update the `C:\Users\MY PC\...` shortcut path in `main.py` to match your own Windows user folder name.
</details>

<details>
<summary><b>Jarvis isn't detecting the wake word "Jarvis"</b></summary>
<br>

- Check the terminal output (`print(word)`) to see what the microphone picked up.
- Speak clearly within 3 seconds after `Listening....` appears.
</details>

---

<div align="center">

**Built with Python** • *Private Collaborative Edition*
=======
**Built with Python** • *Private  Edition*
>>>>>>> 5f0b8ff39781adffaf9eac4831ee1480524bd512

</div>
