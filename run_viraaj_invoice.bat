@echo off
cd /d "%~dp0"
if not exist "viraaj_invoice\Scripts\python.exe" (
    python -m venv viraaj_invoice
    if errorlevel 1 (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo Installing dependencies...
    .\viraaj_invoice\Scripts\python.exe -m pip install --upgrade pip
    .\viraaj_invoice\Scripts\python.exe -m pip install -r requirements.txt
)
start "Viraaj Invoice System" cmd /k "cd /d "%~dp0" && .\viraaj_invoice\Scripts\python.exe app.py"
start "" http://127.0.0.1:5000
