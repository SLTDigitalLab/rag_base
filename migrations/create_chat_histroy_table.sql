CREATE TABLE IF NOT EXISTS chat_history (
    chat_session_id VARCHAR(255) PRIMARY KEY,
    queries JSONB DEFAULT '[]'::jsonb,
    responses JSONB DEFAULT '[]'::jsonb,
    status VARCHAR(10) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW()
);