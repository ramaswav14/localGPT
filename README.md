# LocalGPT - Your Personal AI Assistant

A local, privacy-focused AI chat system similar to ChatGPT, powered by open-source LLMs through Ollama.

## Features

- 🤖 **Local AI Processing** - All AI processing happens on your machine
- 🔒 **Privacy First** - No data sent to external servers
- 🚀 **Multiple Models** - Support for various open-source LLMs
- 💬 **Real-time Chat** - Web-based chat interface
- ⚡ **Fast Response** - Optimized for local performance
- 🔧 **Extensible** - Ready for MCP server and RAG integration

## Quick Start

### Prerequisites

1. **Install Ollama** - [Download from ollama.ai](https://ollama.ai)
2. **Python 3.8+** - Required for the backend

### Installation

1. **Clone and setup:**
```bash
git clone <your-repo>
cd LocalGPT
pip install -r requirements.txt
```

2. **Start Ollama and pull a model:**
```bash
# Start Ollama service
ollama serve

# In another terminal, pull a model (e.g., Llama 2)
ollama pull llama2
# Or try other models:
# ollama pull mistral
# ollama pull codellama
# ollama pull phi
```

3. **Run the application:**
```bash
python main.py
```

4. **Open your browser** and go to `http://localhost:8000`

## Available Models

The system supports any model available through Ollama. Popular options include:

- **Llama 2** - Meta's open-source model
- **Mistral** - High-performance 7B parameter model
- **Code Llama** - Specialized for code generation
- **Phi-2** - Microsoft's lightweight model
- **Vicuna** - Fine-tuned for chat

## Configuration

Edit `config.py` to customize:
- Default model selection
- Chat parameters (temperature, max tokens)
- System prompts
- UI settings

## Architecture

```
LocalGPT/
├── main.py              # FastAPI application entry point
├── config.py            # Configuration settings
├── models/
│   ├── llm_client.py    # Ollama integration
│   └── chat_manager.py  # Chat session management
├── static/              # Web assets
├── templates/           # HTML templates
└── utils/               # Utility functions
```

## Future Roadmap

### Phase 2: MCP Server Integration
- Model Context Protocol (MCP) server implementation
- Tool calling capabilities
- Function calling support
- Plugin architecture

### Phase 3: RAG (Retrieval-Augmented Generation)
- Document ingestion and processing
- Vector database integration
- Semantic search capabilities
- Company knowledge base training

### Phase 4: Advanced Features
- Multi-modal support (images, documents)
- Fine-tuning capabilities
- Model comparison and evaluation
- Performance monitoring

## Contributing

This project is designed to be easily extensible. Key areas for contribution:
- Model integrations
- UI improvements
- Performance optimizations
- MCP server development
- RAG implementation

## License

MIT License - Feel free to use and modify for your needs.

## Support

For issues and questions:
1. Check the [Ollama documentation](https://ollama.ai/docs)
2. Review the configuration options in `config.py`
3. Check the logs for error messages

---

**Note**: This system requires sufficient computational resources to run LLMs locally. For best performance, ensure you have at least 8GB RAM and a modern CPU/GPU.
