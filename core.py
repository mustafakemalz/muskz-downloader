"""muskz-downloader cekirdegi: yt-dlp ile bilgi cekme, format onerisi, indirme.
Arayuzden bagimsiz; app.py bunu kullanir."""
import os
import shutil
import sys

import yt_dlp

HEIGHTS = (2160, 1440, 1080, 720, 480, 360)

PRESET_BEST = "En iyi kalite (MP4)"
PRESET_MP3 = "Sadece ses (MP3)"
PRESET_M4A = "Sadece ses (orijinal, M4A/OPUS)"
PRESET_TABLE = "Tablodan seçtiğim format"


def find_ffmpeg():
    """ffmpeg yolu: exe'nin yani > PATH. Bulamazsa None."""
    base = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__)
    for name in ("ffmpeg.exe", "ffmpeg"):
        p = os.path.join(base, name)
        if os.path.isfile(p):
            return p
    return shutil.which("ffmpeg")


def js_runtimes():
    """YouTube icin JS calistirici (node veya deno) gerekli; PATH'te varsa yt-dlp'ye ver."""
    rt = {}
    for name in ("deno", "node"):
        p = shutil.which(name)
        if p:
            rt[name] = {"path": p}
    return rt


class _QuietLogger:
    def debug(self, msg): pass
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass


def fetch_info(url):
    opts = {"quiet": True, "no_warnings": True, "noplaylist": True,
            "logger": _QuietLogger(), "skip_download": True,
            "socket_timeout": 20, "js_runtimes": js_runtimes()}
    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.extract_info(url, download=False)


def _size(f):
    return f.get("filesize") or f.get("filesize_approx") or 0


def fmt_size(n):
    if not n:
        return "?"
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def fmt_duration(sec):
    if not sec:
        return "?"
    sec = int(sec)
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def list_formats(info):
    """Tabloda gosterilecek formatlar (storyboard vs. atilir)."""
    rows = []
    for f in info.get("formats") or []:
        v = f.get("vcodec") not in (None, "none")
        a = f.get("acodec") not in (None, "none")
        if f.get("ext") == "mhtml" or (not v and not a):
            continue
        if v and a:
            kind = "Video+Ses"
        elif v:
            kind = "Sadece video"
        else:
            kind = "Sadece ses"
        h = f.get("height") or 0
        res = f"{f.get('width') or '?'}x{h}" if v and h else ("-" if not v else "?")
        codec = (f.get("vcodec") if v else f.get("acodec")) or ""
        rows.append({
            "id": str(f.get("format_id")),
            "kind": kind,
            "res": res,
            "fps": str(int(f["fps"])) if f.get("fps") else "-",
            "ext": f.get("ext") or "?",
            "size": fmt_size(_size(f)),
            "codec": codec.split(".")[0],
            "has_audio": a,
            "has_video": v,
            "height": h,
            "abr": f.get("abr") or 0,
            "tbr": f.get("tbr") or 0,
        })
    # video once (yuksek -> dusuk), sonra ses
    rows.sort(key=lambda r: (not r["has_video"], -r["height"], -(r["tbr"] or 0)))
    return rows


def available_heights(info):
    hs = {f.get("height") for f in info.get("formats") or []
          if f.get("vcodec") not in (None, "none") and f.get("height")}
    return sorted(hs, reverse=True)


def build_presets(info):
    """Combobox icin on ayar listesi + oneri metni."""
    heights = available_heights(info)
    has_video = bool(heights)
    presets = []
    if has_video:
        presets.append(PRESET_BEST)
        top = heights[0]
        avc = [f.get("height") or 0 for f in info.get("formats") or []
               if str(f.get("vcodec") or "").startswith("avc1")]
        lim = max(avc) if avc else top  # H.264 olan en yuksek cozunurluk
        for h in HEIGHTS:
            if h < top and h <= lim:
                presets.append(f"MP4 {h}p (daha küçük dosya)")
    presets += [PRESET_MP3, PRESET_M4A]
    if has_video:
        rec = f"Önerilen: {PRESET_BEST} (kaynakta en yüksek {heights[0]}p). Telefona/WhatsApp'a atacaksan 720p seç."
    else:
        rec = f"Önerilen: {PRESET_MP3} (bu linkte video görünmüyor, sadece ses var)."
    return presets, rec


def build_opts(preset, outdir, format_id=None, has_audio=True, hook=None):
    """Secime gore yt-dlp ayarlari."""
    opts = {
        "outtmpl": os.path.join(outdir, "%(title).120B [%(id)s]%(height& {}p|)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "logger": _QuietLogger(),
        "windowsfilenames": True,
        "merge_output_format": "mp4",
        "socket_timeout": 20,
        "retries": 5,
        "js_runtimes": js_runtimes(),
        "progress_hooks": [hook] if hook else [],
    }
    ff = find_ffmpeg()
    if ff:
        opts["ffmpeg_location"] = ff

    if preset == PRESET_TABLE and format_id:
        opts["format"] = format_id if has_audio else f"{format_id}+bestaudio/best"
    elif preset == PRESET_MP3:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3", "preferredquality": "192"}]
    elif preset == PRESET_M4A:
        opts["format"] = "bestaudio/best"
    elif preset.startswith("MP4 ") and preset[4:].split("p")[0].isdigit():
        h = int(preset[4:].split("p")[0])
        # H.264 (avc1) once: Windows/telefon her yerde oynatir
        opts["format"] = (f"bv*[height<={h}][vcodec^=avc1]+ba[ext=m4a]/"
                          f"bv*[height<={h}][ext=mp4]+ba[ext=m4a]/"
                          f"bv*[height<={h}]+ba/b[height<={h}]/b")
    else:  # en iyi
        opts["format"] = "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b"
    return opts


def needs_ffmpeg(preset, has_audio=True, has_video=True):
    if preset == PRESET_M4A:
        return False
    if preset == PRESET_TABLE:
        return not (has_audio and has_video) and has_video  # video-only + ses birlestirme
    return True


def download(url, opts):
    """Indirir, son dosya yolunu dondurur."""
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        try:
            path = ydl.prepare_filename(info)
            reqs = info.get("requested_downloads") or []
            if reqs and reqs[0].get("filepath"):
                path = reqs[0]["filepath"]
            return path
        except Exception:
            return None
