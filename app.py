"""muskz-downloader: yt-dlp icin basit masaustu arayuzu."""
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# --noconsole exe'de stdout/stderr yoktur; yt-dlp yazmaya calisirsa cokmesin
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import core

try:  # Windows'ta net yazi icin
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:  # noqa: BLE001
    pass

BG, SURFACE, BORDER = "#0b0b0e", "#141418", "#2a2a33"
FG, MUTED = "#f2f2f5", "#9a9aa8"
ACCENT, ACCENT2 = "#8b5cf6", "#a78bfa"
GOOD, BAD = "#4ade80", "#f87171"

APP_TITLE = "muskz downloader"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.sc = max(1.0, self.winfo_fpixels("1i") / 96.0)
        self.geometry(f"{int(920 * self.sc)}x{int(740 * self.sc)}")
        self.minsize(int(780 * self.sc), int(620 * self.sc))
        self.configure(bg=BG)
        self.q = queue.Queue()
        self.info = None
        self.rows = []
        self.busy = False
        self.outdir = os.path.join(os.path.expanduser("~"), "Downloads")
        self._style()
        self._build()
        self.after(100, self._poll)

    # ---------- gorunum ----------
    def _style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure(".", background=BG, foreground=FG, fieldbackground=SURFACE,
                     bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                     font=("Segoe UI", 10))
        st.configure("TFrame", background=BG)
        st.configure("Card.TFrame", background=SURFACE)
        st.configure("TLabel", background=BG, foreground=FG)
        st.configure("Muted.TLabel", foreground=MUTED)
        st.configure("Title.TLabel", font=("Segoe UI Semibold", 11))
        st.configure("Rec.TLabel", background=SURFACE, foreground=ACCENT2,
                     font=("Segoe UI Semibold", 10))
        st.configure("TEntry", fieldbackground=SURFACE, foreground=FG, insertcolor=FG,
                     padding=6)
        st.configure("TCombobox", fieldbackground=SURFACE, background=SURFACE,
                     foreground=FG, arrowcolor=FG, padding=6)
        st.map("TCombobox", fieldbackground=[("readonly", SURFACE)],
               foreground=[("readonly", FG)], selectbackground=[("readonly", SURFACE)],
               selectforeground=[("readonly", FG)])
        self.option_add("*TCombobox*Listbox.background", SURFACE)
        self.option_add("*TCombobox*Listbox.foreground", FG)
        self.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        st.configure("TButton", background=SURFACE, foreground=FG, padding=(14, 7),
                     borderwidth=1)
        st.map("TButton", background=[("active", "#1d1d24"), ("disabled", BG)],
               foreground=[("disabled", MUTED)])
        st.configure("Accent.TButton", background=ACCENT, foreground="white",
                     bordercolor=ACCENT, padding=(18, 8),
                     font=("Segoe UI Semibold", 10))
        st.map("Accent.TButton", background=[("active", ACCENT2), ("disabled", "#3b2d6b")],
               foreground=[("disabled", "#9a8fc0")])
        st.configure("Treeview", background=SURFACE, fieldbackground=SURFACE,
                     foreground=FG, rowheight=int(26 * self.sc), borderwidth=0)
        st.map("Treeview", background=[("selected", ACCENT)],
               foreground=[("selected", "white")])
        st.configure("Treeview.Heading", background=BG, foreground=MUTED,
                     relief="flat", font=("Segoe UI Semibold", 9))
        st.map("Treeview.Heading", background=[("active", BG)])
        st.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=SURFACE,
                     bordercolor=BORDER, lightcolor=ACCENT, darkcolor=ACCENT)
        st.configure("Vertical.TScrollbar", background=SURFACE, troughcolor=BG,
                     arrowcolor=MUTED, bordercolor=BG)

    def _build(self):
        pad = {"padx": 18}
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(18, 6), **pad)
        ttk.Label(top, text="Video / ses indirici", style="Title.TLabel").pack(anchor="w")
        ttk.Label(top, text="YouTube, Instagram, TikTok, X (Twitter) ve yüzlerce site. "
                  "Linki yapıştır, formatı seç, indir.", style="Muted.TLabel").pack(anchor="w")

        row = ttk.Frame(self)
        row.pack(fill="x", pady=(10, 6), **pad)
        self.url = tk.StringVar()
        self.ent = ttk.Entry(row, textvariable=self.url)
        self.ent.pack(side="left", fill="x", expand=True, ipady=3)
        self.ent.bind("<Return>", lambda e: self.analyze())
        self.btn_paste = ttk.Button(row, text="Yapıştır", command=self.paste)
        self.btn_paste.pack(side="left", padx=(8, 0))
        self.btn_an = ttk.Button(row, text="Analiz et", style="Accent.TButton",
                                 command=self.analyze)
        self.btn_an.pack(side="left", padx=(8, 0))

        # bilgi karti
        card = ttk.Frame(self, style="Card.TFrame", padding=12)
        card.pack(fill="x", pady=(8, 6), **pad)
        self.lbl_title = ttk.Label(card, text="Henüz link analiz edilmedi", style="Rec.TLabel",
                                   wraplength=int(840 * self.sc), justify="left")
        self.lbl_title.configure(foreground=FG)
        self.lbl_title.pack(anchor="w")
        self.lbl_meta = ttk.Label(card, text="", style="Muted.TLabel")
        self.lbl_meta.configure(background=SURFACE)
        self.lbl_meta.pack(anchor="w", pady=(2, 0))
        self.lbl_rec = ttk.Label(card, text="", style="Rec.TLabel", wraplength=int(840 * self.sc),
                                 justify="left")
        self.lbl_rec.pack(anchor="w", pady=(8, 0))

        # on ayar
        pr = ttk.Frame(self)
        pr.pack(fill="x", pady=(8, 4), **pad)
        ttk.Label(pr, text="Ne indirelim?").pack(side="left")
        self.preset = tk.StringVar()
        self.cmb = ttk.Combobox(pr, textvariable=self.preset, state="readonly", width=44)
        self.cmb.pack(side="left", padx=(10, 0))
        self.cmb.bind("<<ComboboxSelected>>", self._preset_changed)

        # klasor
        fr = ttk.Frame(self)
        ttk.Label(fr, text="Kayıt klasörü:").pack(side="left")
        self.lbl_dir = ttk.Label(fr, text=self.outdir, style="Muted.TLabel")
        self.lbl_dir.pack(side="left", padx=8)
        ttk.Button(fr, text="Değiştir", command=self.pick_dir).pack(side="right")
        self.btn_open = ttk.Button(fr, text="Klasörü aç", command=self.open_dir)
        self.btn_open.pack(side="right", padx=(0, 8))

        # indir + ilerleme
        bt = ttk.Frame(self)
        self.btn_dl = ttk.Button(bt, text="İndir", style="Accent.TButton",
                                 command=self.start_download, state="disabled")
        self.btn_dl.pack(side="left")
        self.bar = ttk.Progressbar(bt, mode="determinate", maximum=100)
        self.bar.pack(side="left", fill="x", expand=True, padx=(12, 0))
        self.lbl_stat = ttk.Label(self, text="Hazır.", style="Muted.TLabel")
        self.lbl_stat.pack(side="bottom", anchor="w", pady=(2, 14), **pad)
        bt.pack(side="bottom", fill="x", pady=(6, 4), **pad)
        fr.pack(side="bottom", fill="x", pady=(10, 4), **pad)

        # format tablosu
        ttk.Label(self, text="Tüm formatlar (isteğe bağlı: satıra tıklayıp seç)",
                  style="Muted.TLabel").pack(anchor="w", pady=(8, 2), **pad)
        tf = ttk.Frame(self)
        tf.pack(fill="both", expand=True, **pad)
        cols = ("kind", "res", "fps", "ext", "size", "codec", "id")
        heads = ("Tür", "Çözünürlük", "FPS", "Uzantı", "Boyut", "Kodek", "ID")
        widths = (110, 110, 50, 70, 90, 120, 80)
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse")
        for c, h, w in zip(cols, heads, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=int(w * self.sc), anchor="w")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<ButtonRelease-1>", self._row_selected)


    # ---------- olaylar ----------
    def paste(self):
        try:
            self.url.set(self.clipboard_get().strip())
        except tk.TclError:
            pass

    def pick_dir(self):
        d = filedialog.askdirectory(initialdir=self.outdir)
        if d:
            self.outdir = d
            self.lbl_dir.config(text=d)

    def open_dir(self):
        os.makedirs(self.outdir, exist_ok=True)
        os.startfile(self.outdir)

    def status(self, text, color=MUTED):
        self.lbl_stat.config(text=text, foreground=color)

    def analyze(self):
        url = self.url.get().strip()
        if self.busy:
            return
        if not url.lower().startswith(("http://", "https://")):
            self.status("Geçerli bir link yapıştır (http veya https ile başlamalı).", BAD)
            return
        self.busy = True
        self.btn_an.config(state="disabled")
        self.btn_dl.config(state="disabled")
        self.bar.config(value=0)
        self.status("Analiz ediliyor...", ACCENT2)

        def work():
            try:
                self.q.put(("info", core.fetch_info(url)))
            except Exception as e:  # noqa: BLE001
                self.q.put(("error", _clean_err(e)))
        threading.Thread(target=work, daemon=True).start()

    def _show_info(self, info):
        self.info = info
        self.rows = core.list_formats(info)
        self.lbl_title.config(text=info.get("title") or "(başlıksız)")
        meta = [info.get("uploader") or info.get("channel") or "",
                core.fmt_duration(info.get("duration")),
                info.get("extractor_key") or ""]
        self.lbl_meta.config(text="  ·  ".join(x for x in meta if x))
        presets, rec = core.build_presets(info)
        self.lbl_rec.config(text=rec)
        self.cmb.config(values=presets + [core.PRESET_TABLE])
        self.preset.set(presets[0])
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(self.rows):
            self.tree.insert("", "end", iid=str(i),
                             values=(r["kind"], r["res"], r["fps"], r["ext"],
                                     r["size"], r["codec"], r["id"]))
        self.btn_dl.config(state="normal")
        self.status("Hazır. Formatı seç ve İndir'e bas.", GOOD)
        if not core.find_ffmpeg():
            self.status("Uyarı: ffmpeg bulunamadı. MP3 ve video+ses birleştirme çalışmaz "
                        "(README'ye bak).", BAD)

    def _preset_changed(self, _e=None):
        if self.preset.get() != core.PRESET_TABLE:
            self.tree.selection_remove(*self.tree.selection())

    def _row_selected(self, _e=None):
        if self.tree.selection():
            self.preset.set(core.PRESET_TABLE)

    def start_download(self):
        if self.busy or not self.info:
            return
        preset = self.preset.get()
        fid, has_a = None, True
        if preset == core.PRESET_TABLE:
            sel = self.tree.selection()
            if not sel:
                self.status("Tablodan bir satır seç ya da üstten hazır seçenek kullan.", BAD)
                return
            r = self.rows[int(sel[0])]
            fid, has_a = r["id"], r["has_audio"]
            need_ff = r["has_video"] and not r["has_audio"]
        else:
            need_ff = core.needs_ffmpeg(preset)
        if need_ff and not core.find_ffmpeg():
            messagebox.showerror(APP_TITLE, "Bu seçenek için ffmpeg gerekli ve bulunamadı.\n"
                                 "ffmpeg.exe'yi uygulamanın yanına koy ya da PATH'e ekle.")
            return
        url = self.info.get("webpage_url") or self.url.get().strip()
        os.makedirs(self.outdir, exist_ok=True)

        def hook(d):
            self.q.put(("progress", d))
        opts = core.build_opts(preset, self.outdir, fid, has_a, hook)
        self.busy = True
        self.btn_dl.config(state="disabled")
        self.btn_an.config(state="disabled")
        self.bar.config(value=0)
        self.status("İndirme başlıyor...", ACCENT2)

        def work():
            try:
                path = core.download(url, opts)
                self.q.put(("done", path))
            except Exception as e:  # noqa: BLE001
                self.q.put(("error", _clean_err(e)))
        threading.Thread(target=work, daemon=True).start()

    def _poll(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "info":
                    self.busy = False
                    self.btn_an.config(state="normal")
                    self._show_info(val)
                elif kind == "progress":
                    self._progress(val)
                elif kind == "done":
                    self.busy = False
                    self.btn_an.config(state="normal")
                    self.btn_dl.config(state="normal")
                    self.bar.config(value=100)
                    name = os.path.basename(val) if val else ""
                    self.status(f"Bitti: {name}" if name else "Bitti.", GOOD)
                elif kind == "error":
                    self.busy = False
                    self.btn_an.config(state="normal")
                    self.btn_dl.config(state="normal" if self.info else "disabled")
                    self.status(val, BAD)
        except queue.Empty:
            pass
        self.after(100, self._poll)

    def _progress(self, d):
        st = d.get("status")
        if st == "downloading":
            tot = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            if tot:
                self.bar.config(value=done * 100 / tot)
            sp = d.get("speed")
            sp_s = f"{core.fmt_size(sp)}/sn" if sp else ""
            eta = d.get("eta")
            eta_s = f"  ·  kalan {core.fmt_duration(eta)}" if eta else ""
            pct = f"%{done * 100 / tot:.0f}" if tot else ""
            self.status(f"İndiriliyor {pct}  {sp_s}{eta_s}", ACCENT2)
        elif st == "finished":
            self.status("İşleniyor (birleştirme/dönüştürme)...", ACCENT2)


def _clean_err(e):
    msg = str(e)
    msg = msg.replace("ERROR: ", "").strip()
    low = msg.lower()
    if "login" in low or "cookies" in low or "private" in low or "sign in" in low:
        msg += "\n(Bu içerik giriş istiyor; şimdilik sadece herkese açık videolar destekleniyor.)"
    return msg.splitlines()[0][:300] if "\n" not in msg else msg[:400]


def _selftest(url, outdir):
    """Arayuzsuz duman testi: bilgi cek + en kucuk MP4'u indir. Sonuc outdir\\selftest.txt."""
    os.makedirs(outdir, exist_ok=True)
    log = os.path.join(outdir, "selftest.txt")
    try:
        info = core.fetch_info(url)
        presets, _ = core.build_presets(info)
        preset = next((p for p in presets if p.startswith("MP4 ")), presets[0])
        path = core.download(url, core.build_opts(preset, outdir))
        msg = f"OK | {preset} | {path} | {os.path.getsize(path)} bayt"
    except Exception as e:  # noqa: BLE001
        msg = f"HATA | {e}"
    with open(log, "w", encoding="utf-8") as f:
        f.write(msg + "\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "--selftest":
        _selftest(args[1], args[2])
    else:
        app = App()
        if args and args[0].lower().startswith(("http://", "https://")):
            app.url.set(args[0])
            app.after(300, app.analyze)
        app.mainloop()
