"""
Main FastAPI application for LocalGPT
"""
import asyncio
import json
from typing import List, Dict, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

from config import settings
from models.chat_manager import chat_manager
from models.llm_client import OllamaClient, ChatMessage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main chat interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        async with OllamaClient() as client:
            ollama_healthy = await client.health_check()
            
        return {
            "status": "healthy" if ollama_healthy else "degraded",
            "ollama": "connected" if ollama_healthy else "disconnected",
            "timestamp": asyncio.get_event_loop().time()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "ollama": "disconnected",
            "error": str(e)
        }

@app.get("/api/models")
async def list_models():
    """List available Ollama models"""
    try:
        async with OllamaClient() as client:
            models = await client.list_models()
            
        return {
            "models": models,
            "available_models": settings.AVAILABLE_MODELS,
            "default_model": settings.DEFAULT_MODEL
        }
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")

@app.post("/api/conversations")
async def create_conversation(request: Request):
    """Create a new conversation"""
    try:
        body = await request.json()
        title = body.get("title", "New Chat")
        model = body.get("model", settings.DEFAULT_MODEL)
        
        conversation_id = chat_manager.create_conversation(title=title, model=model)
        
        return {
            "conversation_id": conversation_id,
            "title": title,
            "model": model,
            "message": "Conversation created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create conversation: {str(e)}")

@app.get("/api/conversations")
async def list_conversations():
    """List all conversations"""
    try:
        conversations = chat_manager.list_conversations()
        return {"conversations": conversations}
    except Exception as e:
        logger.error(f"Error listing conversations: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list conversations: {str(e)}")

@app.get("/api/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get a specific conversation"""
    try:
        conversation = chat_manager.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {
            "conversation": {
                "id": conversation.id,
                "title": conversation.title,
                "model": conversation.model,
                "messages": conversation.messages,
                "created_at": conversation.created_at.isoformat(),
                "updated_at": conversation.updated_at.isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get conversation: {str(e)}")

@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation"""
    try:
        success = chat_manager.delete_conversation(conversation_id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete conversation: {str(e)}")

@app.post("/api/conversations/{conversation_id}/clear")
async def clear_conversation(conversation_id: str):
    """Clear all messages from a conversation"""
    try:
        success = chat_manager.clear_conversation(conversation_id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"message": "Conversation cleared successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing conversation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear conversation: {str(e)}")

@app.post("/api/conversations/{conversation_id}/chat")
async def chat(conversation_id: str, request: Request):
    """Send a message and get AI response"""
    try:
        body = await request.json()
        message = body.get("message", "")
        stream = body.get("stream", False)
        
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")
        
        # Check if conversation exists
        conversation = chat_manager.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Generate response
        responses = []
        async for response in chat_manager.generate_response(
            conversation_id=conversation_id,
            user_message=message,
            stream=stream
        ):
            responses.append(response.dict())
        
        if stream:
            return {"responses": responses}
        else:
            # Return the last response for non-streaming
            return responses[-1] if responses else {"error": "No response generated"}
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@app.websocket("/ws/{conversation_id}")
async def websocket_endpoint(websocket: WebSocket, conversation_id: str):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message = message_data.get("message", "")
            if not message:
                continue
            
            # Check if conversation exists
            conversation = chat_manager.get_conversation(conversation_id)
            if not conversation:
                await websocket.send_text(json.dumps({
                    "error": "Conversation not found"
                }))
                continue
            
            # Send typing indicator
            await websocket.send_text(json.dumps({
                "type": "typing",
                "model": conversation.model
            }))
            
            # Generate and stream response
            full_response = ""
            async for response in chat_manager.generate_response(
                conversation_id=conversation_id,
                user_message=message,
                stream=True
            ):
                full_response += response.content
                
                # Send streaming response
                await websocket.send_text(json.dumps({
                    "type": "stream",
                    "content": response.content,
                    "model": response.model
                }))
            
            # Send completion signal
            await websocket.send_text(json.dumps({
                "type": "complete",
                "full_response": full_response,
                "model": conversation.model
            }))
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_text(json.dumps({
                "error": f"WebSocket error: {str(e)}"
            }))
        except Exception as cleanup_error:
            logger.error(f"Error during cleanup: {cleanup_error}")
            pass
        manager.disconnect(websocket)

@app.get("/api/stats")
async def get_stats():
    """Get conversation statistics"""
    try:
        stats = chat_manager.get_conversation_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")

@app.post("/api/conversations/{conversation_id}/export")
async def export_conversation(conversation_id: str):
    """Export a conversation to JSON"""
    try:
        export_data = chat_manager.export_conversation(conversation_id)
        if not export_data:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return JSONResponse(
            content=export_data,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=conversation_{conversation_id}.json"}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting conversation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to export conversation: {str(e)}")

@app.post("/api/conversations/import")
async def import_conversation(request: Request):
    """Import a conversation from JSON"""
    try:
        body = await request.json()
        conversation_data = body.get("conversation_data", "")
        
        if not conversation_data:
            raise HTTPException(status_code=400, detail="Conversation data is required")
        
        conversation_id = chat_manager.import_conversation(conversation_data)
        if not conversation_id:
            raise HTTPException(status_code=400, detail="Invalid conversation data")
        
        return {
            "conversation_id": conversation_id,
            "message": "Conversation imported successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error importing conversation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to import conversation: {str(e)}")

if __name__ == "__main__":
    logger.info(f"Starting LocalGPT server on {settings.HOST}:{settings.PORT}")
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
