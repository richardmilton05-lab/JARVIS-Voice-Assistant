"""
Animated JARVIS orb window.

A small always-on-top panel in the bottom-right corner that shows what
JARVIS is doing:

    locked     dim, slow pulse          "Say 'Launch'"
    listening  breathing cyan glow      "Listening..."
    thinking   spinning rings           "Thinking..."
    speaking   pulsing sound waves      reply text

Drag it with the left mouse button. Right-click for a menu (hide/exit).
"""

import math
import time
import tkinter as tk

from assistant import status


W, H = 280, 380
CX, CY = W // 2, 130
BG = "#0a1020"
FPS_MS = 33

COLORS = {
    "starting": "#3a7bd5",
    "locked": "#2f4a6b",
    "listening": "#00d2ff",
    "thinking": "#b46bff",
    "speaking": "#2bffb5",
    "offline": "#ff5a5a",
}

LABELS = {
    "starting": "Starting up...",
    "locked": "Locked - say \"Launch\"",
    "listening": "Listening...",
    "thinking": "Thinking...",
    "speaking": "Speaking",
    "offline": "Shutting down",
}


def _mix(hex_color, factor):
    """Scale a colour toward the background (factor 0..1)."""
    r1, g1, b1 = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    r0, g0, b0 = (int(BG[i:i + 2], 16) for i in (1, 3, 5))
    f = max(0.0, min(1.0, factor))
    return "#%02x%02x%02x" % (
        int(r0 + (r1 - r0) * f),
        int(g0 + (g1 - g0) * f),
        int(b0 + (b1 - b0) * f),
    )


def _short(text, limit=150):
    text = (text or "").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


