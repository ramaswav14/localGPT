"""
LLM Client for Ollama integration
"""
import json
import asyncio
import aiohttp
from typing import Dict, List, Optional, AsyncGenerator
from pydantic import BaseModel
import logging

from config import settings, get_model_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatMessage(BaseModel):
    """Chat message model"""
    role: str
    content: str
    timestamp: Optional[str] = None

class ChatResponse(BaseModel):
    """Chat response model"""
    content: str
    model: str
    usage: Optional[Dict] = None
    finish_reason: Optional[str] = None

class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def _make_request(self, endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
        """Make HTTP request to Ollama API"""
        if not self.session:
            raise RuntimeError("Client not initialized. Use async context manager.")
            
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                async with self.session.get(url) as response:
                    return await response.json()
            elif method == "POST":
                async with self.session.post(url, json=data) as response:
                    return await response.json()
        except aiohttp.ClientError as e:
            logger.error(f"Error making request to {url}: {e}")
            raise
    
    async def list_models(self) -> List[Dict]:
        """List available models"""
        try:
            response = await self._make_request("/api/tags")
            return response.get("models", [])
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    async def check_model_available(self, model_name: str) -> bool:
        """Check if a specific model is available"""
        try:
            models = await self.list_models()
            return any(model["name"] == model_name for model in models)
        except Exception as e:
            logger.error(f"Error checking model availability: {e}")
            return False
    
    async def generate_chat_response(
        self,
        messages: List[ChatMessage],
        model: str = None,
        stream: bool = False,
        **kwargs
    ) -> AsyncGenerator[ChatResponse, None]:
        """Generate chat response from Ollama"""
        
        model = model or settings.DEFAULT_MODEL
        model_config = get_model_config(model)
        
        # Merge with provided kwargs
        model_config.update(kwargs)
        
        # Format messages for Ollama
        ollama_messages = []
        for msg in messages:
            if msg.role == "system":
                # Ollama doesn't support system messages directly, prepend to first user message
                continue
            elif msg.role == "assistant":
                ollama_messages.append({"role": "assistant", "content": msg.content})
            elif msg.role == "user":
                content = msg.content
                # Prepend system prompt if this is the first user message
                if not any(m["role"] == "user" for m in ollama_messages):
                    content = f"{settings.SYSTEM_PROMPT}\n\n{content}"
                ollama_messages.append({"role": "user", "content": content})
        
        # Prepare request payload
        payload = {
            "model": model,
            "messages": ollama_messages,
            "stream": stream,
            **model_config
        }
        
        try:
            if stream:
                # Streaming response
                async with self.session.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    async for line in response.content:
                        if line:
                            try:
                                data = json.loads(line.decode('utf-8'))
                                if data.get("done", False):
                                    break
                                
                                content = data.get("message", {}).get("content", "")
                                if content:
                                    yield ChatResponse(
                                        content=content,
                                        model=model,
                                        finish_reason=data.get("done_reason")
                                    )
                            except json.JSONDecodeError:
                                continue
            else:
                # Non-streaming response
                response = await self._make_request("/api/chat", method="POST", data=payload)
                
                content = response.get("message", {}).get("content", "")
                yield ChatResponse(
                    content=content,
                    model=model,
                    usage=response.get("usage"),
                    finish_reason=response.get("done_reason")
                )
                
        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            yield ChatResponse(
                content=f"Error: Unable to generate response. {str(e)}",
                model=model
            )
    
    async def generate_text(
        self,
        prompt: str,
        model: str = None,
        **kwargs
    ) -> str:
        """Generate text from a prompt"""
        model = model or settings.DEFAULT_MODEL
        model_config = get_model_config(model)
        model_config.update(kwargs)
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            **model_config
        }
        
        try:
            response = await self._make_request("/api/generate", method="POST", data=payload)
            return response.get("response", "")
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            return f"Error: Unable to generate text. {str(e)}"
    
    async def get_model_info(self, model: str) -> Dict:
        """Get information about a specific model"""
        try:
            payload = {"name": model}
            response = await self._make_request("/api/show", method="POST", data=payload)
            return response
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return {}
    
    async def health_check(self) -> bool:
        """Check if Ollama service is healthy"""
        try:
            response = await self._make_request("/api/tags")
            return True
        except Exception:
            return False

# Convenience function for quick usage
async def get_ollama_client() -> OllamaClient:
    """Get an Ollama client instance"""
    return OllamaClient()
