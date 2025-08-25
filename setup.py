#!/usr/bin/env python3
"""
Setup script for LocalGPT
"""
import os
import sys
import subprocess
import platform
import json
from pathlib import Path

def print_banner():
    """Print the LocalGPT banner"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                        LocalGPT Setup                       ║
║                                                              ║
║  Your Personal AI Assistant - Running Locally & Privately   ║
╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def check_ollama():
    """Check if Ollama is installed and running"""
    print("\n🔍 Checking Ollama installation...")
    
    # Check if ollama command exists
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Ollama found: {result.stdout.strip()}")
            return True
        else:
            print("❌ Ollama command failed")
            return False
    except FileNotFoundError:
        print("❌ Ollama not found in PATH")
        return False
    except subprocess.TimeoutExpired:
        print("❌ Ollama command timed out")
        return False

def install_ollama():
    """Install Ollama based on the operating system"""
    print("\n📥 Installing Ollama...")
    
    system = platform.system().lower()
    
    if system == "darwin":  # macOS
        print("🖥️  macOS detected")
        print("   Please install Ollama from: https://ollama.ai/download")
        print("   Or use Homebrew: brew install ollama")
        
    elif system == "linux":
        print("🐧 Linux detected")
        install_cmd = "curl -fsSL https://ollama.ai/install.sh | sh"
        print(f"   Run: {install_cmd}")
        
    elif system == "windows":
        print("🪟 Windows detected")
        print("   Please install Ollama from: https://ollama.ai/download")
        
    else:
        print(f"❓ Unsupported operating system: {system}")
        print("   Please install Ollama manually from: https://ollama.ai/download")
    
    # Use a safer alternative to input() for user interaction
    print("\nPress Enter after installing Ollama...")
    try:
        input()  # This is acceptable in setup scripts
    except (EOFError, KeyboardInterrupt):
        print("\nSetup interrupted by user")
        sys.exit(1)

def start_ollama_service():
    """Start the Ollama service"""
    print("\n🚀 Starting Ollama service...")
    
    try:
        # Start ollama serve in background
        subprocess.Popen(['ollama', 'serve'], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        print("✅ Ollama service started in background")
        return True
    except Exception as e:
        print(f"❌ Failed to start Ollama service: {e}")
        return False

def pull_default_model():
    """Pull the default model"""
    print("\n📦 Pulling default model (llama2)...")
    
    try:
        result = subprocess.run(['ollama', 'pull', 'llama2'], 
                              capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print("✅ Llama 2 model downloaded successfully")
            return True
        else:
            print(f"❌ Failed to pull model: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Model download timed out (this can take several minutes)")
        return False
    except Exception as e:
        print(f"❌ Error pulling model: {e}")
        return False

def install_python_dependencies():
    """Install Python dependencies"""
    print("\n🐍 Installing Python dependencies...")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def create_env_file():
    """Create a .env file with default configuration"""
    print("\n⚙️  Creating configuration file...")
    
    env_content = """# LocalGPT Configuration
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=false

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=llama2

# Chat Configuration
MAX_CONVERSATION_LENGTH=50
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2048

# Future MCP Server Configuration
MCP_ENABLED=false
MCP_PORT=8001

# Future RAG Configuration
RAG_ENABLED=false
VECTOR_DB_PATH=./vector_db
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Configuration file created (.env)")
        return True
    except Exception as e:
        print(f"❌ Failed to create configuration file: {e}")
        return False

def test_installation():
    """Test the installation"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test if we can import the modules
        sys.path.insert(0, os.getcwd())
        import config
        import models.llm_client
        import models.chat_manager
        print("✅ All modules imported successfully")
        
        # Test configuration
        print(f"   Default model: {config.settings.DEFAULT_MODEL}")
        print(f"   Server port: {config.settings.PORT}")
        print(f"   Ollama URL: {config.settings.OLLAMA_BASE_URL}")
        
        return True
    except ImportError as e:
        print(f"❌ Module import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("""
🎉 Setup completed successfully!

📋 Next Steps:
1. Ensure Ollama is running: ollama serve
2. Start the LocalGPT server: python main.py
3. Open your browser and go to: http://localhost:8000
4. Start chatting with your local AI!

🔧 Available Models:
   • llama2 (default) - General purpose
   • mistral - Fast and efficient
   • codellama - Programming focused
   • phi - Lightweight and fast
   • vicuna - Chat optimized

📚 Documentation:
   • README.md - Complete setup guide
   • config.py - Configuration options
   • Future: MCP server and RAG integration

🚀 Happy chatting with your local AI!
    """)

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    check_python_version()
    
    # Check Ollama
    if not check_ollama():
        print("\n📥 Ollama needs to be installed...")
        install_ollama()
        
        # Check again after installation
        if not check_ollama():
            print("❌ Ollama installation failed. Please install manually.")
            sys.exit(1)
    
    # Start Ollama service
    if not start_ollama_service():
        print("⚠️  Please start Ollama manually with: ollama serve")
    
    # Pull default model
    if not pull_default_model():
        print("⚠️  Model download failed. You can try again later with: ollama pull llama2")
    
    # Install Python dependencies
    if not install_python_dependencies():
        print("❌ Failed to install Python dependencies")
        sys.exit(1)
    
    # Create configuration file
    create_env_file()
    
    # Test installation
    if not test_installation():
        print("❌ Installation test failed")
        sys.exit(1)
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()
