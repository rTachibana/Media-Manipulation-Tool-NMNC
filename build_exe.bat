@echo off
echo Building No Music No Code...
pyinstaller --noconfirm --onedir --windowed --name "NoMusicNoCode" ^
    --collect-all customtkinter ^
    --collect-all soundcard ^
    --collect-all selenium ^
    --hidden-import "pynput.keyboard._win32" ^
    --hidden-import "pynput.mouse._win32" ^
    main.py

echo Build complete. Check dist/NoMusicNoCode folder.
pause
