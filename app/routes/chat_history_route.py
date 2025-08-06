from fastapi import APIRouter, HTTPException, Query
import traceback
import uuid
from typing import List
from datetime import datetime
from app.db.supabase_db import supabase
from app.utils import WebsiteChatbot, QdrantIndexer
from app.models import ChatHistoryRequest, ChatHistoryResponse, ChatMessage

router = APIRouter()

indexer = QdrantIndexer()
chatbot = WebsiteChatbot()

def generate_conversation_id() -> str:
    """Generate unique conversation ID"""
    return f"conv_{uuid.uuid4().hex[:12]}"

def get_conversation_history(conversation_id: str, limit: int = 5) -> List[ChatMessage]:
    """Get last N messages from conversation"""
    try:
        response = supabase.table("chat_messages").select("role, content, created_at").eq("conversation_id", conversation_id).order("created_at", desc=True).limit(limit).execute()
        
        messages = []
        for msg in reversed(response.data):  # Reverse to get chronological order
            messages.append(ChatMessage(
                role=msg["role"],
                content=msg["content"],
                timestamp=msg["created_at"]
            ))
        return messages
    except Exception as e:
        print(f"Error getting conversation history: {e}")
        return []

def save_message(conversation_id: str, user_id: int, source_type: str, role: str, content: str):
    """Save message to conversation history"""
    try:
        supabase.table("chat_messages").insert({
            "conversation_id": conversation_id,
            "user_id": user_id,
            "source_type": source_type,
            "role": role,
            "content": content,
            "created_at": datetime.utcnow().isoformat()
        }).execute()
    except Exception as e:
        print(f"Error saving message: {e}")

@router.post("/chat-history/{user_id}", response_model=ChatHistoryResponse)
async def chat_with_history(
    user_id: int, 
    request: ChatHistoryRequest, 
    source_type: str = Query("website")
):
    """Chat with conversation history and source-scoped context"""
    try:
        # Get or create conversation ID
        conversation_id = request.conversation_id or generate_conversation_id()
        
        # Get conversation history (last 5 messages)
        history = get_conversation_history(conversation_id, limit=5)
        
        # Search for relevant content
        results = indexer.search(request.message, user_id, k=3)
        
        if not results:
            answer = "No relevant information found."
            sources = []
        else:
            # Prepare context with history
            context_parts = []
            for result in results:
                context_parts.append(f"Text: {result['text_snippet']}\nSummary: {result['summary']}\nURL: {result['url']}")
            
            context = "\n\n---\n\n".join(context_parts)
            
            # Add conversation history to context
            if history:
                history_text = "\n".join([f"{msg.role}: {msg.content}" for msg in history])
                context = f"Previous conversation:\n{history_text}\n\nRelevant content:\n{context}"
            
            # Generate answer with history context
            answer = chatbot.generate_answer(request.message, user_id, source_type)
            sources = [result['url'] for result in results if result.get('url')]
        
        # Save user message
        save_message(conversation_id, user_id, source_type, "user", request.message)
        
        # Save assistant response
        save_message(conversation_id, user_id, source_type, "assistant", answer)
        
        # Update message count in user_documents
        response = supabase.table("user_documents").select("messages_count").eq("user_id", user_id).execute()
        existing_messages = response.data[0]["messages_count"] if response.data else 0
        updated_count = existing_messages + 1

        if existing_messages > 50:
            raise HTTPException(status_code=429,detail="Reached your free tier limit")
        if response.data:
            supabase.table("user_documents").update({"messages_count": updated_count}).eq("user_id", user_id).execute()
        else:
            supabase.table("user_documents").insert({"user_id": user_id, "messages_count": updated_count}).execute()
        
        return ChatHistoryResponse(
            answer=answer,
            conversation_id=conversation_id,
            sources=sources,
            message_count=len(history) + 2  # +2 for current user message and assistant response
        )
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error in chat with history: {str(e)}")

@router.get("/conversations/{user_id}")
async def get_user_conversations(user_id: int, source_type: str = Query("website")):
    """Get all conversations for a user by source type"""
    try:
        response = supabase.table("chat_messages").select("conversation_id, created_at").eq("user_id", user_id).order("created_at", desc=True).execute()
        
        # Get unique conversation IDs
        conversations = {}
        for msg in response.data:
            conv_id = msg["conversation_id"]
            if conv_id not in conversations:
                conversations[conv_id] = msg["created_at"]
        
        return {
            "conversations": [
                {"conversation_id": conv_id, "last_message": timestamp}
                for conv_id, timestamp in conversations.items()
            ]
        }
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error getting conversations: {str(e)}")

@router.delete("/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation and all its messages"""
    try:
        supabase.table("chat_messages").delete().eq("conversation_id", conversation_id).execute()
        return {"status": "success", "message": f"Conversation {conversation_id} deleted"}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error deleting conversation: {str(e)}")