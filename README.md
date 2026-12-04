<div align="center">

<img src="icon.ico" width="72" alt="">

# muskz downloader

**Linki yapıştır, formatı seç, indir.**
YouTube · Instagram · TikTok · X (Twitter) ve yt-dlp'nin desteklediği yüzlerce site.

[**⬇ İndir (Windows .exe)**](https://github.com/mustafakemalz/muskz-downloader/releases/latest)

<img src="assets/screenshot.png" width="720" alt="muskz downloader ekran görüntüsü">

</div>

---

yt-dlp tabanlı basit bir Windows masaüstü indirici. **Analiz et**'e basınca uygulama
videoyu inceler, hangi formatların olduğunu listeler ve ne indireceğini önerir.

## Kullanım

1. `muskz-downloader.exe`'yi aç.
2. Linki yapıştır → **Analiz et**.
3. "Ne indirelim?" listesinden seç:
   - **En iyi kalite (MP4)** – kaynaktaki en yüksek kalite
   - **MP4 720p / 1080p...** – daha küçük dosya, H.264 (her cihazda oynar)
   - **Sadece ses (MP3)** – müzik/podcast için
   - ya da tablodan tek bir format satırı seç (uzman modu)
4. **İndir**. Varsayılan klasör: `İndirilenler`.

Komut satırından link vererek de açılır: `muskz-downloader.exe https://...`

## Gereksinimler (exe'nin çalışması için)

| Ne | Neden | Kurulum |
|---|---|---|
| **ffmpeg** | video+ses birleştirme, MP3 | `winget install Gyan.FFmpeg` (PATH'e girer) |
| **node** veya **deno** | YouTube şifre çözme | `winget install OpenJS.NodeJS.LTS` |

Uygulama açılışta ffmpeg yoksa uyarır. `ffmpeg.exe`'yi exe'nin yanına koymak da yeter.

## Sınırlar

- Sadece herkese açık içerik. Giriş isteyen videolar (özel hesap, bazı Instagram
  gönderileri, "hassas içerik" tweet'leri) şimdilik indirilemez; uygulama hatayı gösterir.
- Siteler sık değişir. İndirme bir gün bozulursa `build.bat`'ı yeniden çalıştır:
  en güncel yt-dlp ile yeni exe üretir.
- Sadece izin verildiği/kendi içeriğin olan medyayı indir; telif ve site kurallarına sen uy.

## Kaynaktan exe üretmek

Python 3.10+ kurulu olmalı.

```
build.bat
```

Sonuç: `dist\muskz-downloader.exe` (tek dosya, ~30 MB).

Doğrulama (arayüzsüz duman testi):

```
muskz-downloader.exe --selftest <link> <klasor>
```

`<klasor>\selftest.txt` içine `OK | ...` ya da `HATA | ...` yazar.

## Dosyalar

- `core.py` – yt-dlp ile bilgi çekme, format önerisi, indirme (arayüzden bağımsız)
- `app.py` – tkinter arayüzü
- `build.bat` – PyInstaller ile exe
- `make_icon.py` – `icon.ico` üretir

Lisans: MIT. yt-dlp (Unlicense) üzerine kuruludur.
