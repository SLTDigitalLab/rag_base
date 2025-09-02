import psycopg2
import os
import yaml
from src.logging import logger
from src.db_query import *
from dotenv import load_dotenv

load_dotenv('.env')
config = yaml.safe_load(open("config.yaml"))


def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD')
    )
    return conn


def create_chat_history_table():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(CREATE_CHAT_HISTORY_TABLE)
        logger.info("Chat history table created")
    except Exception as e:
        logger.error(f"Error: {str(e)}")
    finally:
        conn.commit()
        conn.close()
        cursor.close()


def create_stranger_query_table():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(CREATE_STRANGER_QUERY_TABLE)
        logger.info("Stranger query table created")
    except Exception as e:
        logger.error(f"Error: {str(e)}")
    finally:
        conn.commit()
        conn.close()
        cursor.close()


def retrieve_stranger_queries(cursor):
    cursor.execute(RETRIEVE_STRANGER_QUERIES)
    session = cursor.fetchall()
    cursor.execute(UPDATE_STRANGER_QUERIES_STATUS)
    logger.info("Retrieve stranger queries")
    return session


def update_stranger_query(cursor, query):
    cursor.execute(UPDATE_STRANGER_QUERY, (query, 'stranger'))
    logger.info("Update stranger query")


def retrive_chat(cursor, user_id, chat_session_id):
    cursor.execute(RETRIEVE_CHAT, (user_id, chat_session_id))
    rows = cursor.fetchall()
    logger.info("Retrieve chat")
    return rows


def retrieve_chat_list(cursor, user_id):
    cursor.execute(RETRIEVE_CHAT_LIST, (user_id,))
    rows = cursor.fetchall()
    logger.info("Retrieve list of chat")
    return rows


def retrieve_user_details(cursor, user_id):
    cursor.execute(RETRIEVE_USER_DETAILS, (user_id,))
    rows = cursor.fetchall()
    logger.info("Retrieved user")
    return rows


def retrive_chat_history(cursor, chat_session_id):
    cursor.execute(RETRIEVE_CHAT_HISTORY, (chat_session_id))
    session = cursor.fetchone()
    logger.info("Retrieve chat history")
    return session


def create_chat_history(cursor, chat_session_id, user_id, queries, responses):
    cursor.execute(CREATE_CHAT_HISTORY,
                   (chat_session_id, user_id, queries, responses))
    logger.info("Create chat history")


def update_chat_history(cursor, queries, responses, chat_session_id, user_id):
    cursor.execute(UPDATE_CHAT_HISTORY,
                   (queries, responses, chat_session_id, user_id))
    logger.info("Update chat history")


def create_users_table():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS users (
            user_id VARCHAR(255) PRIMARY KEY,
            username VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(10) NOT NULL DEFAULT 'member' CHECK (role IN ('member', 'admin'))
        );
        """
        cursor.execute(create_table_query)
    except Exception as e:
        logger.error(f"Error: {str(e)}")
    finally:
        conn.commit()
        conn.close()
        cursor.close()


def insert_user(cursor, user_id, username, email, password, role):
    cursor.execute("""
        INSERT INTO users (user_id, username, email, password, role)
        VALUES (%s, %s, %s, %s, %s)
    """, (user_id, username, email, password, role))


def get_user_by_id(cursor, user_id):
    cursor.execute(
        "SELECT user_id, username, email, role FROM users WHERE user_id = %s", (user_id,))
    return cursor.fetchone()


def get_user_by_email(cursor, email):
    cursor.execute(
        "SELECT user_id, username, email, password, role FROM users WHERE email = %s", (email,))
    return cursor.fetchone()


def clear_chat_list_from_db(cursor, user_id):
    res = cursor.execute(CLEAR_CHAT_LIST, (user_id,))
    return res


def clear_chat_from_db(cursor, user_id, chat_session_id):
    logger.info("Enter to CLEAR CHAT - DB")
    res = cursor.execute(CLEAR_CHAT, (chat_session_id, user_id))
    return res
