#!/bin/bash

# LocalGPT Startup Script

echo "🚀 Starting LocalGPT..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if requirements are installed
if ! python3 -c "import fastapi" &> /dev/null; then
    echo "📦 Installing Python dependencies..."
    pip3 install -r requirements.txt
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "⚠️  Ollama is not running. Starting Ollama service..."
    echo "   Please ensure Ollama is installed and run: ollama serve"
    echo "   Then run this script again."
    exit 1
fi

echo "✅ Ollama is running"
echo "🌐 Starting LocalGPT server on http://localhost:8000"
echo "   Press Ctrl+C to stop the server"

# Start the server
python3 main.py
