# Conversor de Áudio

Programa simples para Windows que baixa o áudio de um vídeo do YouTube e converte para **MP3** ou **WAV**.

## Como usar
1. Abra o `ConversorAudio.exe`.
2. Cole um link do YouTube (botão **Colar**) ou ative **Converter ao copiar** e copie o link com Ctrl+C.
3. Escolha MP3 ou WAV e clique em **Converter**.
4. Os arquivos ficam em `Música\ConversorAudio`.

## Gerar o executável
Requisitos: Python 3.10+ no Windows e um `ffmpeg.exe` (build essentials ou full, de https://www.gyan.dev/ffmpeg/builds/ ou o que você já tem).

1. Copie `ffmpeg.exe` para a pasta do projeto (ou para `ffmpeg\bin\`).
2. Dê dois cliques em `build.bat`.
3. O executável sai em `dist\ConversorAudio.exe`.

O `ffmpeg.exe` não vai no repositório (está no `.gitignore`) para manter o repo leve.

## Aviso
Baixar vídeos pode violar os termos de uso do YouTube. Use apenas conteúdo que você tem direito de baixar.
