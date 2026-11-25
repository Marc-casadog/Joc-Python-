@echo off
cd /d "%~dp0"
"C:\Users\marcc\AppData\Local\Programs\Python\Python314\python.exe" main.py
if errorlevel 1 (
    echo.
    echo El juego no pudo iniciar. Revisa el mensaje anterior.
    pause
)
