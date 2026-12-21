<!-- FUTURISTIC ANIMATED GRADIENT HEADER BANNER -->
<div align="center">
  <img src="https://vercel.app" width="100%" />
</div>

<!-- ANIMATED TYPING TELEMETRY SUBHEADER -->
<div align="center">
  <a href="https://git.io">
    <img src="https://demolab.com" alt="Typing SVG" />
  </a>
</div>

<br/>

<!-- FUTURISTIC GLOW BADGES -->
<div align="center">
  <img src="https://shields.io" />
  <img src="https://shields.io" />
  <img src="https://shields.io" />
  <img src="https://shields.io" />
</div>

<br/>

<!-- ANIMATED GRADIENT DIVIDER -->
<img src="https://vercel.app" width="100%" />

## 🌌 System Overview

> **J.A.R.V.I.S. Local Assistant** is a futuristic desktop voice and system assistant for Windows. Designed with a **live pulsing Arc-Reactor core**, automatic **hardware & network diagnostics**, and an interactive **Settings Modal**, anyone can launch and control it with a single click—**zero programming experience required**.

<br/>

## ⚡ Core Capabilities

| Module | System Feature | Operational Details |
| :--- | :--- | :--- |
| 🔵 **Arc-Reactor HUD** | Live Visual Telemetry | Pulses dynamically across **Standby**, **Listening**, **Active**, and **Thinking** states. |
| 🩺 **Pre-Flight Diagnostics** | Auto Hardware Scan | Checks **Microphone**, **Speakers**, and **Internet** on startup and lets you continue in manual mode if a mic is unplugged. |
| 🎙️ **Dual Input Console** | Voice + Text Hybrid | Trigger hands-free via **`"Jarvis"`** wake-word, or type commands directly into the bottom console anytime. |
| 👁️ **Screen Vision** | Instant Display Analysis | Captures and explains what is currently on your screen (`"explain this screen"`, `"fix this error"`). |
| 🖥️ **System Automation** | Windows & Web Control | Launches Google, YouTube, WhatsApp, Snipping Tool, closes running apps by voice, or shuts down your PC. |
| 🎵 **Music Vault** | Built-In Song Manager | Add, delete, and launch YouTube songs directly inside **⚙️ Settings → Music Library**. |
| 📰 **Live News Briefings** | Optional Headlines | Reads top **India & World** headlines on command *(NewsAPI key is completely optional)*. |

<br/>

<!-- ANIMATED GRADIENT DIVIDER -->
<img src="https://vercel.app" width="100%" />

## 🚀 Quick Start (One-Click Setup)

If you have **`Jarvis.exe`**, you do **not** need Python, VS Code, or any terminal commands:

1. **Launch:** Double-click **`Jarvis.exe`** *(if Windows SmartScreen shows a prompt, click **More info → Run anyway**)*.
2. **First-Time Activation:** The **Settings** window opens automatically on first launch:
   * Paste your **Gemini API Key** *(Required)* — get a free key from [Google AI Studio](https://google.com).
   * Paste your **NewsAPI Key** *(Optional — leave blank if not needed)* from [NewsAPI.org](https://newsapi.org).
3. **Engage:** Click **Save & Apply**, then click **🎙️ Start Listening** (or type a command in the bottom bar).

> 💡 **Want to update keys or add songs later?** Click **⚙️ Settings** in the top-right corner of the HUD anytime—updates apply instantly without restarting!

<br/>

## 🗣️ Voice & Text Command Matrix

Say **`"Jarvis"`**, wait for *"Yes, how can I help you sir? Please speak"*, or type any command directly:

| Category | Example Commands | System Action |
| :--- | :--- | :--- |
| **General Queries** | *"What is quantum computing?"*, *"Draft a quick email"* | Answers clearly in concise, spoken-friendly sentences |
| **Screen Vision** | *"Explain this screen"*, *"What am I looking at?"*, *"Fix this error"* | Captures your screen and explains or troubleshoots what is visible |
| **Web & Apps** | *"Open Google"*, *"Open YouTube"*, *"Open WhatsApp"*, *"Open Snipping Tool"* | Launches desktop app shortcuts or opens in your default browser |
| **Window Control** | *"Close Chrome"*, *"Close Notepad"*, *"Close Visual Studio Code"* | Finds and closes matching open desktop windows |
| **Music Vault** | *"Play believer"*, *"Play rise up"* | Opens your saved song URL from **Settings → Music Library** |
| **Time & News** | *"What is the time?"*, *"Today's date"*, *"Read the news"* | Speaks live time/date or fetches top headlines *(when NewsAPI is set)* |
| **Power Controls** | *"Shutdown"*, *"Shutdown PC"* | Closes Jarvis cleanly, or shuts down Windows in 5 seconds |

<br/>

<!-- COLLAPSIBLE DEVELOPER SECTION -->
<details>
<summary><b>🛠️ Developer Architecture & Building from Source (Click to Expand)</b></summary>
<br/>

### 1. Project File Structure
```text
Mega Project 1 Jarvis/
├── ui.py                   # CustomTkinter Arc-Reactor HUD, Settings Modal & Hardware Checks
├── main.py                 # Wake-word voice loop, TTS engine & command router
├── client.py               # Dynamic Gemini client & multimodal screen-capture module
├── config_manager.py       # Persistent JSON settings manager (auto-creates config.json)
├── jarvis.ico              # Custom multi-resolution Arc-Reactor application icon
└── main_packages_setup.txt # Python package dependencies
