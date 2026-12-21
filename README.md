<div align="center">
  <img src="./banner.svg" width="100%" alt="J.A.R.V.I.S. Local Assistant Banner" />
</div>

<br/>

## 🌌 System Overview

> **J.A.R.V.I.S. Local Assistant (v3.0.0)** is an intelligent, futuristic desktop voice and system assistant for Windows. Designed with a **live pulsing Arc-Reactor core**, **automatic desktop app indexing**, **fuzzy typo & speech correction**, **live network reconnection alerts**, and an interactive **Settings Modal**, anyone can launch and control it with a single click—**zero programming experience required**.

<br/>

## ⚡ Core Capabilities

| Module | System Feature | Operational Details |
| :--- | :--- | :--- |
| 🔵 **Arc-Reactor HUD** | Live Visual Telemetry | Pulses dynamically across **Standby**, **Listening**, **Active**, and **Thinking** states. |
| 🩺 **Live Diagnostics & Net Watcher** | Auto Hardware & Online Alerts | Scans **Microphone**, **Speakers**, and **Internet** on startup—and notifies you automatically the moment you reconnect online or plug in a mic. |
| 🗂️ **Auto App Discovery** | Zero-Config App Indexing | Automatically scans and registers **100+ Desktop & Start Menu applications** in the background so you can open or close them immediately by voice or text. |
| 🧠 **Fuzzy Command Engine** | Typo & Speech Tolerance | Understands misspelled inputs or slight speech errors (e.g., *"oopen googlee"*, *"clos chrom"*) and politely rejects unintelligible gibberish. |
| ⚡ **Custom Shortcuts Vault** | User-Defined Commands | Map any custom command name to a **Website URL** or **Local `.exe` File Path** inside **⚙️ Settings → Custom Shortcuts**. |
| 🎙️ **Dual Input Console** | Voice + Text Hybrid | Trigger hands-free via **`"Jarvis"`** wake-word, or type commands directly into the bottom console anytime. |
| 👁️ **Screen Vision** | Instant Display Analysis | Captures and explains what is currently on your screen (`"explain this screen"`, `"fix this error"`). |
| 🎵 **Music Vault** | Built-In Song Manager | Add, delete, and launch YouTube songs directly inside **⚙️ Settings → Music Library**. |
| 📰 **Live News Briefings** | Optional Headlines | Reads top **India & World** headlines on command *(NewsAPI key is completely optional)*. |

<br/>

## 🚀 Quick Start (One-Click Setup)

If you have **`Jarvis.exe`**, you do **not** need Python, VS Code, or any terminal commands:

1. **Launch:** Double-click **`Jarvis.exe`** *(if Windows SmartScreen shows a prompt, click **More info → Run anyway**)*.
2. **First-Time Activation:** The **Settings** window opens automatically on first launch:
   * Paste your **Gemini API Key** *(Required)* — get a free key from Google AI Studio (`google.com`).
   * Paste your **NewsAPI Key** *(Optional — leave blank if not needed)* from NewsAPI (`newsapi.org`).
3. **Engage:** Click **Save & Apply**, then click **🎙️ Start Listening** (or type a command in the bottom bar).

> 💡 **Want to update keys, add custom app/URL shortcuts, or add songs later?** Click **⚙️ Settings** in the top-right corner of the HUD anytime—updates apply instantly without restarting!

<br/>

## 🗣️ Voice & Text Command Matrix

Say **`"Jarvis"`**, wait for *"Yes, how can I help you sir? Please speak"*, or type any command directly:

| Category | Example Commands | System Action |
| :--- | :--- | :--- |
| **Universal App Launcher** | *"Open Chrome"*, *"Open Spotify"*, *"Open VS Code"*, *"Open [Any Desktop App]"* | Launches any auto-indexed Desktop/Start Menu app, built-in site, or Custom Shortcut |
| **Universal Window Closer** | *"Close Chrome"*, *"Close Spotify"*, *"Close Notepad"*, *"Close [Custom Shortcut]"* | Finds and closes matching open desktop windows (supports aliases like `vscode`, `yt`, `wa`) |
| **Typo-Tolerant Commands** | *"Oopen googlee"*, *"Clos chrom"*, *"Pllay believer"* | Automatically corrects common typing or speech recognition errors to the closest command |
| **Screen Vision** | *"Explain this screen"*, *"What am I looking at?"*, *"Fix this error"* | Captures your screen and explains or troubleshoots what is visible |
| **Music Vault** | *"Play believer"*, *"Play rise up"* | Opens your saved song URL from **Settings → Music Library** |
| **Time & News** | *"What is the time?"*, *"Today's date"*, *"Read the news"* | Speaks live time/date or fetches top headlines *(when NewsAPI is set)* |
| **General Queries** | *"What is quantum computing?"*, *"Draft a quick email"* | Answers clearly in concise, spoken-friendly sentences |
| **Power Controls** | *"Shutdown"*, *"Shutdown PC"* | Closes Jarvis cleanly, or shuts down Windows in 5 seconds |

<br/>

<details>
<summary><b>🛠️ Developer Architecture & Building from Source (Click to Expand)</b></summary>
<br/>

### 1. Project File Structure
```text
Mega Project 1 Jarvis/
├── ui.py                   # CustomTkinter Arc-Reactor HUD, Settings Modal & Live Diagnostics
├── main.py                 # Wake-word voice loop, fuzzy command matcher & universal app router
├── client.py               # Dynamic Gemini client & multimodal screen-capture module
├── config_manager.py       # Persistent JSON settings manager & Desktop/Start Menu app scanner
├── jarvis.ico              # Custom multi-resolution Arc-Reactor application icon
├── banner.svg              # Animated gradient HUD header for README
└── main_packages_setup.txt # Python package dependencies
