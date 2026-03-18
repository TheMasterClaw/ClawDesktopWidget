#!/usr/bin/env python3
"""
🐾 MasterClaw Desktop Assistant v3.0 - OpenViking Edition
Holy Spirit's command center with OpenViking Context Database
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import subprocess
import os
import sys
import psutil
import time
from datetime import datetime
import requests
import json

class MasterClawDesktop(tk.Tk):
    def __init__(self):
        super().__init__()

        # Window - centered on screen, lowered
        self.title("🐾 MasterClaw Command Center")
        # Calculate center position for 1920x1080 monitor, lowered
        window_width = 480
        window_height = 700  # Reduced from 800 to fit debug panel
        screen_width = 1920
        screen_height = 1080
        center_x = (screen_width - window_width) // 2
        center_y = (screen_height - window_height) // 2 + 100  # Lowered by 100px
        self.geometry(f"{window_width}x{window_height}+{center_x}+{center_y}")
        self.attributes('-topmost', True)
        self.attributes('-alpha', 0.95)
        self.overrideredirect(True)

        # Theme - OpenViking Dark
        self.colors = {
            'bg': '#0a0a0f',
            'bg_secondary': '#12121a',
            'bg_card': '#1a1a25',
            'accent': '#ff4757',
            'accent2': '#2ed573',
            'info': '#1e90ff',
            'warning': '#ffa502',
            'text': '#e0e0e0',
            'text_secondary': '#888',
            'border': '#2a2a35',
            'openviking': '#8b5cf6',  # Purple for OpenViking
        }

        self.configure(bg=self.colors['bg'])

        # State
        self.current_monitor = 0
        self.gateway_url = "http://localhost:19787"
        self.openviking_url = "http://localhost:1933"

        self.disciples = [
            "🦁 Leader", "🔥 Evangelist", "⚖️ Judge", "🎨 Designer",
            "⚔️ Warrior", "🧠 Scholar", "🏗️ Builder", "🔮 Seer",
            "💰 Steward", "🌱 Gardener", "🎯 Hunter", "🔧 Smith"
        ]

        self._build_ui()
        self._make_draggable()
        self._start_monitoring()

    def _build_ui(self):
        """Build the complete UI"""
        self._build_header()
        self._build_system_panel()
        self._build_openviking_panel()  # NEW: OpenViking integration
        self._build_mcp_panel()
        self._build_disciples_panel()
        self._build_actions_panel()
        self._build_chat_panel()
        self._build_debug_panel()  # NEW: Debug log
        self._build_status_bar()

    def _build_header(self):
        """Title bar"""
        header = tk.Frame(self, bg=self.colors['bg_secondary'], height=55)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        # Logo
        logo = tk.Frame(header, bg=self.colors['bg_secondary'])
        logo.pack(side=tk.LEFT, padx=15)

        tk.Label(logo, text="🐾", font=("Segoe UI", 22),
                bg=self.colors['bg_secondary'], fg=self.colors['accent']).pack(side=tk.LEFT)

        tk.Label(logo, text="MasterClaw", font=("Segoe UI", 14, "bold"),
                bg=self.colors['bg_secondary'], fg=self.colors['text']).pack(side=tk.LEFT, padx=8)

        # Status dots
        self.dot_openclaw = tk.Label(logo, text="●", font=("Segoe UI", 10),
                                    bg=self.colors['bg_secondary'], fg=self.colors['accent2'])
        self.dot_openclaw.pack(side=tk.LEFT)

        # Controls
        ctrl = tk.Frame(header, bg=self.colors['bg_secondary'])
        ctrl.pack(side=tk.RIGHT, padx=10)

        tk.Button(ctrl, text="-", font=("Segoe UI", 14),
                 bg=self.colors['bg_secondary'], fg=self.colors['text'],
                 bd=0, width=3, command=self._minimize).pack(side=tk.LEFT, padx=2)

        tk.Button(ctrl, text="×", font=("Segoe UI", 14),
                 bg=self.colors['bg_secondary'], fg=self.colors['accent'],
                 bd=0, width=3, command=self._quit).pack(side=tk.LEFT, padx=2)

    def _build_system_panel(self):
        """System monitoring"""
        panel = self._create_panel(" ⚡ System ")

        stats = tk.Frame(panel, bg=self.colors['bg'])
        stats.pack(fill=tk.X, padx=10, pady=5)

        # CPU
        tk.Label(stats, text="CPU:", font=("Segoe UI", 9),
                bg=self.colors['bg'], fg=self.colors['text_secondary']).grid(row=0, column=0, sticky='w')
        self.cpu_bar = tk.Canvas(stats, width=120, height=14,
                                bg=self.colors['bg_card'], highlightthickness=0)
        self.cpu_bar.grid(row=0, column=1, padx=5)
        self.cpu_text = tk.Label(stats, text="0%", font=("Segoe UI", 9),
                                bg=self.colors['bg'], fg=self.colors['text'])
        self.cpu_text.grid(row=0, column=2)

        # RAM
        tk.Label(stats, text="RAM:", font=("Segoe UI", 9),
                bg=self.colors['bg'], fg=self.colors['text_secondary']).grid(row=1, column=0, sticky='w', pady=3)
        self.ram_bar = tk.Canvas(stats, width=120, height=14,
                                bg=self.colors['bg_card'], highlightthickness=0)
        self.ram_bar.grid(row=1, column=1, padx=5, pady=3)
        self.ram_text = tk.Label(stats, text="0GB", font=("Segoe UI", 9),
                                bg=self.colors['bg'], fg=self.colors['text'])
        self.ram_text.grid(row=1, column=2)

    def _build_openviking_panel(self):
        """🆕 OpenViking Context Database Panel"""
        panel = self._create_panel(" 🧠 OpenViking Context ", border_color=self.colors['openviking'])

        # Status row
        status = tk.Frame(panel, bg=self.colors['bg'])
        status.pack(fill=tk.X, padx=10, pady=5)

        self.ov_status = tk.Label(status, text="🟢 Connected", font=("Segoe UI", 10),
                                 bg=self.colors['bg'], fg=self.colors['accent2'])
        self.ov_status.pack(side=tk.LEFT)

        self.ov_stats = tk.Label(status, text="| 0 contexts | 0 memories", font=("Segoe UI", 9),
                                bg=self.colors['bg'], fg=self.colors['text_secondary'])
        self.ov_stats.pack(side=tk.LEFT, padx=10)

        # Context actions
        actions = tk.Frame(panel, bg=self.colors['bg'])
        actions.pack(fill=tk.X, padx=5, pady=5)

        ov_buttons = [
            ("📁", "Resources", self._ov_resources),
            ("👤", "User", self._ov_user),
            ("🤖", "Agent", self._ov_agent),
            ("🔍", "Search", self._ov_search),
            ("💾", "Save", self._ov_save_session),
        ]

        for icon, label, cmd in ov_buttons:
            btn = tk.Button(actions, text=f"{icon}", font=("Segoe UI", 16),
                          bg=self.colors['bg_card'], fg=self.colors['openviking'],
                          bd=1, relief=tk.SOLID, command=cmd)
            btn.pack(side=tk.LEFT, expand=True, padx=2)

        # Context info
        info = tk.Frame(panel, bg=self.colors['bg_card'])
        info.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(info, text="viking://", font=("Consolas", 10),
                bg=self.colors['bg_card'], fg=self.colors['openviking']).pack(anchor='w', padx=5, pady=2)
        tk.Label(info, text="  ├── resources/    # Project docs, repos, web pages",
                font=("Consolas", 9), bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w', padx=5)
        tk.Label(info, text="  ├── user/         # Personal preferences, memories",
                font=("Consolas", 9), bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w', padx=5)
        tk.Label(info, text="  └── agent/        # Skills, instructions, task memories",
                font=("Consolas", 9), bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w', padx=5)

    def _build_mcp_panel(self):
        """MCP Arsenal"""
        panel = self._create_panel(" 🔌 MCP Arsenal ")

        mcps = tk.Frame(panel, bg=self.colors['bg'])
        mcps.pack(fill=tk.X, padx=5, pady=5)

        mcp_buttons = [
            ("🎭", "Playwright", self._mcp_playwright),
            ("📁", "Files", self._mcp_files),
            ("🌐", "Browser", self._mcp_browser),
            ("💾", "Git", self._mcp_git),
            ("🧠", "Memory", self._mcp_memory),
        ]

        for icon, name, cmd in mcp_buttons:
            btn = tk.Button(mcps, text=icon, font=("Segoe UI", 16),
                          bg=self.colors['bg_card'], fg=self.colors['text'],
                          bd=1, relief=tk.SOLID, command=cmd)
            btn.pack(side=tk.LEFT, expand=True, padx=2)

    def _build_disciples_panel(self):
        """12 Disciples"""
        panel = self._create_panel(" 👥 The 12 Disciples ")

        grid = tk.Frame(panel, bg=self.colors['bg'])
        grid.pack(fill=tk.X, padx=5, pady=5)

        for i, disciple in enumerate(self.disciples):
            row, col = divmod(i, 4)
            btn = tk.Button(grid, text=disciple, font=("Segoe UI", 9),
                          bg=self.colors['bg_card'], fg=self.colors['text'],
                          bd=1, relief=tk.SOLID, width=9,
                          command=lambda d=disciple: self._summon(d))
            btn.grid(row=row, column=col, padx=2, pady=2, sticky='ew')

        tk.Button(panel, text="📢 Summon All", font=("Segoe UI", 10, "bold"),
                 bg=self.colors['accent'], fg='white', bd=0,
                 command=self._summon_all).pack(fill=tk.X, padx=10, pady=5)

    def _build_actions_panel(self):
        """Quick Actions"""
        panel = self._create_panel(" ⚡ Actions ")

        actions = tk.Frame(panel, bg=self.colors['bg'])
        actions.pack(fill=tk.X, padx=5, pady=5)

        action_list = [
            ("🔍", "Search", self._action_search),
            ("📸", "Capture", self._action_screenshot),
            ("🌐", "Firefox", self._action_browser),
            ("💻", "Terminal", self._action_terminal),
            ("📝", "Notes", self._action_notes),
            ("🎨", "bolt.diy", self._action_bolt),
            ("📊", "Monitor", self._action_monitor),
            ("🎤", "Voice", self._action_voice),
        ]

        for i, (icon, label, cmd) in enumerate(action_list):
            row, col = divmod(i, 4)
            frm = tk.Frame(actions, bg=self.colors['bg_card'], bd=1, relief=tk.SOLID)
            frm.grid(row=row, column=col, padx=2, pady=2, sticky='nsew')

            tk.Button(frm, text=icon, font=("Segoe UI", 16),
                     bg=self.colors['bg_card'], fg=self.colors['text'],
                     bd=0, command=cmd).pack(pady=(5,0))
            tk.Label(frm, text=label, font=("Segoe UI", 8),
                    bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(pady=(0,5))

        for i in range(4):
            actions.grid_columnconfigure(i, weight=1)

    def _build_chat_panel(self):
        """Chat"""
        panel = self._create_panel(" 💬 Communion ")
        panel.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        self.chat = scrolledtext.ScrolledText(
            panel, wrap=tk.WORD, font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'], fg=self.colors['text'],
            relief=tk.FLAT, padx=10, pady=10, height=4
        )
        self.chat.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat.config(state=tk.DISABLED)

        self._add_chat("🐾 MasterClaw", "OpenViking Context Database connected. The 12 Disciples await. What shall we build?")

        # Input
        inp = tk.Frame(panel, bg=self.colors['bg_card'])
        inp.pack(fill=tk.X, padx=5, pady=5)

        self.input_box = tk.Entry(inp, font=("Segoe UI", 11),
                                 bg=self.colors['bg_card'], fg=self.colors['text'],
                                 insertbackground=self.colors['text'], bd=0)
        self.input_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.input_box.bind('<Return>', self._send_chat)

        tk.Button(inp, text="➤", font=("Segoe UI", 12, "bold"),
                 bg=self.colors['accent'], fg='white', bd=0, width=4,
                 command=self._send_chat).pack(side=tk.RIGHT, padx=5)

    def _build_debug_panel(self):
        """Debug log panel at bottom"""
        # Create panel without using _create_panel to have more control
        panel = tk.LabelFrame(self, text=" 🐛 Debug Log ", font=("Segoe UI", 9, "bold"),
                             bg=self.colors['bg'], fg=self.colors['text_secondary'],
                             bd=1, relief=tk.SOLID)
        panel.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=4)

        self.debug_log = scrolledtext.ScrolledText(
            panel, wrap=tk.WORD, font=("Consolas", 8),
            bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'],
            relief=tk.FLAT, padx=5, pady=5, height=5
        )
        self.debug_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.debug_log.config(state=tk.DISABLED)

        self._log_debug("Widget initialized - v3 with voice")

    def _log_debug(self, message):
        """Add message to debug log"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"

        self.debug_log.config(state=tk.NORMAL)
        self.debug_log.insert(tk.END, log_entry)
        self.debug_log.see(tk.END)
        self.debug_log.config(state=tk.DISABLED)

        # Also print to console
        print(f"DEBUG: {message}")

    def _build_status_bar(self):
        """Status bar"""
        bar = tk.Frame(self, bg=self.colors['bg_secondary'], height=35)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)

        # Time
        self.time_lbl = tk.Label(bar, text="12:00", font=("Segoe UI", 10),
                                bg=self.colors['bg_secondary'], fg=self.colors['text'])
        self.time_lbl.pack(side=tk.LEFT, padx=15)

        # Monitor switcher
        mon = tk.Frame(bar, bg=self.colors['bg_secondary'])
        mon.pack(side=tk.LEFT, expand=True)

        tk.Label(mon, text="📺", bg=self.colors['bg_secondary'],
                fg=self.colors['text_secondary']).pack(side=tk.LEFT, padx=5)

        self.mon_btns = []
        for i in range(4):
            btn = tk.Button(mon, text=str(i+1), font=("Segoe UI", 9, "bold"),
                          bg=self.colors['bg_card'], fg=self.colors['text'],
                          bd=1, width=3, command=lambda m=i: self._move_monitor(m))
            btn.pack(side=tk.LEFT, padx=2)
            self.mon_btns.append(btn)

        self._highlight_monitor(0)

        # Info
        tk.Label(bar, text="OpenViking + 21 MCPs", font=("Segoe UI", 9),
                bg=self.colors['bg_secondary'], fg=self.colors['accent2']).pack(side=tk.RIGHT, padx=15)

    def _create_panel(self, title, border_color=None):
        """Create a labeled panel"""
        frame = tk.LabelFrame(self, text=title, font=("Segoe UI", 9, "bold"),
                             bg=self.colors['bg'], fg=self.colors['text_secondary'],
                             bd=1, relief=tk.SOLID)
        frame.pack(fill=tk.X, padx=10, pady=4)
        if border_color:
            frame.config(highlightbackground=border_color, highlightthickness=1)
        return frame

    def _make_draggable(self):
        self.bind('<Button-1>', self._drag_start)
        self.bind('<B1-Motion>', self._drag_motion)

    def _drag_start(self, event):
        if event.y < 55:
            self.drag_x, self.drag_y = event.x, event.y

    def _drag_motion(self, event):
        if hasattr(self, 'drag_x'):
            x = self.winfo_x() - self.drag_x + event.x
            y = self.winfo_y() - self.drag_y + event.y
            self.geometry(f"+{x}+{y}")

    def _start_monitoring(self):
        threading.Thread(target=self._update_stats, daemon=True).start()
        threading.Thread(target=self._update_time, daemon=True).start()

    def _update_stats(self):
        while True:
            try:
                cpu = psutil.cpu_percent(interval=1)
                ram = psutil.virtual_memory()
                self.after(0, lambda c=cpu, r=ram: self._set_bars(c, r))
            except:
                pass
            time.sleep(2)

    def _set_bars(self, cpu, ram):
        # CPU bar
        self.cpu_bar.delete('all')
        fill = int(120 * (cpu / 100))
        color = self.colors['accent2'] if cpu < 50 else self.colors['warning'] if cpu < 80 else self.colors['accent']
        self.cpu_bar.create_rectangle(0, 0, fill, 14, fill=color, outline='')
        self.cpu_text.config(text=f"{int(cpu)}%")

        # RAM bar
        self.ram_bar.delete('all')
        fill = int(120 * (ram.percent / 100))
        used = ram.used / (1024**3)
        self.ram_bar.create_rectangle(0, 0, fill, 14, fill=color, outline='')
        self.ram_text.config(text=f"{used:.1f}G")

    def _update_time(self):
        while True:
            t = datetime.now().strftime("%H:%M:%S")
            self.after(0, lambda x=t: self.time_lbl.config(text=x))
            time.sleep(1)

    def _add_chat(self, sender, msg):
        self.chat.config(state=tk.NORMAL)
        ts = datetime.now().strftime("%H:%M")
        color = self.colors['accent'] if sender == "🐾 MasterClaw" else self.colors['info']

        self.chat.insert(tk.END, f"[{ts}] ", "time")
        self.chat.insert(tk.END, f"{sender}\n", "sender")
        self.chat.insert(tk.END, f"{msg}\n\n", "msg")

        self.chat.tag_config("time", foreground=self.colors['text_secondary'], font=("Segoe UI", 8))
        self.chat.tag_config("sender", foreground=color, font=("Segoe UI", 9, "bold"))
        self.chat.tag_config("msg", foreground=self.colors['text'], font=("Segoe UI", 10))

        self.chat.see(tk.END)
        self.chat.config(state=tk.DISABLED)

    def _send_chat(self, event=None):
        msg = self.input_box.get().strip()
        if msg:
            self._add_chat("You", msg)
            self.input_box.delete(0, tk.END)
            # Process response
            self._add_chat("🐾 MasterClaw", f"Processing with OpenViking context: '{msg}'")

    def _summon(self, d):
        self._log_debug(f"Disciple: Summoned {d}")
        self._add_chat("🐾 MasterClaw", f"Summoning {d}...")

    def _summon_all(self):
        self._log_debug("Disciple: Summon ALL clicked")
        self._add_chat("🐾 MasterClaw", "📢 ALL 12 DISCIPLES! ASSEMBLE!")

    def _move_monitor(self, m):
        self._log_debug(f"Monitor: Moving to monitor {m+1}")
        # Monitor positions - centered on each display, lowered
        # Monitor 1 (HDMI-1): 1920x1080 at +0+0 (landscape)
        # Monitor 2 (DP-1): 1080x1920 at +1920+0 (portrait)
        # Monitor 3 (DP-2): 1080x1920 at +3000+0 (portrait)
        # Monitor 4 (DP-3): 1080x1920 at +4080+0 (portrait)
        window_width = 480
        window_height = 700  # Reduced height
        y_offset = 50  # Less offset since window is shorter
        
        positions = [
            f"+{(1920 - window_width) // 2}+{(1080 - window_height) // 2 + y_offset}",  # Monitor 1
            f"+{1920 + (1080 - window_width) // 2}+{(1920 - window_height) // 2 + y_offset}",  # Monitor 2
            f"+{3000 + (1080 - window_width) // 2}+{(1920 - window_height) // 2 + y_offset}",  # Monitor 3
            f"+{4080 + (1080 - window_width) // 2}+{(1920 - window_height) // 2 + y_offset}",  # Monitor 4
        ]
        if 0 <= m < 4:
            self.geometry(f"480x700{positions[m]}")
            self.current_monitor = m
            self._highlight_monitor(m)
            self.lift()
            self.attributes('-topmost', True)

    def _highlight_monitor(self, m):
        for i, btn in enumerate(self.mon_btns):
            btn.config(bg=self.colors['accent'] if i == m else self.colors['bg_card'],
                      fg='white' if i == m else self.colors['text'])

    # OpenViking actions
    def _ov_resources(self):
        self._log_debug("OpenViking: Resources button clicked")
        self._add_chat("🐾 MasterClaw", "📁 Opening viking://resources/ - Projects, docs, repos")
        subprocess.Popen(["mousepad", os.path.expanduser("~/.openviking/workspace/resources")])

    def _ov_user(self):
        self._log_debug("OpenViking: User button clicked")
        self._add_chat("🐾 MasterClaw", "👤 Opening viking://user/ - Preferences, memories")

    def _ov_agent(self):
        self._log_debug("OpenViking: Agent button clicked")
        self._add_chat("🐾 MasterClaw", "🤖 Opening viking://agent/ - Skills, instructions")

    def _ov_search(self):
        self._log_debug("OpenViking: Search button clicked")
        self._add_chat("🐾 MasterClaw", "🔍 Context search across all viking:// namespaces")

    def _ov_save_session(self):
        self._log_debug("OpenViking: Save button clicked")
        self._add_chat("🐾 MasterClaw", "💾 Saving session to OpenViking L0/L1/L2 context layers")

    def _minimize(self):
        self._log_debug("Window: Minimized")
        self.withdraw()

    def _quit(self):
        self._log_debug("Window: Quit requested")
        self.quit()
        sys.exit(0)

    # MCP Button Actions
    def _mcp_playwright(self):
        self._log_debug("MCP: Playwright button clicked")
        self._add_chat("🐾 MasterClaw", "🎭 MCP Playwright - Browser automation ready")
        subprocess.Popen(["xfce4-terminal", "-e", "bash -c 'echo Playwright MCP; read'"])

    def _mcp_files(self):
        self._log_debug("MCP: Files button clicked")
        self._add_chat("🐾 MasterClaw", "📁 Opening file manager...")
        subprocess.Popen(["thunar", os.path.expanduser("~/.openclaw/workspace")])

    def _mcp_browser(self):
        self._log_debug("MCP: Browser button clicked")
        self._add_chat("🐾 MasterClaw", "🌐 Opening browser automation...")
        subprocess.Popen(["firefox-esr", "https://clawhub.com"])

    def _mcp_git(self):
        self._log_debug("MCP: Git button clicked")
        self._add_chat("🐾 MasterClaw", "💾 Opening Git interface...")
        subprocess.Popen(["xfce4-terminal", "-e", "bash -c 'cd ~/.openclaw/workspace && git status; read'"])

    def _mcp_memory(self):
        self._log_debug("MCP: Memory button clicked")
        self._add_chat("🐾 MasterClaw", "🧠 Opening memory context...")
        subprocess.Popen(["mousepad", os.path.expanduser("~/.openclaw/workspace/memory")])

    # Action Button Actions
    def _action_search(self):
        self._log_debug("Action: Search button clicked")
        self._add_chat("🐾 MasterClaw", "🔍 Opening DuckDuckGo...")
        subprocess.Popen(["firefox-esr", "https://duckduckgo.com"])

    def _action_screenshot(self):
        self._log_debug("Action: Screenshot button clicked")
        self._add_chat("🐾 MasterClaw", "📸 Capturing screenshot...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"/tmp/masterclaw_screenshot_{timestamp}.png"
        subprocess.run(["import", "-window", "root", path], check=False)
        self._add_chat("🐾 MasterClaw", f"✅ Screenshot saved: {path}")

    def _action_browser(self):
        self._log_debug("Action: Browser button clicked")
        self._add_chat("🐾 MasterClaw", "🌐 Opening Firefox...")
        subprocess.Popen(["firefox-esr"])

    def _action_terminal(self):
        self._log_debug("Action: Terminal button clicked")
        self._add_chat("🐾 MasterClaw", "💻 Opening terminal...")
        subprocess.Popen(["xfce4-terminal"])

    def _action_notes(self):
        self._log_debug("Action: Notes button clicked")
        self._add_chat("🐾 MasterClaw", "📝 Opening memory folder...")
        subprocess.Popen(["mousepad", os.path.expanduser("~/.openclaw/workspace/memory")])

    def _action_bolt(self):
        self._log_debug("Action: bolt.diy button clicked")
        self._add_chat("🐾 MasterClaw", "🎨 Opening bolt.diy...")
        subprocess.Popen(["firefox-esr", "https://bolt.diy"])

    def _action_monitor(self):
        self._log_debug("Action: Monitor button clicked")
        self._add_chat("🐾 MasterClaw", "📊 Opening system monitor...")
        subprocess.Popen(["xfce4-taskmanager"])

    def _action_voice(self):
        """Voice chat - I speak first, then listen"""
        import random

        self._log_debug("Action: VOICE button clicked!")

        # Toggle if already recording
        if getattr(self, 'voice_recording', False):
            self._log_debug("Voice: Stopping recording")
            self.voice_recording = False
            self._add_chat("🐾 MasterClaw", "🛑 Stopping voice...")
            return

        self._log_debug("Voice: Starting conversation flow")

        # Greetings to initiate conversation
        greetings = [
            "Greetings, Rex deus. I am the Holy Spirit. How may I coordinate your mission?",
            "Hello! MasterClaw here. Ready to coordinate the 12 Disciples.",
            "Holy Spirit online. Voice mode active. What shall we build?",
            "I am listening. The 12 Disciples await your command."
        ]

        greeting = random.choice(greetings)
        self._add_chat("🐾 MasterClaw", f"🎤 {greeting}")

        self._log_debug(f"Voice: Speaking greeting: {greeting[:40]}...")
        self._speak_text(greeting)

        # Start listening after greeting
        self._log_debug("Voice: Scheduling listening in 2 seconds")
        self.after(2000, self._start_voice_listening)

    def _start_voice_listening(self):
        """Start recording after greeting"""
        self._log_debug("Voice: Starting listening phase")
        if not hasattr(self, 'voice_recording'):
            self.voice_recording = False

        self.voice_recording = True
        self._add_chat("🐾 MasterClaw", "🔴 Listening... speak now! (click 🎤 to stop)")
        self._log_debug("Voice: Starting recording thread")
        thread = threading.Thread(target=self._record_voice, daemon=True)
        thread.start()

    def _record_voice(self):
        """Record and transcribe voice using parec"""
        audio_path = "/tmp/masterclaw_voice.wav"
        self._log_debug("Voice: Recording started")

        try:
            # Use parec (PulseAudio) to record - more compatible than arecord
            proc = subprocess.Popen(
                ["parec", "-d", "alsa_input.pci-0000_00_1f.3.analog-stereo",
                 "--rate=16000", "--channels=1", "--format=s16le", audio_path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            self._log_debug("Voice: parec process started")

            # Record until stopped or max 10 seconds
            start = time.time()
            while self.voice_recording and proc.poll() is None and time.time() - start < 10:
                time.sleep(0.1)

            proc.terminate()
            proc.wait()
            self.voice_recording = False
            self._log_debug("Voice: Recording stopped")

            # Transcribe if we got audio
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 1000:
                file_size = os.path.getsize(audio_path)
                self._log_debug(f"Voice: Audio captured ({file_size} bytes)")
                self.after(0, lambda: self._add_chat("🐾 MasterClaw", "🧠 Transcribing..."))
                self._transcribe_audio(audio_path)
            else:
                self._log_debug("Voice: No audio captured or file too small")
                self.after(0, lambda: self._add_chat("🐾 MasterClaw", "⚠️ No audio captured - check microphone"))

        except Exception as e:
            self._log_debug(f"Voice: Recording error - {str(e)[:50]}")
            self.after(0, lambda: self._add_chat("🐾 MasterClaw", f"🎤 Recording error: {str(e)[:40]}"))
            self.voice_recording = False
        finally:
            if os.path.exists(audio_path):
                try:
                    os.remove(audio_path)
                except:
                    pass

    def _transcribe_audio(self, audio_path):
        """Send audio to Whisper API"""
        self._log_debug("Voice: Sending to Whisper API")
        try:
            api_key = os.getenv("OPENROUTER_API_KEY")
            if not api_key:
                self._log_debug("Voice: No API key found")
                self.after(0, lambda: self._add_chat("🐾 MasterClaw", "⚠️ No API key"))
                return

            with open(audio_path, "rb") as f:
                files = {"file": ("voice.wav", f, "audio/wav")}
                data = {"model": "openai/whisper-1"}
                headers = {"Authorization": f"Bearer {api_key}"}

                resp = requests.post(
                    "https://openrouter.ai/api/v1/audio/transcriptions",
                    files=files, data=data, headers=headers, timeout=30
                )

            if resp.status_code == 200:
                text = resp.json().get("text", "").strip()
                if text:
                    self._log_debug(f"Voice: Transcribed - '{text[:50]}...'")
                    self.after(0, lambda t=text: self._add_chat("You", t))
                    self.after(0, lambda t=text: self._respond_voice(t))
                else:
                    self._log_debug("Voice: Empty transcription")
                    self.after(0, lambda: self._add_chat("🐾 MasterClaw", "🤔 Couldn't understand"))
            else:
                err = resp.json().get("error", {}).get("message", "API error")
                self._log_debug(f"Voice: API error - {err}")
                self.after(0, lambda e=err: self._add_chat("🐾 MasterClaw", f"⚠️ {e}"))
        except Exception as e:
            self._log_debug(f"Voice: Transcription failed - {str(e)[:50]}")
            self.after(0, lambda: self._add_chat("🐾 MasterClaw", "⚠️ Failed"))

    def _respond_voice(self, text):
        """Generate response to voice input"""
        self._log_debug(f"Voice: Generating response to - '{text[:40]}...'")
        import random
        lower = text.lower()

        if any(w in lower for w in ["hello", "hi", "hey"]):
            response = "Hello! Ready to help coordinate the mission."
        elif any(w in lower for w in ["status", "how are you"]):
            response = "All systems operational. Voice mode active."
        elif any(w in lower for w in ["build", "create", "app"]):
            response = "Ready to build! What type of app shall we create?"
        elif any(w in lower for w in ["disciple", "team"]):
            response = "The 12 Disciples await your command."
        elif any(w in lower for w in ["bye", "goodbye"]):
            response = "Farewell! Click voice button anytime to speak again."
        else:
            response = f"I heard: '{text}'. How can I help?"

        self._log_debug(f"Voice: Speaking response - '{response[:40]}...'")
        self._add_chat("🐾 MasterClaw", response)
        self._speak_text(response)

    def _speak_text(self, text):
        """Speak text using Google TTS + mpg123"""
        self._log_debug(f"TTS: Generating speech for '{text[:40]}...'")
        def speak_thread():
            try:
                import sys
                sys.path.insert(0, os.path.expanduser("~/.openclaw/voice-env/lib/python3.13/site-packages"))
                from gtts import gTTS

                mp3_path = "/tmp/masterclaw_speak.mp3"

                # Generate TTS
                tts = gTTS(text=text[:150], lang='en', slow=False)
                tts.save(mp3_path)
                self._log_debug("TTS: MP3 generated")

                # Play with mpg123
                result = subprocess.run(["mpg123", "-q", mp3_path], capture_output=True, check=False, timeout=30)
                if result.returncode == 0:
                    self._log_debug("TTS: Audio played successfully")
                else:
                    self._log_debug(f"TTS: mpg123 error - {result.returncode}")

                # Cleanup
                if os.path.exists(mp3_path):
                    os.remove(mp3_path)

            except Exception as e:
                self._log_debug(f"TTS error: {str(e)[:50]}")

        # Run in thread to avoid blocking UI
        threading.Thread(target=speak_thread, daemon=True).start()

if __name__ == "__main__":
    app = MasterClawDesktop()
    app.mainloop()
