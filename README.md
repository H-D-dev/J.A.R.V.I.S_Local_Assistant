<div align="center">
  <img src="./banner.svg" width="100%" alt="J.A.R.V.I.S. Local Assistant Banner" />
</div>

<br/>

<div align="center">

### ⚡ One-Click Windows Desktop Assistant • Zero Coding Required • Autonomous Screen Actions

`v3.0.0` &nbsp;|&nbsp; `Windows 10 / 11` &nbsp;|&nbsp; `Arc-Reactor HUD` &nbsp;|&nbsp; `Hands-Free Code & Text Writer`

<br/>

**🧭 Quick Navigation**

[🌌 System Overview](#-system-overview) &nbsp;•&nbsp;
[🚀 Quick Start](#-quick-start-one-click-setup) &nbsp;•&nbsp;
[⚡ Core Capabilities](#-core-capabilities) &nbsp;•&nbsp;
[🔑 Keywords & Triggers](#-smart-keywords-aliases--trigger-logic) &nbsp;•&nbsp;
[🗣️ Command Matrix](#-complete-voice--text-command-matrix) &nbsp;•&nbsp;
[🛠️ Developer Setup](#-developer-architecture--building-from-source)

</div>

<br/>

<div align="center">
  <img src="./divider.svg" width="100%" alt="Scanner Divider" />
</div>

## 🌌 System Overview

> **J.A.R.V.I.S. Local Assistant (`v3.0.0`)** is an intelligent, futuristic desktop voice and system assistant for Windows. Engineered with a **live pulsing Arc-Reactor HUD**, **hands-free screen code-fixing & multi-question solving**, **automatic desktop app indexing**, **fuzzy typo tolerance**, and **live online/offline hardware telemetry**, anyone can run it with a single double-click—**no programming knowledge required**.

<br/>

## 🚀 Quick Start (One-Click Setup)

1. **Launch:**Go to the Releases section on the right-hand side and click **`Jarvis.exe`** under Assets.*(if Windows SmartScreen prompts you, click **More info → Run anyway**)*.
2. **First-Time Activation:** The **Settings** window opens automatically on first launch:
   * Paste your **Gemini API Key** *(Required)* from Google AI Studio (`google.com`).
   * Paste your **NewsAPI Key** *(Optional — leave blank if not needed)* from NewsAPI (`newsapi.org`).
3. **Engage:** Click **Save & Apply**, then click **🎙️ Start Listening** once (Jarvis stays in continuous wake-word listening mode until stopped) or type commands directly in the bottom bar.

> 💡 **Tip:** Open **⚙️ Settings** anytime in the top-right corner to update API keys, grant permanent auto-write permissions, add custom URL/app shortcuts, or build your personal Music Library.

<br/>

<div align="center">
  <img src="./divider.svg" width="100%" alt="Scanner Divider" />
</div>

## ⚡ Core Capabilities

<details open>
<summary><b>Click to Collapse / Expand Autonomous Features</b></summary>
<br/>

| Module | Feature | What It Does |
| :--- | :--- | :--- |
| ✍️ **Autonomous Editor Writer** | Code Fixer, Solver & Typer | Fixes broken code directly inside VS Code/IDLE, solves **all** questions on screen and inserts answers below each one, or types drafted emails/essays straight into your active editor. |
| 🛡️ **Smart Permission Guard** | One-Time or Always-Allow | Asks confirmation before writing to your screen via an interactive **Allow Once / Always Allow (OK) / Cancel** banner (or toggle permanently in **⚙️ Settings → Permissions**). |
| 🔵 **Arc-Reactor HUD** | Live Visual Telemetry | Pulses dynamically across **Standby**, **Listening**, **Active**, and **Thinking** states with color-coded conversation logs. |
| 🩺 **Live Hardware & Net Watcher** | Real-Time Auto-Detection | Checks **Microphone**, **Speakers**, and **Internet** on startup—and automatically notifies you the moment you reconnect online or plug in a headset. |
| 🗂️ **Auto App Discovery** | Zero-Config App Indexing | Automatically scans **100+ Desktop & Start Menu applications** in the background so you can open or close any app immediately. |
| 🧠 **Fuzzy Command Engine** | Typo & Speech Tolerance | Understands misspelled inputs or speech errors (e.g., *"oopen googlee"*, *"clos chrom"*) and politely rejects unintelligible gibberish. |
| ⚡ **Custom Shortcuts & Music** | Built-In Personal Vaults | Map custom voice/text commands to any **URL** or **`.exe` path**, and manage your personal **YouTube Music Library** inside Settings. |

</details>

<br/>

## 🔑 Smart Keywords, Aliases & Trigger Logic

<details>
<summary><b>Click to Expand Wake-Word, Action Verbs & Smart Aliases</b></summary>
<br/>

Jarvis uses a multi-stage keyword and fuzzy-matching engine (`difflib` + regex) so you do not have to memorize rigid syntax:

### 1. Wake-Word Keyword
* **`"Jarvis"`** *(fuzzy-matched at 75% similarity)* — Activates active listening mode from continuous background standby.

### 2. Primary Action Keywords
| Keyword | Function | Typo / Speech Tolerance Examples |
| :--- | :--- | :--- |
| **`open`** | Launches auto-indexed Desktop/Start Menu apps, websites, or Custom Shortcuts | `"oopen"`, `"opn"`, `"opengoogle"` (stuck words auto-split) |
| **`close`** | Closes matching open Windows applications or browser windows | `"clos"`, `"closechrome"` |
| **`play`** | Opens matching song URLs from your saved Music Library | `"pllay"`, `"pla"` |
| **`news`** | Fetches top India & World headlines *(requires optional NewsAPI key)* | `"read the news"`, `"tell me news"` |
| **`time` / `date`** | Speaks current system time or date completely **offline** | `"what is the time"`, `"today's date"` |
| **`shutdown`** | Closes Jarvis cleanly (`"shutdown"`) or powers off Windows (`"shutdown pc"`) | `"shut down"`, `"shtut down"`, `"close jarvis"`, `"exit"` |

### 3. Autonomous Editor & Screen Keywords
| Mode | Trigger Keywords | Behavior |
| :--- | :--- | :--- |
| **Code Overwrite** | `fix the code`, `fix this code`, `debug my code`, `correct the code` | Captures screen, fixes syntax/logic bugs, and replaces editor text via `Ctrl+A` → `Ctrl+V` |
| **Multi-Question Solver** | `solve all questions`, `answer all questions` *(any `solve/answer` + `all/every` + `question`)* | Solves every visible question and inserts each answer below its question |
| **Single-Question Solver** | `solve the first question`, `answer question 2 on screen` | Pastes the answer directly beneath the active question |
| **Cursor Text Writer** | `write it`, `type it`, `paste it`, `draft an email`, `in notepad`, `in vs code` | Generates clean text and pastes directly into your active editor window |
| **Read-Only Vision** | `explain this screen`, `what am I looking at`, `read this`, `fix this error` | Speaks an explanation aloud without modifying any files |

### 4. Built-In Smart Aliases
You can use short nicknames instead of full application names when opening or closing apps:
* **`vscode` / `vs code`** → `Visual Studio Code`
* **`chrome`** → `Google Chrome`
* **`edge`** → `Microsoft Edge`
* **`yt`** → `YouTube`
* **`wa`** → `WhatsApp`

</details>

<br/>

## 🗣️ Complete Voice & Text Command Matrix

<details>
<summary><b>Click to Expand Full Command Examples</b></summary>
<br/>

Say **`"Jarvis"`**, wait for *"Yes, how can I help you sir? Please speak."*, or type any command directly:

| Category | Example Commands | System Action |
| :--- | :--- | :--- |
| **Fix Code in Editor** | *"Fix the code"*, *"Fix this code"*, *"Debug my code"* | Minimizes Jarvis, inspects your open code file, and replaces it with properly indented working code |
| **Solve Screen Questions** | *"Solve all questions"*, *"Solve the first question on screen"* | Reads questions in Notepad/VS Code/IDLE and writes answers neatly beneath each question |
| **Draft & Type at Cursor** | *"Write about the universe in 100 words and type it"*, *"Draft an email..."* | Generates clean text and pastes it straight into your open editor/email window |
| **Read-Only Screen Vision** | *"Explain this screen"*, *"What am I looking at?"*, *"Fix this error"* | Captures your display and explains or troubleshoots aloud without modifying files |
| **Open Apps & Sites** | *"Open Chrome"*, *"Open VS Code"*, *"Open Spotify"*, *"Open [Any App]"* | Launches any auto-indexed Desktop/Start Menu app, built-in site, or Custom Shortcut |
| **Close Open Windows** | *"Close Chrome"*, *"Close vscode"*, *"Close Notepad"*, *"Close [Custom Name]"* | Finds and closes matching open windows (supports aliases like `vscode`, `yt`, `wa`) |
| **Typo-Tolerant Inputs** | *"Oopen googlee"*, *"Clos chrom"*, *"Pllay believer"* | Auto-corrects common typing or speech recognition errors to the closest valid command |
| **Music, Time & News** | *"Play [song]"*, *"What is the time?"*, *"Today's date"*, *"Read the news"* | Plays saved songs, speaks offline time/date, or reads top India & World headlines |
| **Power Controls** | *"Shutdown"*, *"Shutdown PC"* | Closes Jarvis cleanly, or shuts down Windows in 5 seconds |

</details>

<br/>

## 🛠️ Developer Architecture & Building from Source

<details>
<summary><b>Click to Expand File Structure & PyInstaller Build Steps</b></summary>
<br/>

### 1. Project File Structure
```text
Mega Project 1 Jarvis/
├── ui.py                   # CustomTkinter Arc-Reactor HUD, Settings Modal, Permission Banner & Diagnostics
├── main.py                 # Continuous wake-word loop, fuzzy matcher, editor auto-writer & app router
├── client.py               # Multi-model Gemini client, screen vision & raw code/answer generator
├── config_manager.py       # Persistent JSON settings manager & Desktop/Start Menu app scanner
├── jarvis.ico              # Custom multi-resolution Arc-Reactor application icon
├── banner.svg              # Animated gradient HUD header for README
├── divider.svg             # Animated cyan scanner divider for README
├── footer.svg              # Animated HUD footer banner for README
└── main_packages_setup.txt # Python package dependencies
```

### 2. Local Environment Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r main_packages_setup.txt
pip install customtkinter pyautogui pyperclip pyinstaller
python ui.py
```

### 3. Compile Standalone `Jarvis.exe`
```bash
pyinstaller --noconfirm --onefile --windowed --icon="jarvis.ico" --add-data "jarvis.ico;." --collect-all customtkinter --name "Jarvis" ui.py
```
The compiled single-file executable outputs to `dist/Jarvis.exe`.

</details>

<br/>

<div align="center">
  <img src="./footer.svg" width="100%" alt="J.A.R.V.I.S. Footer Banner" />
  <br/><br/>
  <a href="#-system-overview"><b>⬆️ Back to Top</b></a>
</div>
