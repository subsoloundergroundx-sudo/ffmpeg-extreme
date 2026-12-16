import os
import re
import sys
import queue
import threading
import subprocess
import tkinter as tk
from tkinter import ttk

import yt_dlp

YT_RE = re.compile(r"^https?://(www\.|m\.)?(youtube\.com/|youtu\.be/)\S+", re.I)
BASE = sys._MEIPASS if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.expanduser("~"), "Music", "ConversorAudio")
BG, CARD, TEXT, MUTED, ACCENT = "#f5f5f7", "#ffffff", "#1d1d1f", "#86868b", "#0071e3"


def ffmpeg_dir():
    for c in (BASE, os.path.join(BASE, "ffmpeg"), os.path.join(BASE, "ffmpeg", "bin")):
        if os.path.isfile(os.path.join(c, "ffmpeg.exe")):
            return c
    return None


def convert(url, fmt, q):
    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            if total:
                q.put(("progress", d["downloaded_bytes"] / total * 90))
        elif d["status"] == "finished":
            q.put(("progress", 92))
            q.put(("status", "Convertendo..."))

    os.makedirs(OUT, exist_ok=True)
    opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(OUT, "%(title)s.%(ext)s"),
        "ffmpeg_location": ffmpeg_dir(),
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": fmt, "preferredquality": "0"}],
        "progress_hooks": [hook],
        "quiet": True,
        "no_warnings": True,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        q.put(("done", f"Pronto: {info.get('title', '')}"))
    except Exception as e:
        q.put(("error", str(e)))


class App:
    def __init__(self, root):
        self.root = root
        self.q = queue.Queue()
        self.busy = False
        self.last = ""
        self.fmt = tk.StringVar(value="mp3")
        self.watch = tk.BooleanVar(value=False)

        root.title("Conversor de Áudio")
        root.geometry("460x440")
        root.configure(bg=BG)
        root.resizable(False, False)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Accent.TButton", background=ACCENT, foreground="white",
                        borderwidth=0, focusthickness=0, padding=(14, 8), font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("disabled", "#a9cdf5"), ("active", "#005bb5")])
        style.configure("Soft.TButton", background=CARD, foreground=TEXT, borderwidth=0,
                        focusthickness=0, padding=(10, 6), font=("Segoe UI", 9))
        style.map("Soft.TButton", background=[("active", "#e8e8ed")])
        style.configure("Blue.Horizontal.TProgressbar", background=ACCENT, troughcolor="#e8e8ed", borderwidth=0)

        tk.Label(root, text="Conversor de Áudio", font=("Segoe UI", 18, "bold"),
                 fg=TEXT, bg=BG).pack(pady=(22, 2))
        tk.Label(root, text="YouTube → MP3 ou WAV", font=("Segoe UI", 10),
                 fg=MUTED, bg=BG).pack(pady=(0, 16))

        card = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground="#d2d2d7")
        card.pack(padx=28, fill="x", ipady=14)

        linha = tk.Frame(card, bg=CARD)
        linha.pack(fill="x", padx=16, pady=(6, 10))
        self.entry = tk.Entry(linha, font=("Segoe UI", 10), relief="flat", bg="#f5f5f7",
                              fg=TEXT, insertbackground=TEXT, highlightthickness=1,
                              highlightbackground="#d2d2d7")
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        ttk.Button(linha, text="Colar", style="Soft.TButton", command=self.colar).pack(side="left", padx=(8, 0))

        opc = tk.Frame(card, bg=CARD)
        opc.pack(fill="x", padx=16, pady=4)
        for txt, val in (("MP3", "mp3"), ("WAV", "wav")):
            tk.Radiobutton(opc, text=txt, value=val, variable=self.fmt, font=("Segoe UI", 10),
                           bg=CARD, fg=TEXT, activebackground=CARD, selectcolor=CARD).pack(side="left", padx=(0, 16))
        tk.Checkbutton(opc, text="Converter ao copiar (Ctrl+C)", variable=self.watch, font=("Segoe UI", 9),
                       bg=CARD, fg=TEXT, activebackground=CARD, selectcolor=CARD).pack(side="right")

        self.btn = ttk.Button(card, text="Converter", style="Accent.TButton", command=self.iniciar)
        self.btn.pack(padx=16, fill="x", pady=(10, 0))

        self.bar = ttk.Progressbar(root, length=400, style="Blue.Horizontal.TProgressbar")
        self.bar.pack(pady=(20, 6))
        self.status = tk.Label(root, text="Pronto.", font=("Segoe UI", 9), fg=MUTED, bg=BG,
                               wraplength=400)
        self.status.pack()
        ttk.Button(root, text="Abrir pasta de músicas", style="Soft.TButton",
                   command=self.abrir_pasta).pack(pady=14)

        root.after(100, self.poll_queue)
        root.after(800, self.poll_clipboard)

    def colar(self):
        try:
            self.entry.delete(0, "end")
            self.entry.insert(0, self.root.clipboard_get().strip())
        except tk.TclError:
            self.status.config(text="A área de transferência está vazia.")

    def iniciar(self):
        url = self.entry.get().strip()
        if self.busy:
            self.status.config(text="Aguarde a conversão atual.")
            return
        if not YT_RE.match(url):
            self.status.config(text="Cole um link válido do YouTube.")
            return
        if not ffmpeg_dir():
            self.status.config(text="ffmpeg.exe não encontrado na pasta do programa.")
            return
        self.busy = True
        self.bar["value"] = 0
        self.btn.config(state="disabled")
        self.status.config(text="Iniciando...")
        threading.Thread(target=convert, args=(url, self.fmt.get(), self.q), daemon=True).start()

    def poll_queue(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "progress":
                    self.bar["value"] = val
                elif kind == "status":
                    self.status.config(text=val)
                elif kind == "done":
                    self.terminar(val, True)
                elif kind == "error":
                    self.terminar(val, False)
        except queue.Empty:
            pass
        self.root.after(100, self.poll_queue)

    def terminar(self, msg, ok):
        self.busy = False
        self.bar["value"] = 100 if ok else 0
        self.status.config(text=msg if ok else f"Erro: {msg[:150]}")
        self.btn.config(state="normal")

    def poll_clipboard(self):
        if self.watch.get() and not self.busy:
            try:
                t = self.root.clipboard_get().strip()
            except tk.TclError:
                t = ""
            if t != self.last and YT_RE.match(t):
                self.last = t
                self.entry.delete(0, "end")
                self.entry.insert(0, t)
                self.iniciar()
        self.root.after(800, self.poll_clipboard)

    def abrir_pasta(self):
        os.makedirs(OUT, exist_ok=True)
        os.startfile(OUT)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
