@echo off
chcp 65001 >nul

set "PORTABLE_DIR=dist\VideoConverter"

:: 呼び出し元の確認（引数で制御）
if "%1"=="auto" (
    set "AUTO_MODE=1"
) else (
    set "AUTO_MODE=0"
    echo =====================================
    echo   Creating Simple EXE Alternative
    echo =====================================
    echo.
)

if not exist "%PORTABLE_DIR%" (
    echo Error: Portable directory not found. Run build_portable.bat first.
    if "%AUTO_MODE%"=="0" pause
    exit /b 1
)

echo Creating simple executable alternative...

:: Pythonでsimple launcherを作成
echo import os, sys, subprocess > "%PORTABLE_DIR%\simple_launcher.py"
echo. >> "%PORTABLE_DIR%\simple_launcher.py"
echo # Simple launcher for Video Converter >> "%PORTABLE_DIR%\simple_launcher.py"
echo launcher_dir = os.path.dirname(os.path.abspath(__file__)) >> "%PORTABLE_DIR%\simple_launcher.py"
echo venv_python = os.path.join(launcher_dir, "venv", "Scripts", "python.exe") >> "%PORTABLE_DIR%\simple_launcher.py"
echo main_script = os.path.join(launcher_dir, "main.pyw") >> "%PORTABLE_DIR%\simple_launcher.py"
echo. >> "%PORTABLE_DIR%\simple_launcher.py"
echo if not os.path.exists(venv_python): >> "%PORTABLE_DIR%\simple_launcher.py"
echo     print("Error: venv not found") >> "%PORTABLE_DIR%\simple_launcher.py"
echo     input("Press Enter to exit...") >> "%PORTABLE_DIR%\simple_launcher.py"
echo     sys.exit(1) >> "%PORTABLE_DIR%\simple_launcher.py"
echo. >> "%PORTABLE_DIR%\simple_launcher.py"
echo if not os.path.exists(main_script): >> "%PORTABLE_DIR%\simple_launcher.py"
echo     print("Error: main.pyw not found") >> "%PORTABLE_DIR%\simple_launcher.py"
echo     input("Press Enter to exit...") >> "%PORTABLE_DIR%\simple_launcher.py"
echo     sys.exit(1) >> "%PORTABLE_DIR%\simple_launcher.py"
echo. >> "%PORTABLE_DIR%\simple_launcher.py"
echo try: >> "%PORTABLE_DIR%\simple_launcher.py"
echo     subprocess.run([venv_python, main_script], check=True) >> "%PORTABLE_DIR%\simple_launcher.py"
echo except Exception as e: >> "%PORTABLE_DIR%\simple_launcher.py"
echo     print(f"Error: {e}") >> "%PORTABLE_DIR%\simple_launcher.py"
echo     input("Press Enter to exit...") >> "%PORTABLE_DIR%\simple_launcher.py"

:: バッチファイル版のランチャー
echo @echo off > "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo chcp 65001 ^>nul 2^>^&1 >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo. >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo echo Starting Video Converter... >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo. >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo if not exist "venv\Scripts\python.exe" ^( >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     echo Error: Python environment not found >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     echo Please run setup.bat first >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     pause >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     exit /b 1 >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo ^) >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo. >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo if not exist "main.pyw" ^( >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     echo Error: Application not found >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     pause >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo     exit /b 1 >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo ^) >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo. >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"
echo start "" venv\Scripts\pythonw.exe main.pyw >> "%PORTABLE_DIR%\VideoConverter_Simple.bat"

if "%AUTO_MODE%"=="0" (
    echo.
    echo Simple alternatives created:
    echo - %PORTABLE_DIR%\simple_launcher.py
    echo - %PORTABLE_DIR%\VideoConverter_Simple.bat
    echo.
    echo These can be used if PyInstaller EXE creation fails.
    echo.
    pause
)