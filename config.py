"""
Configuration settings for LocalGPT
"""
import os
from typing import Dict, Any
from pydantic import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    DEFAULT_MODEL: str = "llama2"
    DEFAULT_TEMPERATURE: float = 0.7
    DEFAULT_MAX_TOKENS: int = 2048
    DEFAULT_TOP_P: float = 0.9
    DEFAULT_TOP_K: int = 40
    
    # Chat Configuration
    MAX_CONVERSATION_LENGTH: int = 50
    SYSTEM_PROMPT: str = """You are a helpful, respectful, and honest AI assistant. 
    Always answer as helpfully as possible, while being safe. 
    Your answers should not include any harmful, unethical, racist, sexist, toxic, dangerous, or illegal content. 
    Please ensure that your responses are socially unbiased and positive in nature.
    
    If a question does not make any sense, or is not factually coherent, explain why instead of answering something that is not correct. 
    If you don't know the answer to a question, say that you don't know."""
    
    # UI Configuration
    APP_TITLE: str = "LocalGPT"
    APP_DESCRIPTION: str = "Your Personal AI Assistant"
    THEME_COLOR: str = "#2563eb"
    
    # Available Models (with descriptions)
    AVAILABLE_MODELS: Dict[str, str] = {
        "llama2": "Meta's Llama 2 - Good general purpose model",
        "mistral": "Mistral AI's 7B model - Fast and efficient",
        "codellama": "Code Llama - Specialized for programming",
        "phi": "Microsoft Phi-2 - Lightweight and fast",
        "vicuna": "Vicuna - Fine-tuned for chat",
        "neural-chat": "Intel's Neural Chat - Optimized for conversation",
        "orca-mini": "Orca Mini - Lightweight conversational model"
    }
    
    # Model-specific configurations
    MODEL_CONFIGS: Dict[str, Dict[str, Any]] = {
        "llama2": {
            "temperature": 0.7,
            "max_tokens": 2048,
            "top_p": 0.9,
            "top_k": 40
        },
        "mistral": {
            "temperature": 0.7,
            "max_tokens": 2048,
            "top_p": 0.9,
            "top_k": 40
        },
        "codellama": {
            "temperature": 0.2,
            "max_tokens": 2048,
            "top_p": 0.95,
            "top_k": 50
        },
        "phi": {
            "temperature": 0.7,
            "max_tokens": 1024,
            "top_p": 0.9,
            "top_k": 40
        }
    }
    
    # Future MCP Server Configuration
    MCP_ENABLED: bool = False
    MCP_PORT: int = 8001
    MCP_HOST: str = "localhost"
    
    # Future RAG Configuration
    RAG_ENABLED: bool = False
    VECTOR_DB_PATH: str = "./vector_db"
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

# Helper function to get model config
def get_model_config(model_name: str) -> Dict[str, Any]:
    """Get configuration for a specific model"""
    base_config = {
        "temperature": settings.DEFAULT_TEMPERATURE,
        "max_tokens": settings.DEFAULT_MAX_TOKENS,
        "top_p": settings.DEFAULT_TOP_P,
        "top_k": settings.DEFAULT_TOP_K
    }
    
    if model_name in settings.MODEL_CONFIGS:
        base_config.update(settings.MODEL_CONFIGS[model_name])
    
    return base_config
