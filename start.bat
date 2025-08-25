@echo off
REM LocalGPT Startup Script for Windows

echo 🚀 Starting LocalGPT...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing Python dependencies...
    pip install -r requirements.txt
)

REM Check if Ollama is running
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Ollama is not running. 
    echo Please ensure Ollama is installed and run: ollama serve
    echo Then run this script again.
    pause
    exit /b 1
)

echo ✅ Ollama is running
echo 🌐 Starting LocalGPT server on http://localhost:8000
echo    Press Ctrl+C to stop the server

REM Start the server
python main.py

pause
