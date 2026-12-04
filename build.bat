@echo off
REM muskz-downloader exe yapici. Python 3.10+ gerekir.
REM Kullanim: build.bat   ->  dist\muskz-downloader.exe
setlocal
cd /d "%~dp0"
python -m pip install -U -r requirements.txt pyinstaller || goto :err
if not exist icon.ico python make_icon.py
python -m PyInstaller --noconfirm --clean --onefile --noconsole ^
  --name muskz-downloader --icon icon.ico ^
  --collect-all yt_dlp_ejs --collect-submodules yt_dlp ^
  app.py || goto :err
echo.
echo Bitti: dist\muskz-downloader.exe
exit /b 0
:err
echo HATA: build basarisiz.
exit /b 1