class JarvisUI:

    def __init__(self, on_close=None):
        self.on_close = on_close
        self.root = tk.Tk()
        self.root.title("JARVIS")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.98)
        self.root.configure(bg=BG)

        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{W}x{H}+{sw - W - 24}+{sh - H - 72}")

        self.canvas = tk.Canvas(
            self.root, width=W, height=H, bg=BG, highlightthickness=1,
            highlightbackground="#1c2b45",
        )
        self.canvas.pack()

        self.title_id = self.canvas.create_text(
            CX, 18, text="J A R V I S", fill="#7fb8ff",
            font=("Segoe UI Semibold", 10),
        )
        self.label_id = self.canvas.create_text(
            CX, 245, text="", fill="#cfe8ff", font=("Segoe UI Semibold", 11),
        )
        self.heard_id = self.canvas.create_text(
            CX, 272, text="", fill="#7f93b0", font=("Segoe UI", 9, "italic"),
            width=W - 30,
        )
        self.reply_id = self.canvas.create_text(
            CX, 290, text="", fill="#e6f6ff", font=("Segoe UI", 9),
            width=W - 30, anchor="n", justify="center",
        )
        self.orb_items = []

        # drag + menu
        self.canvas.bind("<ButtonPress-1>", self._start_drag)
        self.canvas.bind("<B1-Motion>", self._drag)
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Minimise", command=self._minimise)
        menu.add_command(label="Exit JARVIS", command=self.close)
        self.canvas.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

        self.t0 = time.time()
        self._closed = False
        self._tick()

    # ---------------------------------------------------------------- window

    def _start_drag(self, e):
        self._dx, self._dy = e.x, e.y

    def _drag(self, e):
        x = self.root.winfo_x() + e.x - self._dx
        y = self.root.winfo_y() + e.y - self._dy
        self.root.geometry(f"+{x}+{y}")

    def _minimise(self):
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.bind("<Map>", self._restore)

    def _restore(self, _e):
        self.root.unbind("<Map>")
        self.root.overrideredirect(True)

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self.on_close:
            self.on_close()
        self.root.destroy()

    def close_from_thread(self):
        """Safe to call from the JARVIS worker thread."""
        try:
            self.root.after(0, self.close)
        except Exception:
            pass

    def run(self):
        self.root.mainloop()

    # ------------------------------------------------------------- animation

    def _tick(self):
        if self._closed:
            return
        snap = status.snapshot()
        mode = snap["mode"]
        t = time.time() - self.t0
        color = COLORS.get(mode, COLORS["listening"])

        for item in self.orb_items:
            self.canvas.delete(item)
        self.orb_items = []
        draw = self.orb_items.append
        c = self.canvas

        if mode in ("locked", "starting", "offline"):
            pulse = 0.5 + 0.5 * math.sin(t * 1.5)
            for i in range(6, 0, -1):
                r = 46 + i * 7
                draw(c.create_oval(CX - r, CY - r, CX + r, CY + r, outline="",
                                   fill=_mix(color, 0.05 + 0.04 * pulse * (7 - i))))
            draw(c.create_oval(CX - 46, CY - 46, CX + 46, CY + 46,
                               outline=_mix(color, 0.9), width=3,
                               fill=_mix(color, 0.35 + 0.15 * pulse)))

        elif mode == "listening":
            breath = 0.5 + 0.5 * math.sin(t * 3.2)
            for i in range(8, 0, -1):
                r = 44 + i * 6 + breath * 6
                draw(c.create_oval(CX - r, CY - r, CX + r, CY + r, outline="",
                                   fill=_mix(color, 0.04 + 0.05 * (9 - i) * (0.6 + 0.4 * breath))))
            r = 46 + breath * 4
            draw(c.create_oval(CX - r, CY - r, CX + r, CY + r,
                               outline=color, width=3, fill=_mix(color, 0.55)))
            draw(c.create_oval(CX - 18, CY - 18, CX + 18, CY + 18,
                               outline="", fill=_mix("#ffffff", 0.85)))

        elif mode == "thinking":
            for i in range(5, 0, -1):
                r = 50 + i * 6
                draw(c.create_oval(CX - r, CY - r, CX + r, CY + r, outline="",
                                   fill=_mix(color, 0.05 * (6 - i))))
            draw(c.create_oval(CX - 44, CY - 44, CX + 44, CY + 44,
                               outline="", fill=_mix(color, 0.4)))
            for k, (r, speed, ext) in enumerate(((84, 220, 100), (68, -300, 70), (54, 420, 50))):
                start = (t * speed) % 360
                for j in range(2):
                    draw(c.create_arc(CX - r, CY - r, CX + r, CY + r,
                                      start=start + j * 180, extent=ext,
                                      style="arc", outline=_mix(color, 1 - k * 0.2), width=4))
            dots = int(t * 3) % 4
            draw(c.create_text(CX, CY, text="•" * dots, fill="#ffffff",
                               font=("Segoe UI", 16, "bold")))

        elif mode == "speaking":
            for w in range(4):
                phase = (t * 1.6 + w / 4.0) % 1.0
                r = 46 + phase * 60
                draw(c.create_oval(CX - r, CY - r, CX + r, CY + r,
                                   outline=_mix(color, 1 - phase), width=3))
            draw(c.create_oval(CX - 46, CY - 46, CX + 46, CY + 46,
                               outline=color, width=3, fill=_mix(color, 0.35)))
            bars = 9
            for b in range(bars):
                x = CX - 32 + b * 8
                amp = 6 + 22 * abs(math.sin(t * 9 + b * 0.9) * math.sin(t * 3.1 + b))
                draw(c.create_line(x, CY - amp, x, CY + amp, fill="#eafff8",
                                   width=4, capstyle="round"))

        c.tag_raise(self.title_id)
        c.itemconfigure(self.label_id, text=LABELS.get(mode, mode), fill=_mix(color, 1))
        heard = snap["heard"]
        c.itemconfigure(self.heard_id, text=f"You: {_short(heard, 70)}" if heard else "")
        c.itemconfigure(self.reply_id, text=_short(snap["reply"]))

        self.root.after(FPS_MS, self._tick)
