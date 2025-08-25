"""
Chat Manager for handling conversation sessions
"""
import asyncio
import json
from datetime import datetime
from typing import List, Dict, Optional, AsyncGenerator
from pydantic import BaseModel
import logging

from .llm_client import ChatMessage, ChatResponse, OllamaClient
from config import settings

logger = logging.getLogger(__name__)

class Conversation(BaseModel):
    """Conversation model"""
    id: str
    title: str
    messages: List[ChatMessage]
    model: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class ChatManager:
    """Manages chat conversations and sessions"""
    
    def __init__(self):
        self.conversations: Dict[str, Conversation] = {}
        self.active_conversation_id: Optional[str] = None
        
    def create_conversation(self, title: str = "New Chat", model: str = None) -> str:
        """Create a new conversation"""
        import uuid
        
        conversation_id = str(uuid.uuid4())
        model = model or settings.DEFAULT_MODEL
        
        conversation = Conversation(
            id=conversation_id,
            title=title,
            messages=[],
            model=model,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.conversations[conversation_id] = conversation
        self.active_conversation_id = conversation_id
        
        logger.info(f"Created new conversation: {conversation_id}")
        return conversation_id
    
    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get a conversation by ID"""
        return self.conversations.get(conversation_id)
    
    def get_active_conversation(self) -> Optional[Conversation]:
        """Get the currently active conversation"""
        if self.active_conversation_id:
            return self.conversations.get(self.active_conversation_id)
        return None
    
    def add_message(self, conversation_id: str, role: str, content: str) -> Optional[ChatMessage]:
        """Add a message to a conversation"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            logger.error(f"Conversation {conversation_id} not found")
            return None
        
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat()
        )
        
        conversation.messages.append(message)
        conversation.updated_at = datetime.now()
        
        # Update conversation title if it's the first user message
        if role == "user" and len(conversation.messages) == 1:
            conversation.title = content[:50] + "..." if len(content) > 50 else content
        
        logger.info(f"Added {role} message to conversation {conversation_id}")
        return message
    
    def get_messages(self, conversation_id: str) -> List[ChatMessage]:
        """Get all messages from a conversation"""
        conversation = self.conversations.get(conversation_id)
        if conversation:
            return conversation.messages
        return []
    
    def list_conversations(self) -> List[Dict]:
        """List all conversations with metadata"""
        conversations = []
        for conv in self.conversations.values():
            conversations.append({
                "id": conv.id,
                "title": conv.title,
                "model": conv.model,
                "message_count": len(conv.messages),
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat()
            })
        
        # Sort by most recent
        conversations.sort(key=lambda x: x["updated_at"], reverse=True)
        return conversations
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            
            # If we deleted the active conversation, set a new one
            if self.active_conversation_id == conversation_id:
                if self.conversations:
                    self.active_conversation_id = list(self.conversations.keys())[0]
                else:
                    self.active_conversation_id = None
            
            logger.info(f"Deleted conversation: {conversation_id}")
            return True
        return False
    
    def clear_conversation(self, conversation_id: str) -> bool:
        """Clear all messages from a conversation"""
        conversation = self.conversations.get(conversation_id)
        if conversation:
            conversation.messages = []
            conversation.updated_at = datetime.now()
            logger.info(f"Cleared conversation: {conversation_id}")
            return True
        return False
    
    async def generate_response(
        self,
        conversation_id: str,
        user_message: str,
        stream: bool = False,
        **kwargs
    ) -> AsyncGenerator[ChatResponse, None]:
        """Generate AI response for a conversation"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            logger.error(f"Conversation {conversation_id} not found")
            return
        
        # Add user message
        self.add_message(conversation_id, "user", user_message)
        
        # Get conversation context (last N messages)
        context_messages = conversation.messages[-settings.MAX_CONVERSATION_LENGTH:]
        
        try:
            async with OllamaClient() as client:
                async for response in client.generate_chat_response(
                    messages=context_messages,
                    model=conversation.model,
                    stream=stream,
                    **kwargs
                ):
                    yield response
                
                # Add assistant response to conversation
                if not stream:
                    # For non-streaming, we need to collect the full response
                    full_response = ""
                    async for resp in client.generate_chat_response(
                        messages=context_messages,
                        model=conversation.model,
                        stream=False,
                        **kwargs
                    ):
                        full_response = resp.content
                        break
                    
                    if full_response:
                        self.add_message(conversation_id, "assistant", full_response)
                else:
                    # For streaming, we need to collect the response as it comes
                    full_response = ""
                    async for resp in client.generate_chat_response(
                        messages=context_messages,
                        model=conversation.model,
                        stream=True,
                        **kwargs
                    ):
                        full_response += resp.content
                        yield resp
                    
                    if full_response:
                        self.add_message(conversation_id, "assistant", full_response)
                        
        except Exception as e:
            error_message = f"Error generating response: {str(e)}"
            logger.error(error_message)
            
            # Add error message to conversation
            self.add_message(conversation_id, "assistant", error_message)
            
            yield ChatResponse(
                content=error_message,
                model=conversation.model
            )
    
    def export_conversation(self, conversation_id: str) -> Optional[str]:
        """Export a conversation to JSON"""
        conversation = self.conversations.get(conversation_id)
        if conversation:
            return conversation.json()
        return None
    
    def import_conversation(self, conversation_data: str) -> Optional[str]:
        """Import a conversation from JSON"""
        try:
            data = json.loads(conversation_data)
            conversation = Conversation(**data)
            
            # Generate new ID to avoid conflicts
            import uuid
            conversation.id = str(uuid.uuid4())
            conversation.created_at = datetime.now()
            conversation.updated_at = datetime.now()
            
            self.conversations[conversation.id] = conversation
            logger.info(f"Imported conversation: {conversation.id}")
            return conversation.id
            
        except Exception as e:
            logger.error(f"Error importing conversation: {e}")
            return None
    
    def get_conversation_stats(self) -> Dict:
        """Get statistics about all conversations"""
        total_conversations = len(self.conversations)
        total_messages = sum(len(conv.messages) for conv in self.conversations.values())
        
        model_usage = {}
        for conv in self.conversations.values():
            model_usage[conv.model] = model_usage.get(conv.model, 0) + 1
        
        return {
            "total_conversations": total_conversations,
            "total_messages": total_messages,
            "model_usage": model_usage,
            "active_conversation_id": self.active_conversation_id
        }

# Global chat manager instance
chat_manager = ChatManager()
