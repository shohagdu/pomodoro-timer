#!/usr/bin/env python3
"""
Pomodoro Timer Overlay (v2.0)
Cross-platform: Windows, Linux, macOS
Requires: Python 3 with Tkinter (Tkinter is included by default with Python)
"""
import tkinter as tk
import sys
import platform


# Pick a font that exists on the current OS
if platform.system() == "Windows":
    FONT = "Segoe UI"
elif platform.system() == "Darwin":
    FONT = "Helvetica"
else:
    FONT = "DejaVu Sans"


class PomodoroOverlay:
    def __init__(self, work_min=50, break_min=10, total_sessions=2):
        self.work_min = work_min
        self.break_min = break_min
        self.total_sessions = total_sessions
        self.current_session = 1
        self.is_break = False
        self.remaining = self.work_min * 60
        self.running = True

        self.root = tk.Tk()
        self.root.title("Pomodoro")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.94)
        self.root.configure(bg="#000000")

        sw = self.root.winfo_screenwidth()
        win_w, win_h = 280, 170
        x = sw - win_w - 30
        y = 30
        self.root.geometry(f"{win_w}x{win_h}+{x}+{y}")

        # Top bar
        top_bar = tk.Frame(self.root, bg="#000000")
        top_bar.pack(fill="x", padx=8, pady=(6, 0))

        tk.Button(top_bar, text="\u2699", font=(FONT, 14, "bold"),
                  fg="#cccccc", bg="#000000",
                  activeforeground="#85b7eb", activebackground="#000000",
                  bd=0, highlightthickness=0, cursor="hand2",
                  command=self.open_settings).pack(side="left")

        tk.Button(top_bar, text="\u2715", font=(FONT, 14, "bold"),
                  fg="#cccccc", bg="#000000",
                  activeforeground="#ff6b6b", activebackground="#000000",
                  bd=0, highlightthickness=0, cursor="hand2",
                  command=self.root.destroy).pack(side="right")

        tk.Button(top_bar, text="\u21BB", font=(FONT, 14, "bold"),
                  fg="#cccccc", bg="#000000",
                  activeforeground="#7fe3a1", activebackground="#000000",
                  bd=0, highlightthickness=0, cursor="hand2",
                  command=self.reset).pack(side="right", padx=(0, 8))

        self.time_label = tk.Label(self.root, text=self._fmt(self.remaining),
            font=(FONT, 42, "bold"), fg="#ffffff", bg="#000000")
        self.time_label.pack(pady=(2, 0))

        self.info_label = tk.Label(self.root,
            text=f"Session {self.current_session}/{self.total_sessions}",
            font=(FONT, 12), fg="#cccccc", bg="#000000")
        self.info_label.pack()

        self.play_btn = tk.Button(self.root, text="\u23F8 Pause",
            font=(FONT, 10), fg="#ffffff", bg="#222222",
            activeforeground="#ffffff", activebackground="#333333",
            bd=0, highlightthickness=0, cursor="hand2",
            padx=14, pady=4, command=self.toggle_pause)
        self.play_btn.pack(pady=(6, 8))

        # Drag support
        self._drag_x = 0
        self._drag_y = 0
        for w in (self.root, self.time_label, self.info_label, top_bar):
            w.bind("<Button-1>", self._start_drag)
            w.bind("<B1-Motion>", self._do_drag)

        # Keyboard shortcuts
        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("r", lambda e: self.reset())
        self.root.bind("R", lambda e: self.reset())
        self.root.bind("s", lambda e: self.open_settings())
        self.root.bind("S", lambda e: self.open_settings())
        self.root.bind("q", lambda e: self.root.destroy())
        self.root.bind("Q", lambda e: self.root.destroy())
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.root.focus_force()
        self._tick()

    @staticmethod
    def _fmt(sec):
        m, s = divmod(max(0, int(sec)), 60)
        return f"{m:02d}:{s:02d}"

    def _start_drag(self, e):
        self._drag_x = e.x
        self._drag_y = e.y

    def _do_drag(self, e):
        x = self.root.winfo_pointerx() - self._drag_x
        y = self.root.winfo_pointery() - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def open_settings(self):
        was_running = self.running
        self.running = False

        dlg = tk.Toplevel(self.root)
        dlg.title("Settings")
        dlg.configure(bg="#1a1a1a")
        dlg.attributes("-topmost", True)
        dlg.resizable(False, False)

        dw, dh = 340, 440
        sw = dlg.winfo_screenwidth()
        sh = dlg.winfo_screenheight()
        dlg.geometry(f"{dw}x{dh}+{(sw - dw) // 2}+{max(10, (sh - dh) // 2)}")

        tk.Label(dlg, text="Pomodoro Settings",
                 font=(FONT, 14, "bold"),
                 fg="#ffffff", bg="#1a1a1a").pack(pady=(14, 4))

        tk.Label(dlg, text="Work duration (minutes)",
                 font=(FONT, 10),
                 fg="#cccccc", bg="#1a1a1a").pack(pady=(10, 4))

        work_var = tk.IntVar(value=self.work_min)
        tk.Spinbox(dlg, from_=1, to=180, textvariable=work_var,
                   font=(FONT, 11), width=8,
                   bg="#2a2a2a", fg="#ffffff",
                   insertbackground="#ffffff",
                   buttonbackground="#2a2a2a",
                   relief="flat", bd=4).pack()

        pf1 = tk.Frame(dlg, bg="#1a1a1a")
        pf1.pack(pady=(6, 0))
        for mins in (25, 50, 75, 90):
            tk.Button(pf1, text=f"{mins}",
                      font=(FONT, 9),
                      fg="#ffffff", bg="#333333",
                      activebackground="#444444", activeforeground="#ffffff",
                      bd=0, padx=10, pady=3, cursor="hand2",
                      command=lambda m=mins: work_var.set(m)
                      ).pack(side="left", padx=3)

        tk.Label(dlg, text="Break duration (minutes)",
                 font=(FONT, 10),
                 fg="#cccccc", bg="#1a1a1a").pack(pady=(12, 4))

        break_var = tk.IntVar(value=self.break_min)
        tk.Spinbox(dlg, from_=1, to=60, textvariable=break_var,
                   font=(FONT, 11), width=8,
                   bg="#2a2a2a", fg="#ffffff",
                   insertbackground="#ffffff",
                   buttonbackground="#2a2a2a",
                   relief="flat", bd=4).pack()

        pf2 = tk.Frame(dlg, bg="#1a1a1a")
        pf2.pack(pady=(6, 0))
        for mins in (5, 10, 15, 20):
            tk.Button(pf2, text=f"{mins}",
                      font=(FONT, 9),
                      fg="#ffffff", bg="#333333",
                      activebackground="#444444", activeforeground="#ffffff",
                      bd=0, padx=10, pady=3, cursor="hand2",
                      command=lambda m=mins: break_var.set(m)
                      ).pack(side="left", padx=3)

        tk.Label(dlg, text="Total sessions",
                 font=(FONT, 10),
                 fg="#cccccc", bg="#1a1a1a").pack(pady=(12, 4))

        sess_var = tk.IntVar(value=self.total_sessions)
        tk.Spinbox(dlg, from_=1, to=20, textvariable=sess_var,
                   font=(FONT, 11), width=8,
                   bg="#2a2a2a", fg="#ffffff",
                   insertbackground="#ffffff",
                   buttonbackground="#2a2a2a",
                   relief="flat", bd=4).pack()

        btn_frame = tk.Frame(dlg, bg="#1a1a1a")
        btn_frame.pack(pady=(16, 14))

        def apply_settings():
            try:
                w = max(1, int(work_var.get()))
                b = max(1, int(break_var.get()))
                s = max(1, int(sess_var.get()))
            except (ValueError, tk.TclError):
                return
            self.work_min = w
            self.break_min = b
            self.total_sessions = s
            self.current_session = 1
            self.is_break = False
            self.remaining = self.work_min * 60
            self.running = True
            dlg.destroy()

        def cancel():
            self.running = was_running
            dlg.destroy()

        tk.Button(btn_frame, text="Cancel",
                  font=(FONT, 10),
                  fg="#cccccc", bg="#2a2a2a",
                  activebackground="#3a3a3a", activeforeground="#ffffff",
                  bd=0, padx=20, pady=7, cursor="hand2",
                  command=cancel).pack(side="left", padx=4)

        tk.Button(btn_frame, text="Apply & restart",
                  font=(FONT, 10, "bold"),
                  fg="#000000", bg="#7fe3a1",
                  activebackground="#5dcaa5", activeforeground="#000000",
                  bd=0, padx=20, pady=7, cursor="hand2",
                  command=apply_settings).pack(side="left", padx=4)

        dlg.protocol("WM_DELETE_WINDOW", cancel)

    def _tick(self):
        if self.running and self.remaining > 0:
            self.remaining -= 1
        elif self.running and self.remaining <= 0:
            self._advance_phase()

        self.time_label.config(text=self._fmt(self.remaining))

        if self.is_break:
            self.info_label.config(
                text=f"Break \u2022 Session {self.current_session}/{self.total_sessions}",
                fg="#7fe3a1")
            self.time_label.config(fg="#7fe3a1")
        else:
            self.info_label.config(
                text=f"Session {self.current_session}/{self.total_sessions}",
                fg="#cccccc")
            self.time_label.config(fg="#ffffff")

        if not self.running:
            self.time_label.config(fg="#ffb347")
            self.play_btn.config(text="\u25B6 Resume")
        else:
            self.play_btn.config(text="\u23F8 Pause")

        self.root.after(1000, self._tick)

    def _advance_phase(self):
        self.root.bell()
        if self.is_break:
            self.is_break = False
            self.current_session += 1
            if self.current_session > self.total_sessions:
                self.info_label.config(text="Done!", fg="#7fe3a1")
                self.running = False
                return
            self.remaining = self.work_min * 60
        else:
            self.is_break = True
            self.remaining = self.break_min * 60

    def toggle_pause(self):
        self.running = not self.running

    def reset(self):
        self.current_session = 1
        self.is_break = False
        self.remaining = self.work_min * 60
        self.running = True

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    try:
        PomodoroOverlay().run()
    except KeyboardInterrupt:
        sys.exit(0)
