from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: Optional[datetime] = None

class ChatHistoryRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatHistoryResponse(BaseModel):
    answer: str
    conversation_id: str
    sources: List[str]
    message_count: int