$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
py -3.12 -m venv .venv
if ($LASTEXITCODE) { throw 'Instale Python 3.12 no computador de compilação.' }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'Falha nas dependências' }
& .\.venv\Scripts\python.exe -m PyInstaller --noconfirm --windowed --onedir --name JARVIS --add-data 'personality.txt;.' app.py
if ($LASTEXITCODE) { throw 'Falha na compilação' }
