CREATE_CHAT_HISTORY_TABLE = """
        CREATE TABLE IF NOT EXISTS chat_history (
            chat_session_id VARCHAR(255) ,
            user_id VARCHAR(255) NOT NULL,
            queries JSONB DEFAULT '[]'::jsonb,  -- List of queries
            responses JSONB DEFAULT '[]'::jsonb,  -- List of responses
            status VARCHAR(10) DEFAULT 'active',  -- Status field (active/deactivate)
            created_at TIMESTAMPTZ DEFAULT NOW(),
            PRIMARY KEY (chat_session_id, user_id)  -- Composite Primary Key
        );
        """
CREATE_STRANGER_QUERY_TABLE = """
            CREATE TABLE IF NOT EXISTS stranger_query (
                id SERIAL PRIMARY KEY,
                query VARCHAR(255) NOT NULL,
                status VARCHAR(50) DEFAULT 'stranger',
                created_at TIMESTAMPTZ DEFAULT NOW()
            );
        """
RETRIEVE_STRANGER_QUERIES = """
        SELECT query FROM stranger_query WHERE status = 'stranger';
    """
UPDATE_STRANGER_QUERY = """
        INSERT INTO stranger_query (query, status)
        VALUES (%s, %s)
    """
UPDATE_STRANGER_QUERIES_STATUS = """
        UPDATE stranger_query SET status = 'introduced' WHERE status = 'stranger'
    """
RETRIEVE_CHAT = """
    SELECT chat_session_id, user_id, queries, responses, created_at
    FROM chat_history
    WHERE user_id = %s AND chat_session_id = %s AND status = 'active'
    ORDER BY created_at DESC
    LIMIT 5;
    """
RETRIEVE_CHAT_LIST = """
    SELECT chat_session_id, user_id, queries, responses, created_at
    FROM chat_history
    WHERE user_id = %s AND status = 'active'
    ORDER BY created_at DESC;
    """

CLEAR_CHAT_LIST = """
    UPDATE chat_history 
    SET status = 'deactive'
    WHERE user_id = %s AND status = 'active'
    """

CLEAR_CHAT = """
    UPDATE chat_history 
    SET status = 'deactive'
    WHERE chat_session_id = %s AND user_id = %s AND status = 'active'
    """

RETRIEVE_USER_DETAILS = """
    SELECT user_id, username, email, role
    FROM users
    WHERE user_id = %s
"""

RETRIEVE_CHAT_HISTORY = """
        SELECT queries, responses FROM chat_history
        WHERE chat_session_id = %s AND status = 'active'
    """
CREATE_CHAT_HISTORY = """
        INSERT INTO chat_history (chat_session_id, user_id, queries, responses)
        VALUES (%s, %s, %s, %s)
    """
UPDATE_CHAT_HISTORY = """
        UPDATE chat_history 
        SET queries = %s, responses = %s, created_at = NOW()
        WHERE chat_session_id = %s AND user_id = %s AND status = 'active'
    """
