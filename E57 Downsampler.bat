@echo off
chcp 65001 >nul 2>&1
title E57 Point Cloud Downsampler

:: ══════════════════════════════════════════════════════════
::  Questo file è l'unico che l'utente deve aprire.
::  Si occupa di tutto: controllo Python, installazione
::  dipendenze, e avvio dell'interfaccia grafica.
:: ══════════════════════════════════════════════════════════

:: Vai nella cartella dove si trova questo file
cd /d "%~dp0"

:: ── Cerca Python ─────────────────────────────────────────
:: Prova prima "python", poi "python3", poi il percorso tipico
set PYTHON_CMD=

where python >nul 2>&1
if %errorlevel% equ 0 (
    :: Verifica che sia Python 3 e non il launcher di Windows Store
    python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python
        goto :python_found
    )
)

where python3 >nul 2>&1
if %errorlevel% equ 0 (
    python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python3
        goto :python_found
    )
)

:: Prova percorsi comuni di installazione Python su Windows
for %%P in (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "C:\Python313\python.exe"
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
) do (
    if exist %%P (
        %%P -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
        if %errorlevel% equ 0 (
            set PYTHON_CMD=%%P
            goto :python_found
        )
    )
)

:: Python non trovato
echo.
echo ══════════════════════════════════════════════════════════
echo   Python non trovato!
echo ══════════════════════════════════════════════════════════
echo.
echo   Questo programma richiede Python 3.10 o superiore.
echo.
echo   Come installarlo:
echo   1. Apri il browser e vai su https://www.python.org/downloads/
echo   2. Clicca "Download Python 3.x.x"
echo   3. Apri il file scaricato
echo   4. IMPORTANTE: spunta "Add Python to PATH" in basso!
echo   5. Clicca "Install Now"
echo   6. Al termine, RIAVVIA il computer
echo   7. Riprova facendo doppio click su questo file
echo.
echo   Per maggiori dettagli leggi il file LEGGIMI.txt
echo.
pause
exit /b 1

:python_found
echo.
echo ══════════════════════════════════════════════════════════
echo   E57 Point Cloud Downsampler
echo ══════════════════════════════════════════════════════════
echo.
echo   Python trovato: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

:: ── Prima esecuzione: crea venv e installa dipendenze ────
if not exist ".venv\Scripts\python.exe" (
    echo   Prima esecuzione — installazione in corso...
    echo   Questo passaggio avviene solo la prima volta.
    echo   Potrebbe richiedere 2-5 minuti.
    echo.

    echo   [1/3] Creazione ambiente virtuale...
    %PYTHON_CMD% -m venv .venv
    if %errorlevel% neq 0 (
        echo.
        echo   ❌ Errore nella creazione dell'ambiente virtuale.
        echo      Consulta il file LEGGIMI.txt per la risoluzione.
        pause
        exit /b 1
    )
    echo         OK
    echo.

    echo   [2/3] Aggiornamento pip...
    .venv\Scripts\python.exe -m pip install --upgrade pip >nul 2>&1
    echo         OK
    echo.

    echo   [3/3] Installazione librerie...
    echo         (pye57, open3d, numpy, laspy — scarica circa 200MB)
    echo.
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo.
        echo   ❌ Errore nell'installazione delle librerie.
        echo.
        echo   Cause possibili:
        echo   - Nessuna connessione internet
        echo   - Antivirus che blocca pip
        echo   - Visual C++ Build Tools mancanti (serve per pye57)
        echo.
        echo   Consulta LEGGIMI.txt per i dettagli.
        echo.
        :: Rimuovi il venv incompleto per ritentare al prossimo avvio
        rmdir /s /q .venv >nul 2>&1
        pause
        exit /b 1
    )

    echo.
    echo   ✔ Installazione completata!
    echo.
    echo ══════════════════════════════════════════════════════════
    echo.
)

:: ── Avvio applicazione ───────────────────────────────────
:: Usa pythonw per non mostrare il terminale.
:: Se fallisce (es. errore di import), ritenta con python per mostrare l'errore.
echo   Avvio in corso...
echo.

.venv\Scripts\pythonw.exe gui.py 2>nul
if %errorlevel% neq 0 (
    echo   Si è verificato un problema. Riavvio con log degli errori...
    echo.
    .venv\Scripts\python.exe gui.py
    echo.
    pause
)
