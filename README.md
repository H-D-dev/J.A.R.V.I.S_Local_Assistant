<div align="center">
  <img src="./banner.svg" width="100%" alt="J.A.R.V.I.S. Local Assistant Banner" />
</div>

<br/>

<div align="center">

### ⚡ One-Click Windows Desktop Assistant • Zero Coding Required • Custom Name & Voice

`v3.0.0` &nbsp;|&nbsp; `Windows 10 / 11` &nbsp;|&nbsp; `Arc-Reactor HUD` &nbsp;|&nbsp; `Windows System & App Automation ` &nbsp;|&nbsp; `Autonomous Screen Actions` |&nbsp;`Interactive Desktop UI`

<br/>

**🧭 Quick Navigation**

[🌌 System Overview](#-system-overview) &nbsp;•&nbsp;
[📥 Download & Install](#-download--install-one-click-setup) &nbsp;•&nbsp;
[⚡ Core Capabilities](#-core-capabilities) &nbsp;•&nbsp;
[🔑 Keywords & Triggers](#-smart-keywords-aliases--trigger-logic) &nbsp;•&nbsp;
[🗣️ Command Matrix](#-complete-voice--text-command-matrix) &nbsp;•&nbsp;
[⬇️ Get Jarvis.exe](#-download-jarvisexe)

</div>

<br/>

<div align="center">
  <img src="./divider.svg" width="100%" alt="Scanner Divider" />
</div>

## 🌌 System Overview

> **J.A.R.V.I.S. Local Assistant (`v3.0.0`)** is an intelligent, futuristic desktop voice and system assistant for Windows. Engineered with a **live pulsing Arc-Reactor HUD**, **customizable assistant wake-word name**, **Male & Female voice selection**, **hands-free screen code-fixing & multi-question solving**, **automatic desktop app indexing**, and **flicker-free network & hardware telemetry**, anyone can install and run it with a single double-click—**zero programming knowledge required**.

<br/>

## 📥 Download & Install (One-Click Setup)

### Step 1: Download `Jarvis.exe`
* * Click **[⬇️ Download Jarvis.exe (Latest Release)](https://github.com/H-D-dev/J.A.R.V.I.S_Local_Assistant/releases/download/v3.0.0/Jarvis.exe)** to download the exe file or click **[⬇️ Download Jarvis.zip (Latest Release)](https://github.com/H-D-dev/J.A.R.V.I.S_Local_Assistant/releases/download/v3.0.0/Jarvis.zip)** to download the zip file *(or click **Releases** on the right-hand sidebar of this GitHub page and select **`Jarvis.exe`** or **`Jarvis.zip`**  (according to your  preferences) under **Assets**.

* Save **`Jarvis.exe`** anywhere on your PC (such as your **Desktop** or **Downloads** folder).

### Step 2: Launch & Bypass Windows SmartScreen (First Launch Only)
* Double-click **`Jarvis.exe`**.
* Because this is an independent open release without a paid commercial certificate, Windows Defender SmartScreen may display *"Windows protected your PC"*. Click **`More info`** → **`Run anyway`**.

### Step 3: First-Time Activation (API Keys, Name & Voice)
The **Settings** window opens automatically on your first launch:
1. **Assistant Wake-Word & Display Name:** Keep **`Jarvis`** or rename your assistant anytime (e.g., *Friday*, *Nova*, *Atlas*).
2. **Assistant Voice:** Choose between **Male** or **Female**.
3. **Gemini API Key *(Required)*:** Get a free key from Google AI Studio at **[https://aistudio.google.com/api-keys](https://aistudio.google.com/api-keys)** and paste it into the Gemini API Key box.
4. **NewsAPI Key *(Optional)*:** Leave blank if not needed, or get a free key from **[https://newsapi.org](https://newsapi.org)**.
5. Click **`Save & Apply`**, then click **`🎙️ Start Listening`** once (your assistant stays in continuous wake-word listening mode until stopped) or type commands directly in the bottom bar.

> 💡 **Tip:** Open **⚙️ Settings** anytime in the top-right corner to rename your assistant, switch Male/Female voice, grant permanent auto-write permissions, add custom URL/app shortcuts, or manage your Music Library.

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
| 🎭 **Custom Name & Voice** | Dynamic Identity & TTS | Rename your assistant anytime (updates HUD title, chat labels, and wake-word live) and switch between **Male** and **Female** voices in Settings. |
| ✍️ **Autonomous Editor Writer** | Instant Code Fixer, Solver & Typer | Fixes broken code directly inside VS Code/IDLE, solves **all** questions on screen and pastes answers below each one instantaneously, or writes drafted emails/essays straight into your active editor. |
| 🛡️ **Smart Permission Guard** | One-Time or Always-Allow | Asks confirmation before writing to your screen via an interactive **Allow Once / Always Allow (OK) / Cancel** banner (or toggle permanently in **⚙️ Settings → Permissions**). |
| 🎙️ **Far-Field Voice Engine** | Room-Distance Wake & Speech | Calibrates to ambient room noise on startup and uses multi-candidate speech recognition so you can speak naturally from across your desk. |
| 🔵 **Arc-Reactor HUD** | Zero-Lag Visual Telemetry | Pulses smoothly across **Standby**, **Listening**, **Active**, and **Thinking** states with color-coded conversation logs. |
| 🩺 **Flicker-Free Net & Hardware Watcher** | Smart Debounced Telemetry | Checks **Microphone**, **Speakers**, and **Internet** on startup—and uses multi-endpoint debouncing so distant or fluctuating Wi-Fi stays reliably **Online**. |
| 🗂️ **Auto App Discovery** | Zero-Config App Indexing | Automatically scans **100+ Desktop & Start Menu applications** in the background so you can open or close any app immediately. |
| 🧠 **Fuzzy Command Engine** | Typo & Speech Tolerance | Understands misspelled inputs or speech errors (e.g., *"oopen googlee"*, *"clos chrom"*) and politely rejects unintelligible gibberish. |

</details>

<br/>

## 🔑 Smart Keywords, Aliases & Trigger Logic

<details>
<summary><b>Click to Expand Wake-Word, Action Verbs & Smart Aliases</b></summary>
<br/>

Your assistant uses a multi-stage keyword and fuzzy-matching engine (`difflib` + regex) so you do not have to memorize rigid syntax:

### 1. Customizable Wake-Word Keyword
* **`"Jarvis"`** *(or whatever custom name you set in **⚙️ Settings**)* — Activates active listening mode from continuous background standby.

### 2. Primary Action Keywords
| Keyword | Function | Typo / Speech Tolerance Examples |
| :--- | :--- | :--- |
| **`open`** | Launches auto-indexed Desktop/Start Menu apps, websites, or Custom Shortcuts | `"oopen"`, `"opn"`, `"opengoogle"` (stuck words auto-split) |
| **`close`** | Closes matching open Windows applications or browser windows | `"clos"`, `"closechrome"` |
| **`play`** | Opens matching song URLs from your saved Music Library | `"pllay"`, `"pla"` |
| **`news`** | Fetches top India & World headlines *(requires optional NewsAPI key)* | `"read the news"`, `"tell me news"` |
| **`time` / `date`** | Speaks current system time or date completely **offline** | `"what is the time"`, `"today's date"` |
| **`shutdown`** | Closes the assistant cleanly (`"shutdown"`) or powers off Windows (`"shutdown pc"`) | `"shut down"`, `"close jarvis"`, `"close [custom name]"`, `"exit"` |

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

Say your assistant's wake-word (**`"Jarvis"`** or your custom name), wait for *"Yes, how can I help you sir? Please speak."*, or type any command directly:

| Category | Example Commands | System Action |
| :--- | :--- | :--- |
| **Fix Code in Editor** | *"Fix the code"*, *"Fix this code"*, *"Debug my code"* | Minimizes HUD, inspects your open code file, and replaces it with properly indented working code |
| **Solve Screen Questions** | *"Solve all questions"*, *"Solve the first question on screen"* | Reads questions in Notepad/VS Code/IDLE and writes answers neatly beneath each question |
| **Draft & Type at Cursor** | *"Write about the universe in 100 words and type it"*, *"Draft an email..."* | Generates clean text and pastes it straight into your open editor/email window |
| **Read-Only Screen Vision** | *"Explain this screen"*, *"What am I looking at?"*, *"Fix this error"* | Captures your display and explains or troubleshoots aloud without modifying files |
| **Open Apps & Sites** | *"Open Chrome"*, *"Open VS Code"*, *"Open Spotify"*, *"Open [Any App]"* | Launches any auto-indexed Desktop/Start Menu app, built-in site, or Custom Shortcut |
| **Close Open Windows** | *"Close Chrome"*, *"Close vscode"*, *"Close Notepad"*, *"Close [Custom Name]"* | Finds and closes matching open windows (supports aliases like `vscode`, `yt`, `wa`) |
| **Typo-Tolerant Inputs** | *"Oopen googlee"*, *"Clos chrom"*, *"Pllay believer"* | Auto-corrects common typing or speech recognition errors to the closest valid command |
| **Music, Time & News** | *"Play [song]"*, *"What is the time?"*, *"Today's date"*, *"Read the news"* | Plays saved songs, speaks offline time/date, or reads top India & World headlines |
| **Power Controls** | *"Shutdown"*, *"Shutdown PC"* | Speaks farewell and closes the assistant cleanly, or shuts down Windows in 5 seconds |

</details>

<br/>

<div align="center">
  <img src="./divider.svg" width="100%" alt="Scanner Divider" />
</div>

## ⬇️ Download `Jarvis.exe`

<div align="center">

Ready to launch on Windows 10 & 11 — no Python or dependencies required:

### 👉 [**⬇️ Download Jarvis.exe (v3.0.0 — Windows 64-bit)**](https://github.com/H-D-dev/J.A.R.V.I.S_Local_Assistant/releases/download/v3.0.0/Jarvis.exe)

*(Or browse all versions on the [**Releases Page**](https://github.com/H-D-dev/J.A.R.V.I.S_Local_Assistant/releases))*


<br/>

<img src="./footer.svg" width="100%" alt="J.A.R.V.I.S. Footer Banner" />

<br/>

<a href="#-system-overview"><b>⬆️ Back to Top</b></a>

</div>
