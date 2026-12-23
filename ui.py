import os
import sys
import socket
import threading
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
import speech_recognition as sr
import pyttsx3
from config_manager import load_config, save_config
from main import run_voice_loop, processcommand, refresh_discovered_apps

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Sleek Dark Palette
BG_DEEP = "#020617"
PANEL_BG = "#0B1120"
CARD_BG = "#0F172A"
CYAN_GLOW = "#38BDF8"
CYAN_BRIGHT = "#00F0FF"
CYAN_BTN = "#0284C7"
EMERALD_GLOW = "#10B981"
AMBER_GLOW = "#F59E0B"
RED_ALERT = "#EF4444"
TEXT_MAIN = "#F1F5F9"
TEXT_SUB = "#94A3B8"

def _format_hud_name(raw_name: str) -> str:
    clean = (raw_name or "Jarvis").strip()
    if len(clean) <= 10 and clean.isalpha():
        return ".".join(clean.upper()) + "."
    return clean.upper()

class JarvisDesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.config_data = load_config()
        current_name = self.config_data.get("assistant_name", "Jarvis")

        self.title(f"{current_name} Local Assistant")
        icon_path = os.path.join(
            getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))),
            "jarvis.ico"
        )
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
                self.after(250, lambda: self.iconbitmap(icon_path))
            except Exception:
                pass

        self.geometry("780x670")
        self.minsize(700, 580)
        self.configure(fg_color=BG_DEEP)

        self.stop_event = threading.Event()
        self.app_closing = threading.Event()
        self.voice_thread = None
        self.is_running = False

        self._pending_permission_callback = None

        # Arc Reactor Animation State
        self.pulse_step = 0
        self.pulse_dir = 1
        self.reactor_color = CYAN_GLOW
        self.core_state = "IDLE"

        # Hardware & Network State
        self.mic_available = True
        self.speaker_available = True
        self.net_available = None
        self._net_fail_streak = 0
        self.user_confirmed_continue = False

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self._animate_reactor()
        self.after(150, self._startup_sequence)

    def _build_ui(self):
        current_name = self.config_data.get("assistant_name", "Jarvis")

        # --- TOP HUD HEADER ---
        header = ctk.CTkFrame(
            self, fg_color=PANEL_BG, corner_radius=16, border_width=1, border_color="#1E293B"
        )
        header.pack(fill="x", padx=22, pady=(18, 12))

        self.reactor_canvas = tk.Canvas(
            header, width=76, height=76, bg=PANEL_BG, highlightthickness=0
        )
        self.reactor_canvas.pack(side="left", padx=(16, 12), pady=12)

        cx, cy = 38, 38
        self._outer_ring = self.reactor_canvas.create_oval(
            cx - 28, cy - 28, cx + 28, cy + 28, outline=CYAN_GLOW, width=2
        )
        self.reactor_canvas.create_oval(
            cx - 21, cy - 21, cx + 21, cy + 21, outline="#1E293B", width=3
        )
        self._inner_core = self.reactor_canvas.create_oval(
            cx - 14, cy - 14, cx + 14, cy + 14, fill=CYAN_GLOW, outline="#FFFFFF", width=1
        )
        self.reactor_canvas.create_oval(
            cx - 5, cy - 5, cx + 5, cy + 5, fill=BG_DEEP, outline=""
        )

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", fill="y", pady=14)

        self.hud_title_label = ctk.CTkLabel(
            title_box,
            text=_format_hud_name(current_name),
            font=("Segoe UI", 26, "bold"),
            text_color=CYAN_BRIGHT
        )
        self.hud_title_label.pack(anchor="w")

        self.subtitle_label = ctk.CTkLabel(
            title_box,
            text="Local Desktop Voice & System Assistant  •  Indexing Apps...",
            font=("Segoe UI", 13),
            text_color=TEXT_SUB
        )
        self.subtitle_label.pack(anchor="w", pady=(2, 0))

        self.settings_btn = ctk.CTkButton(
            header,
            text="⚙️ Settings",
            width=120,
            height=38,
            corner_radius=10,
            font=("Segoe UI", 13, "bold"),
            fg_color=CARD_BG,
            hover_color="#1E293B",
            border_width=1,
            border_color=CYAN_GLOW,
            text_color=CYAN_GLOW,
            command=self.open_settings
        )
        self.settings_btn.pack(side="right", padx=18)

        # --- TELEMETRY & LIVE STATUS BAR ---
        telemetry_bar = ctk.CTkFrame(
            self, fg_color=CARD_BG, corner_radius=12, border_width=1, border_color="#1E293B"
        )
        telemetry_bar.pack(fill="x", padx=22, pady=(0, 10))

        self.status_dot = ctk.CTkLabel(
            telemetry_bar, text="●", font=("Segoe UI", 16), text_color=CYAN_GLOW
        )
        self.status_dot.pack(side="left", padx=(16, 8), pady=10)

        self.status_label = ctk.CTkLabel(
            telemetry_bar,
            text="Ready to start",
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT_MAIN
        )
        self.status_label.pack(side="left", pady=10)

        hw_frame = ctk.CTkFrame(telemetry_bar, fg_color="transparent")
        hw_frame.pack(side="right", padx=16)

        self.mic_badge = ctk.CTkLabel(
            hw_frame, text="Mic: Checking...", font=("Segoe UI", 12, "bold"), text_color=TEXT_SUB
        )
        self.mic_badge.pack(side="left", padx=8)

        self.audio_badge = ctk.CTkLabel(
            hw_frame, text="Audio: Checking...", font=("Segoe UI", 12, "bold"), text_color=TEXT_SUB
        )
        self.audio_badge.pack(side="left", padx=8)

        self.net_badge = ctk.CTkLabel(
            hw_frame, text="Net: Checking...", font=("Segoe UI", 12, "bold"), text_color=TEXT_SUB
        )
        self.net_badge.pack(side="left", padx=8)

        # --- HARDWARE WARNING BANNER ---
        self.warning_banner = ctk.CTkFrame(
            self, fg_color="#2A1215", corner_radius=12, border_width=1, border_color=RED_ALERT
        )

        self.warning_label = ctk.CTkLabel(
            self.warning_banner,
            text="⚠️ Essential device missing. Continue anyway?",
            font=("Segoe UI", 13, "bold"),
            text_color="#FCA5A5"
        )
        self.warning_label.pack(side="left", padx=16, pady=10)

        ctk.CTkButton(
            self.warning_banner,
            text="Exit",
            width=70,
            height=30,
            corner_radius=8,
            fg_color=RED_ALERT,
            hover_color="#B91C1C",
            font=("Segoe UI", 12, "bold"),
            command=self.on_close
        ).pack(side="right", padx=(6, 14), pady=8)

        ctk.CTkButton(
            self.warning_banner,
            text="Continue Anyway",
            width=130,
            height=30,
            corner_radius=8,
            fg_color="#1E293B",
            hover_color="#334155",
            border_width=1,
            border_color="#FCA5A5",
            font=("Segoe UI", 12, "bold"),
            command=self._acknowledge_warning
        ).pack(side="right", padx=4, pady=8)

        # --- AUTO-WRITE PERMISSION BANNER ---
        self.perm_banner = ctk.CTkFrame(
            self, fg_color="#0C2233", corner_radius=12, border_width=1, border_color=CYAN_BRIGHT
        )

        self.perm_label = ctk.CTkLabel(
            self.perm_banner,
            text="✍️ Allow assistant to write/overwrite text in your editor?",
            font=("Segoe UI", 13, "bold"),
            text_color="#E0F2FE"
        )
        self.perm_label.pack(side="left", padx=14, pady=10)

        ctk.CTkButton(
            self.perm_banner,
            text="Cancel",
            width=68,
            height=30,
            corner_radius=8,
            fg_color="#334155",
            hover_color="#475569",
            font=("Segoe UI", 12, "bold"),
            command=self._deny_permission
        ).pack(side="right", padx=(4, 12), pady=8)

        ctk.CTkButton(
            self.perm_banner,
            text="Always Allow (OK)",
            width=135,
            height=30,
            corner_radius=8,
            fg_color=EMERALD_GLOW,
            hover_color="#059669",
            text_color="#020617",
            font=("Segoe UI", 12, "bold"),
            command=lambda: self._grant_permission(always=True)
        ).pack(side="right", padx=4, pady=8)

        ctk.CTkButton(
            self.perm_banner,
            text="Allow Once",
            width=95,
            height=30,
            corner_radius=8,
            fg_color=CYAN_BTN,
            hover_color="#0369A1",
            font=("Segoe UI", 12, "bold"),
            command=lambda: self._grant_permission(always=False)
        ).pack(side="right", padx=4, pady=8)

        # --- CONVERSATION LOG ---
        self.chat_box = ctk.CTkTextbox(
            self,
            font=("Segoe UI", 14),
            fg_color=PANEL_BG,
            text_color=TEXT_MAIN,
            border_width=1,
            border_color="#1E293B",
            corner_radius=14,
            padx=14,
            pady=12,
            wrap="word"
        )
        self.chat_box.pack(fill="both", expand=True, padx=22, pady=8)

        self.chat_box._textbox.tag_config("assistant_tag", foreground=CYAN_BRIGHT, font=("Segoe UI", 14, "bold"))
        self.chat_box._textbox.tag_config("user_tag", foreground=EMERALD_GLOW, font=("Segoe UI", 14, "bold"))
        self.chat_box._textbox.tag_config("system_tag", foreground=TEXT_SUB, font=("Segoe UI", 13, "bold"))
        self.chat_box._textbox.tag_config("online_tag", foreground=EMERALD_GLOW, font=("Segoe UI", 13, "bold"))
        self.chat_box._textbox.tag_config("alert_tag", foreground="#FCA5A5", font=("Segoe UI", 13, "bold"))
        self.chat_box.configure(state="disabled")

        # --- COMMAND INPUT CONSOLE ---
        input_row = ctk.CTkFrame(self, fg_color="transparent")
        input_row.pack(fill="x", padx=22, pady=(4, 10))

        self.cmd_entry = ctk.CTkEntry(
            input_row,
            placeholder_text="Type a command (e.g., 'fix the code', 'solve all questions', 'write an email...')...",
            height=42,
            corner_radius=10,
            fg_color=CARD_BG,
            border_color="#1E293B",
            font=("Segoe UI", 14)
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.cmd_entry.bind("<Return>", lambda _event: self.send_text_command())

        self.send_btn = ctk.CTkButton(
            input_row,
            text="Send",
            width=95,
            height=42,
            corner_radius=10,
            font=("Segoe UI", 14, "bold"),
            fg_color="#1E293B",
            hover_color="#334155",
            border_width=1,
            border_color=CYAN_GLOW,
            text_color=CYAN_GLOW,
            command=self.send_text_command
        )
        self.send_btn.pack(side="right")

        # --- BOTTOM ACTION BAR ---
        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.pack(fill="x", padx=22, pady=(2, 20))

        self.toggle_btn = ctk.CTkButton(
            controls,
            text="🎙️ Start Listening",
            height=46,
            corner_radius=12,
            font=("Segoe UI", 15, "bold"),
            fg_color=CYAN_BTN,
            hover_color="#0369A1",
            text_color="#FFFFFF",
            command=self.toggle_listening
        )
        self.toggle_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.clear_btn = ctk.CTkButton(
            controls,
            text="Clear Log",
            width=110,
            height=46,
            corner_radius=12,
            font=("Segoe UI", 13, "bold"),
            fg_color=CARD_BG,
            hover_color="#1E293B",
            border_width=1,
            border_color="#334155",
            text_color=TEXT_SUB,
            command=self.clear_chat
        )
        self.clear_btn.pack(side="right")

    def _hide_ui_for_editor(self):
        if self.app_closing.is_set():
            return
        self.after(0, self.iconify)

    def _show_ui_after_editor(self):
        if self.app_closing.is_set():
            return

        def _restore():
            if self.winfo_exists():
                self.deiconify()
                self.lift()

        self.after(0, _restore)

    def request_auto_write_permission(self, action_desc: str, callback):
        if self.app_closing.is_set():
            return

        def _show_banner():
            a_name = load_config().get("assistant_name", "Jarvis")
            self._pending_permission_callback = callback
            self.perm_label.configure(text=f"✍️ Allow {a_name} to {action_desc}?")
            self.perm_banner.pack(fill="x", padx=22, pady=(0, 8), before=self.chat_box)

        self.after(0, _show_banner)

    def _grant_permission(self, always: bool = False):
        self.perm_banner.pack_forget()
        if always:
            cfg = load_config()
            self.config_data = save_config(
                cfg.get("Gemini_API", ""),
                cfg.get("news_API", ""),
                cfg.get("music") or {},
                cfg.get("custom_shortcuts") or {},
                allow_auto_write=True,
                assistant_name=cfg.get("assistant_name", "Jarvis"),
                voice_gender=cfg.get("voice_gender", "Male")
            )
            self.log_message("System", "Permanent auto-write permission enabled (can be changed anytime in Settings).")

        cb = self._pending_permission_callback
        self._pending_permission_callback = None
        if cb:
            cb()

    def _deny_permission(self):
        self.perm_banner.pack_forget()
        self._pending_permission_callback = None
        self.log_message("System", "Editor write action cancelled.")

    def _animate_reactor(self):
        if self.app_closing.is_set():
            return

        cx, cy = 38, 38
        speed = 2 if self.core_state in ("LISTENING", "ACTIVE", "THINKING") else 1
        self.pulse_step += self.pulse_dir * speed
        if self.pulse_step >= 16:
            self.pulse_dir = -1
        elif self.pulse_step <= 0:
            self.pulse_dir = 1

        outer_r = 28 + (self.pulse_step * 0.35)
        inner_r = 14 + (self.pulse_step * 0.25)

        self.reactor_canvas.coords(self._outer_ring, cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r)
        self.reactor_canvas.itemconfig(self._outer_ring, outline=self.reactor_color)
        self.reactor_canvas.coords(self._inner_core, cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r)
        self.reactor_canvas.itemconfig(self._inner_core, fill=self.reactor_color)

        self.after(60, self._animate_reactor)

    def _check_internet(self) -> bool:
        endpoints = [("8.8.8.8", 53), ("1.1.1.1", 53), ("208.67.222.222", 53)]
        for host, port in endpoints:
            try:
                sock = socket.create_connection((host, port), timeout=3.0)
                sock.close()
                return True
            except OSError:
                continue
        return False

    def _check_microphone(self) -> bool:
        try:
            mics = sr.Microphone.list_microphone_names()
            if mics:
                with sr.Microphone() as _:
                    return True
        except Exception:
            pass
        return False

    def _check_speakers(self) -> bool:
        try:
            engine = pyttsx3.init()
            engine.stop()
            return True
        except Exception:
            return False

    def _startup_sequence(self):
        self.log_message("System", "Indexing desktop applications & checking hardware...")
        threading.Thread(target=self._run_system_diagnostics, daemon=True).start()

    def _run_system_diagnostics(self):
        apps = refresh_discovered_apps()
        mic_ok = self._check_microphone()
        speaker_ok = self._check_speakers()
        net_ok = self._check_internet()

        self.mic_available = mic_ok
        self.speaker_available = speaker_ok
        self.net_available = net_ok
        self._net_fail_streak = 0 if net_ok else 3

        def _apply_results():
            self.subtitle_label.configure(
                text=f"Local Desktop Voice & System Assistant  •  {len(apps)} Apps Indexed"
            )
            self.mic_badge.configure(
                text="Mic: Online" if mic_ok else "Mic: Missing",
                text_color=EMERALD_GLOW if mic_ok else RED_ALERT
            )
            self.audio_badge.configure(
                text="Audio: Online" if speaker_ok else "Audio: Missing",
                text_color=EMERALD_GLOW if speaker_ok else RED_ALERT
            )
            self.net_badge.configure(
                text="Net: Online" if net_ok else "Net: Offline",
                text_color=EMERALD_GLOW if net_ok else RED_ALERT
            )

            missing_items = []
            if not mic_ok:
                missing_items.append("Microphone (Audio Input)")
            if not speaker_ok:
                missing_items.append("Speakers / Headphones (Audio Output)")
            if not net_ok:
                missing_items.append("Internet Connection")

            if missing_items:
                missing_text = ", ".join(missing_items)
                self.log_message(
                    "System Alert",
                    f"These essential devices are not connected: {missing_text}.\n"
                    f"Would you like to continue anyway or exit?"
                )
                self.warning_label.configure(
                    text=f"⚠️ Missing: {missing_text} — Continue anyway?"
                )
                self.warning_banner.pack(fill="x", padx=22, pady=(0, 8), before=self.chat_box)
            else:
                self.log_message(
                    "System",
                    f"Indexed {len(apps)} apps. All devices are online—click 'Start Listening' or type below."
                )

            if not self.config_data.get("Gemini_API"):
                self.open_settings(first_run=True)

            threading.Thread(target=self._monitor_system_loop, daemon=True).start()

        self.after(0, _apply_results)

    def _monitor_system_loop(self):
        while not self.app_closing.is_set():
            self.app_closing.wait(5.0)
            if self.app_closing.is_set():
                break

            probe_ok = self._check_internet()
            if probe_ok:
                self._net_fail_streak = 0
                if self.net_available is False:
                    self.net_available = True

                    def _on_online():
                        self.net_badge.configure(text="Net: Online", text_color=EMERALD_GLOW)
                        self.log_message(
                            "Network Status",
                            "You are now connected to the internet (Online)! All voice and cloud features are active."
                        )
                        if self.mic_available and self.speaker_available:
                            self.warning_banner.pack_forget()

                    self.after(0, _on_online)
            else:
                self._net_fail_streak += 1
                if self._net_fail_streak >= 3 and self.net_available is True:
                    self.net_available = False

                    def _on_offline():
                        self.net_badge.configure(text="Net: Offline", text_color=RED_ALERT)
                        self.log_message(
                            "System Alert",
                            "Internet connection lost (Offline). Local commands (time, date, open/close apps) still work."
                        )

                    self.after(0, _on_offline)

            if not self.mic_available:
                if self._check_microphone():
                    self.mic_available = True

                    def _on_mic_connected():
                        self.mic_badge.configure(text="Mic: Online", text_color=EMERALD_GLOW)
                        self.log_message("Network Status", "Microphone detected and online! Voice listening is now ready.")
                        if self.speaker_available and self.net_available:
                            self.warning_banner.pack_forget()

                    self.after(0, _on_mic_connected)

    def _acknowledge_warning(self):
        self.user_confirmed_continue = True
        self.warning_banner.pack_forget()
        self.log_message("System", "Continuing with available features.")
    def log_message(self, sender: str, message: str):
        if self.app_closing.is_set():
            return

        def _append():
            if not self.winfo_exists():
                return
            self.chat_box.configure(state="normal")
            lower_sender = sender.lower()
            if lower_sender == "you":
                tag = "user_tag"
            elif "network" in lower_sender:
                tag = "online_tag"
            elif "alert" in lower_sender:
                tag = "alert_tag"
            elif lower_sender == "system":
                tag = "system_tag"
            else:
                tag = "assistant_tag"

            self.chat_box._textbox.insert("end", f"{sender}: ", tag)
            self.chat_box._textbox.insert("end", f"{message}\n\n")
            self.chat_box.see("end")
            self.chat_box.configure(state="disabled")

        self.after(0, _append)

    def update_status(self, text: str, color: str = CYAN_GLOW):
        if self.app_closing.is_set():
            return

        def _update():
            if not self.winfo_exists():
                return
            self.status_label.configure(text=text)
            self.status_dot.configure(text_color=color)
            self.reactor_color = color
            if "Listening" in text:
                self.core_state = "LISTENING"
            elif "Active" in text:
                self.core_state = "ACTIVE"
            elif "Thinking" in text:
                self.core_state = "THINKING"
            else:
                self.core_state = "IDLE"

        self.after(0, _update)

    def clear_chat(self):
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")

    def toggle_listening(self):
        self.config_data = load_config()
        if not self.config_data.get("Gemini_API"):
            self.log_message("System", "Please enter your API Key in Settings first.")
            self.open_settings(first_run=True)
            return

        if not self.mic_available and not self.user_confirmed_continue:
            self.log_message(
                "System Alert",
                "No microphone detected! Connect a microphone or click 'Continue Anyway' above to use typed commands."
            )
            return

        if not self.mic_available:
            self.log_message(
                "System",
                "Voice listening needs a microphone. You can still type commands in the box below."
            )
            return

        if not self.is_running:
            self.is_running = True
            self.stop_event.clear()
            self.toggle_btn.configure(
                text="⏹️ Stop Listening",
                fg_color=RED_ALERT,
                hover_color="#B91C1C"
            )
            self.voice_thread = threading.Thread(
                target=run_voice_loop,
                args=(
                    self.stop_event,
                    self.update_status,
                    self.log_message,
                    self.on_close,
                    self.request_auto_write_permission,
                    self._hide_ui_for_editor,
                    self._show_ui_after_editor
                ),
                daemon=True
            )
            self.voice_thread.start()
        else:
            self.is_running = False
            self.stop_event.set()
            self.toggle_btn.configure(
                text="🎙️ Start Listening",
                fg_color=CYAN_BTN,
                hover_color="#0369A1"
            )
            self.update_status("Stopping listener...", AMBER_GLOW)
            self.log_message("System", "Voice listener paused.")

    def send_text_command(self):
        text = self.cmd_entry.get().strip()
        if not text:
            return

        self.cmd_entry.delete(0, "end")
        self.log_message("You", text)

        def _worker():
            self.update_status("Thinking...", AMBER_GLOW)
            processcommand(
                text,
                on_log=self.log_message,
                on_shutdown=self.on_close,
                on_request_permission=self.request_auto_write_permission,
                on_hide_ui=self._hide_ui_for_editor,
                on_show_ui=self._show_ui_after_editor
            )
            wake_name = load_config().get("assistant_name", "Jarvis")
            if self.is_running:
                self.update_status(f"Listening for '{wake_name}'...", CYAN_BRIGHT)
            else:
                self.update_status("Ready to start", CYAN_GLOW)

        threading.Thread(target=_worker, daemon=True).start()

    def open_settings(self, first_run: bool = False):
        self.config_data = load_config()
        current_name = self.config_data.get("assistant_name", "Jarvis")
        current_voice = self.config_data.get("voice_gender", "Male")

        win = ctk.CTkToplevel(self)
        win.title(f"{current_name} Settings")
        win.geometry("560x575")
        win.resizable(False, False)
        win.configure(fg_color=BG_DEEP)
        win.transient(self)
        win.grab_set()

        tabview = ctk.CTkTabview(win, width=520, height=470, fg_color=PANEL_BG)
        tabview.pack(padx=20, pady=(15, 10))

        api_tab = tabview.add("General & Keys")
        perm_tab = tabview.add("Permissions")
        shortcuts_tab = tabview.add("Custom Shortcuts")
        music_tab = tabview.add("Music Library")

        # === TAB 1: GENERAL & API KEYS ===
        if first_run:
            ctk.CTkLabel(
                api_tab,
                text="Welcome! Customize your assistant and paste your Gemini API key below.",
                font=("Segoe UI", 12, "bold"),
                text_color=CYAN_GLOW
            ).pack(pady=(4, 6), anchor="w", padx=10)

        ctk.CTkLabel(
            api_tab,
            text="Assistant Wake-Word & Display Name:",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(6, 4), anchor="w", padx=10)

        name_entry = ctk.CTkEntry(
            api_tab,
            width=480,
            height=36,
            placeholder_text="e.g., Jarvis, Friday, Nova, Atlas..."
        )
        name_entry.insert(0, current_name)
        name_entry.pack(padx=10)

        ctk.CTkLabel(
            api_tab,
            text="Assistant Voice:",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(10, 4), anchor="w", padx=10)

        voice_selector = ctk.CTkSegmentedButton(
            api_tab,
            values=["Male", "Female"],
            width=240,
            height=34,
            font=("Segoe UI", 13, "bold")
        )
        voice_selector.set(current_voice if current_voice in ("Male", "Female") else "Male")
        voice_selector.pack(anchor="w", padx=10)

        ctk.CTkLabel(
            api_tab,
            text="Gemini API Key (Required):",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(12, 4), anchor="w", padx=10)

        gemini_entry = ctk.CTkEntry(
            api_tab,
            width=480,
            height=36,
            show="*",
            placeholder_text="Paste your Google Studio Gemini API Key..."
        )
        gemini_entry.insert(0, self.config_data.get("Gemini_API", ""))
        gemini_entry.pack(padx=10)

        ctk.CTkLabel(
            api_tab,
            text="NewsAPI Key (Optional — leave empty if not needed):",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(12, 4), anchor="w", padx=10)

        news_entry = ctk.CTkEntry(
            api_tab,
            width=480,
            height=36,
            show="*",
            placeholder_text="Optional: Paste NewsAPI.org key here..."
        )
        news_entry.insert(0, self.config_data.get("news_API", ""))
        news_entry.pack(padx=10)

        show_var = ctk.BooleanVar(value=False)

        def toggle_key_visibility():
            mask = "" if show_var.get() else "*"
            gemini_entry.configure(show=mask)
            news_entry.configure(show=mask)

        ctk.CTkCheckBox(
            api_tab,
            text="Show API keys",
            variable=show_var,
            command=toggle_key_visibility,
            font=("Segoe UI", 13)
        ).pack(pady=(10, 4), anchor="w", padx=10)

        status_msg = ctk.CTkLabel(api_tab, text="", font=("Segoe UI", 12), text_color=RED_ALERT)
        status_msg.pack(pady=2)

        # === TAB 2: PERMISSIONS ===
        ctk.CTkLabel(
            perm_tab,
            text="Editor Auto-Write & Code Overwrite Permissions",
            font=("Segoe UI", 14, "bold"),
            text_color=CYAN_GLOW
        ).pack(anchor="w", padx=12, pady=(12, 6))

        ctk.CTkLabel(
            perm_tab,
            text=(
                "When enabled, your assistant can automatically replace broken code, write\n"
                "answers below questions on screen, and type drafted text into open editors\n"
                "without asking for confirmation every time."
            ),
            font=("Segoe UI", 12),
            text_color=TEXT_SUB,
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 14))

        auto_write_var = ctk.BooleanVar(value=bool(self.config_data.get("allow_auto_write", False)))

        ctk.CTkCheckBox(
            perm_tab,
            text="Always allow assistant to write & overwrite text/code in active editors",
            variable=auto_write_var,
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT_MAIN
        ).pack(anchor="w", padx=12, pady=8)

        # === TAB 3: CUSTOM SHORTCUTS ===
        working_shortcuts = dict(self.config_data.get("custom_shortcuts") or {})

        ctk.CTkLabel(
            shortcuts_tab,
            text="Add a command name + Website URL or App File Path (say 'open [name]' or 'close [name]'):",
            font=("Segoe UI", 12),
            text_color=TEXT_SUB
        ).pack(anchor="w", padx=8, pady=(4, 6))

        sc_row = ctk.CTkFrame(shortcuts_tab, fg_color="transparent")
        sc_row.pack(fill="x", padx=8, pady=(0, 8))

        sc_name_entry = ctk.CTkEntry(sc_row, width=130, height=34, placeholder_text="Command name")
        sc_name_entry.pack(side="left", padx=(0, 5))

        sc_target_entry = ctk.CTkEntry(sc_row, width=225, height=34, placeholder_text="https://... or C:\\Path\\app.exe")
        sc_target_entry.pack(side="left", padx=(0, 5))

        def browse_app_file():
            file_path = filedialog.askopenfilename(
                parent=win,
                title="Select Application or Shortcut",
                filetypes=[("Applications & Shortcuts", "*.exe;*.lnk;*.bat;*.url"), ("All Files", "*.*")]
            )
            if file_path:
                sc_target_entry.delete(0, "end")
                sc_target_entry.insert(0, file_path)
                if not sc_name_entry.get().strip():
                    auto_name = os.path.splitext(os.path.basename(file_path))[0].lower()
                    sc_name_entry.insert(0, auto_name)

        ctk.CTkButton(
            sc_row, text="Browse", width=65, height=34, fg_color="#1E293B", hover_color="#334155",
            command=browse_app_file
        ).pack(side="left", padx=(0, 5))

        sc_scroll = ctk.CTkScrollableFrame(shortcuts_tab, height=295, fg_color=CARD_BG)
        sc_scroll.pack(fill="both", expand=True, padx=8, pady=4)

        def refresh_shortcut_list():
            for widget in sc_scroll.winfo_children():
                widget.destroy()

            if not working_shortcuts:
                ctk.CTkLabel(
                    sc_scroll,
                    text="No custom shortcuts yet. Add any URL or .exe path above!",
                    text_color=TEXT_SUB
                ).pack(pady=20)
                return

            for cmd_name, target_path in list(working_shortcuts.items()):
                row = ctk.CTkFrame(sc_scroll, fg_color="#1E293B", corner_radius=8)
                row.pack(fill="x", pady=3, padx=2)

                short_target = target_path if len(target_path) <= 34 else "..." + target_path[-31:]
                ctk.CTkLabel(
                    row,
                    text=f"⚡ {cmd_name}  →  {short_target}",
                    font=("Segoe UI", 12, "bold"),
                    anchor="w"
                ).pack(side="left", padx=10, pady=6)

                def remove_shortcut(key_to_remove=cmd_name):
                    working_shortcuts.pop(key_to_remove, None)
                    refresh_shortcut_list()

                ctk.CTkButton(
                    row,
                    text="✕",
                    width=28,
                    height=26,
                    fg_color=RED_ALERT,
                    hover_color="#B91C1C",
                    command=remove_shortcut
                ).pack(side="right", padx=6, pady=4)

        def add_shortcut():
            c_name = sc_name_entry.get().lower().strip()
            c_target = sc_target_entry.get().strip().strip('"')
            if not c_name or not c_target:
                return
            working_shortcuts[c_name] = c_target
            sc_name_entry.delete(0, "end")
            sc_target_entry.delete(0, "end")
            refresh_shortcut_list()

        ctk.CTkButton(sc_row, text="Add", width=55, height=34, command=add_shortcut).pack(side="right")
        refresh_shortcut_list()

        # === TAB 4: MUSIC LIBRARY ===
        working_music = dict(self.config_data.get("music") or {})

        add_row = ctk.CTkFrame(music_tab, fg_color="transparent")
        add_row.pack(fill="x", padx=8, pady=(6, 8))

        song_name_entry = ctk.CTkEntry(add_row, width=160, height=34, placeholder_text="Song name")
        song_name_entry.pack(side="left", padx=(0, 6))

        song_url_entry = ctk.CTkEntry(add_row, width=245, height=34, placeholder_text="YouTube URL")
        song_url_entry.pack(side="left", padx=(0, 6))

        songs_scroll = ctk.CTkScrollableFrame(music_tab, height=315, fg_color=CARD_BG)
        songs_scroll.pack(fill="both", expand=True, padx=8, pady=4)

        def refresh_song_list():
            for widget in songs_scroll.winfo_children():
                widget.destroy()

            if not working_music:
                ctk.CTkLabel(songs_scroll, text="No songs added yet.", text_color=TEXT_SUB).pack(pady=20)
                return

            for name, url in list(working_music.items()):
                row = ctk.CTkFrame(songs_scroll, fg_color="#1E293B", corner_radius=8)
                row.pack(fill="x", pady=3, padx=2)

                ctk.CTkLabel(
                    row,
                    text=f"🎵 {name}",
                    font=("Segoe UI", 13, "bold"),
                    anchor="w"
                ).pack(side="left", padx=12, pady=6)

                def remove_song(song_key=name):
                    working_music.pop(song_key, None)
                    refresh_song_list()

                ctk.CTkButton(
                    row,
                    text="✕",
                    width=28,
                    height=26,
                    fg_color=RED_ALERT,
                    hover_color="#B91C1C",
                    command=remove_song
                ).pack(side="right", padx=6, pady=4)

        def add_song():
            s_name = song_name_entry.get().lower().strip()
            s_url = song_url_entry.get().strip()
            if not s_name or not s_url:
                return
            working_music[s_name] = s_url
            song_name_entry.delete(0, "end")
            song_url_entry.delete(0, "end")
            refresh_song_list()

        ctk.CTkButton(add_row, text="Add", width=70, height=34, command=add_song).pack(side="right")
        refresh_song_list()

        # === SAVE BUTTON ===
        def save_all_settings():
            new_name = name_entry.get().strip() or "Jarvis"
            selected_voice = voice_selector.get()
            g_key = gemini_entry.get().strip()
            n_key = news_entry.get().strip()
            if not g_key:
                tabview.set("General & Keys")
                status_msg.configure(text="Gemini API Key is required!")
                return

            self.config_data = save_config(
                g_key,
                n_key,
                working_music,
                working_shortcuts,
                allow_auto_write=auto_write_var.get(),
                assistant_name=new_name,
                voice_gender=selected_voice
            )

            self.title(f"{new_name} Local Assistant")
            self.hud_title_label.configure(text=_format_hud_name(new_name))
            if self.is_running:
                self.update_status(f"Listening for '{new_name}'...", CYAN_BRIGHT)

            self.log_message("System", f"Settings saved! Name: '{new_name}' | Voice: {selected_voice}.")
            win.destroy()

        ctk.CTkButton(
            win,
            text="Save & Apply",
            width=190,
            height=40,
            corner_radius=10,
            font=("Segoe UI", 14, "bold"),
            fg_color=EMERALD_GLOW,
            hover_color="#059669",
            text_color="#020617",
            command=save_all_settings
        ).pack(pady=(2, 12))

    def on_close(self):
        self.app_closing.set()
        self.stop_event.set()
        self.after(0, lambda: self.destroy() if self.winfo_exists() else None)

if __name__ == "__main__":
    app = JarvisDesktopApp()
    app.mainloop()
