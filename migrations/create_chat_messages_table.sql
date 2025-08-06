-- Create chat_messages table for conversation history
CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(50) NOT NULL,
    user_id INTEGER NOT NULL,
    source_type VARCHAR(20) NOT NULL, -- 'website', 'file', 'url'
    role VARCHAR(10) NOT NULL, -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_conversation_id ON chat_messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_user_source ON chat_messages(user_id, source_type);
CREATE INDEX IF NOT EXISTS idx_created_at ON chat_messages(created_at);