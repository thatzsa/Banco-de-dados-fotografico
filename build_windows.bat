@echo off
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --windowed --name PhotoArchive --collect-all customtkinter run.py
echo.
echo Build concluido. Veja a pasta dist\PhotoArchive.
pause
