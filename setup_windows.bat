@echo off
:: Closer AI Setup Script for Windows
:: This script activates the virtual environment and runs the verification script

echo =========================================
echo Closer AI - Windows Setup Script
echo =========================================

:: Check if we're in the correct directory
if not exist "check.py" (
    echo Error: check.py not found!
    echo Please run this script from the closer-ai project root directory.
    pause
    exit /b 1
)

:: Check if virtual environment exists
if not exist "closer_ai_env" (
    echo Creating virtual environment...
    python -m venv closer_ai_env
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
)

:: Activate virtual environment
echo Activating virtual environment...
call closer_ai_env\Scripts\activate.bat

:: Check if activation was successful
if "%VIRTUAL_ENV%"=="" (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

echo Virtual environment activated: %VIRTUAL_ENV%

:: Install/upgrade pip
echo Updating pip...
python -m pip install --upgrade pip

:: Check if requirements.txt exists and install dependencies
if exist "requirements.txt" (
    echo Installing dependencies from requirements.txt...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
    echo Dependencies installed successfully!
) else (
    echo Warning: requirements.txt not found
)

:: Run the verification script
echo Running verification checks...
python check.py

:: Check the result
if %errorlevel% equ 0 (
    echo.
    echo ✅ Setup verification completed successfully!
    echo.
    echo Next steps:
    echo 1. Add your OpenAI API key to .env file
    echo 2. Add Firebase credentials (serviceAccountKey.json)
    echo 3. Run: python setup_firebase.py
    echo 4. Start API: python api/main.py
) else (
    echo.
    echo ❌ Setup verification failed!
    echo Please check the errors above and fix them.
)

echo.
echo To continue working with the project later, run:
echo call closer_ai_env\Scripts\activate.bat

pause