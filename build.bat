@echo off
REM Gera dist\ConversorAudio.exe com o ffmpeg.exe embutido.
REM Antes: coloque ffmpeg.exe nesta pasta (ou em ffmpeg\bin\).
if not exist ffmpeg.exe if not exist ffmpeg\bin\ffmpeg.exe (
  echo ffmpeg.exe nao encontrado. Copie para esta pasta e rode de novo.
  pause
  exit /b 1
)
set FF=ffmpeg.exe
if exist ffmpeg\bin\ffmpeg.exe set FF=ffmpeg\bin\ffmpeg.exe

pip install -r requirements.txt
pyinstaller --noconfirm --onefile --windowed --name ConversorAudio ^
  --add-binary "%FF%;." app.py
echo.
echo Pronto: dist\ConversorAudio.exe
pause
