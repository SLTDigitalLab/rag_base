import uuid
import yaml
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from main import *
from src.db import *
from src.llm import *
from src.vectorstore import *
from src.entity import *
from src.logging import logger
import bcrypt
from fastapi import FastAPI, File, UploadFile
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from starlette import status as http_status
from fastapi import FastAPI, Form, Response
import os
import hashlib
from typing import Optional, Dict
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel
from datetime import datetime

MERCHANT_ID = os.getenv("PAYHERE_MERCHANT_ID", "1221561")
MERCHANT_SECRET = os.getenv("PAYHERE_MERCHANT_SECRET", "MjY3MjkwNzM4MjUxMTQ1MzQxMjY0OTAxNjAxMzk4NTczMjg4Ng==")

load_dotenv('.env')
config = yaml.safe_load(open("config.yaml"))


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# create_chat_history_table()
# create_stranger_query_table()
# create_users_table()


# llm = ollama_llm()
# embedding_model = ollama_embedding()

llm = openai_llm()
embedding_model = openai_embedding()


UPLOAD_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/api/upload/")
async def upload_file(req: Request, file: UploadFile = File(...), type: str = "data"):
    logger.info(f"UPLOAD FILE: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        file_location = f"{UPLOAD_DIR}/{file.filename}"
        with open(file_location, "wb") as f:
            f.write(await file.read())
        await build_vectorstore_response(
            BuildVectorRequest(file_name=file.filename), req)

        data["response"] = {
            "message": "File uploaded successfully",
            "filename": file.filename
        }
        return data
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return data


@app.get("/api/files/")
async def list_files(req: Request):
    logger.info(f"UPLOADED FILE: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        files = os.listdir(UPLOAD_DIR)
        data["response"] = {
            "data": files
        }
        data["status"] = "success"
        return data
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return data


@app.delete("/api/delete/{filename}")
async def delete_file(req: Request, filename: str, type: str = "data"):
    logger.info(f"DELETE FILE: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:

        file_path = os.path.join(UPLOAD_DIR, filename)
        remove_embeddings(filename, type)
        if os.path.exists(file_path):
            os.remove(file_path)
            data["response"] = {
                "message": "File deleted successfully"
            }
            return data
        data["response"] = {
            "message": "File Not Found"
        }
        return data
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return data


@app.get("/")
async def test_response(req: Request) -> dict:
    logger.info(f"TEST: {str(req.client.host)}")
    data = {
        "status": "success",
        "response": "Welcome to Hexabins AI Team"
    }
    return data


@app.post("/register")
async def register_user(user: UserRegistration):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        existing_user = get_user_by_email(cursor, user.email)
        if existing_user:
            raise HTTPException(
                status_code=400, detail="User with this email already exists")

        user_id = str(uuid.uuid4())
        hashed_password = bcrypt.hashpw(user.password.encode(
            'utf-8'), bcrypt.gensalt())

        insert_user(cursor, user_id, user.username, user.email,
                    hashed_password.decode('utf-8'), user.role)

        return {"status": "success", "message": "User registered successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail="Error registering user")
    finally:
        conn.commit()
        cursor.close()
        conn.close()


@app.post("/login")
async def login_user(user: UserLogin):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get user by email
        existing_user = get_user_by_email(cursor, user.email)
        if not existing_user:
            raise HTTPException(
                status_code=400, detail="Invalid email or password")

        # Check if the password matches (hashed password comparison)
        if not bcrypt.checkpw(user.password.encode('utf-8'), existing_user[3].encode('utf-8')):
            raise HTTPException(
                status_code=400, detail="Invalid email or password")

        # Return user information if login is successful
        return {"status": "success", "message": "Login successful", "user_id": existing_user[0], "role": existing_user[-1]}

    except Exception as e:
        raise HTTPException(status_code=500, detail="Error logging in")
    finally:
        cursor.close()
        conn.close()



@app.get("/api/chat-history/{user_id}/{chat_session_id}")
async def chat_history_response(user_id: str, chat_session_id: str, req: Request) -> dict:
    logger.info(f"CHAT HISTORY: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        logger.info("Initialize database")

        response = chat_history(cursor, user_id, chat_session_id)

        data["status"] = "success"
        data["response"] = response
        return data
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        return data
    finally:
        conn.commit()
        conn.close()
        cursor.close()


@app.post("/api/build-vectorstore")
async def build_vectorstore_response(request: BuildVectorRequest, req: Request) -> dict:
    logger.info(f"BUILD VECTORSTORE: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        file_name = request.file_name

        build_vectorstore(file_name, embedding_model, llm)

        data["status"] = "success"

        return data
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return data



@app.post("/api/reset-vectorstore")
async def reset_vectorstore_response(req: Request) -> dict:
    logger.info(f"RESET VECTORSTORE: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        reset_vectorstore()

        data["status"] = "success"

        return data
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return data


@app.post("/api/health-query")
async def health_query_response(request: HealthQueryRequest, req: Request) -> dict:
    logger.info(f"HEALTH QUERY: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        logger.info("Initialize database")

        chat_session_id = request.chat_session_id or str(uuid.uuid4())

        response = await health_query(cursor, chat_session_id,
                                      request.query, llm, embedding_model)

        data["status"] = "success"
        data["response"] = response

        return data

    except Exception as e:
        logger.error(f"Internal error: {str(e)}")
        return data
    finally:
        conn.commit()
        cursor.close()
        conn.close()



@app.post("/api/clear-chat-list/{user_id}")
def clear_chat_list_response(user_id: str, req: Request) -> dict:
    logger.info(f"CLEAR CHAT LIST: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        logger.info("Initialize database")

        response = clear_chat_list(cursor, user_id)

        data["status"] = "success"
        data["response"] = response
        return data
    except Exception as e:
        logger.error(f"Error clear chat list: {str(e)}")
        return data
    finally:
        conn.commit()
        conn.close()
        cursor.close()


@app.post("/api/clear-chat/{user_id}/{chat_session_id}")
def clear_chat_response(user_id: str, chat_session_id: str, req: Request) -> dict:
    logger.info(f"CLEAR CHAT: {str(req.client.host)}")
    data = {
        "status": "failed",
        "response": {}
    }
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        logger.info("Initialize database")

        response = clear_chat(cursor, user_id, chat_session_id)

        data["status"] = "success"
        data["response"] = response
        return data
    except Exception as e:
        logger.error(f"Error clear chat: {str(e)}")
        return data
    finally:
        conn.commit()
        conn.close()
        cursor.close()


STATUS_MAP = {
    "2": "success",
    "0": "pending",
    "-1": "canceled",
    "-2": "failed",
    "-3": "chargedback",
}

ORDERS: Dict[str, Dict] = {}  # order_id -> record

def merchant_secret_hash() -> str:
    return hashlib.md5(MERCHANT_SECRET.encode("utf-8")).hexdigest().upper()

def notify_md5sig(merchant_id: str, order_id: str, payhere_amount: str,
                  payhere_currency: str, status_code: str) -> str:
    """
    Verification signature for notify:
    MD5( merchant_id + order_id + payhere_amount + payhere_currency + status_code + MD5(merchant_secret).upper() ).upper()
    """
    raw = f"{merchant_id}{order_id}{payhere_amount}{payhere_currency}{status_code}{merchant_secret_hash()}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest().upper()

@app.post("/payhere/notify", response_class=PlainTextResponse)
async def payhere_notify(
    merchant_id: str = Form(...),
    order_id: str = Form(...),
    payment_id: str = Form(...),
    payhere_amount: str = Form(...),
    payhere_currency: str = Form(...),
    status_code: str = Form(...),
    md5sig: str = Form(...),
    custom_1: Optional[str] = Form(None),
    custom_2: Optional[str] = Form(None),
    method: Optional[str] = Form(None),
    status_message: Optional[str] = Form(None),
    card_holder_name: Optional[str] = Form(None),
    card_no: Optional[str] = Form(None),
    card_expiry: Optional[str] = Form(None),
):
    # 1) Basic checks
    if merchant_id != MERCHANT_ID:
        return PlainTextResponse("Invalid merchant_id", status_code=400)

    # 2) Verify signature
    expected = notify_md5sig(merchant_id, order_id, payhere_amount, payhere_currency, status_code)
    if md5sig.upper() != expected:
        return PlainTextResponse("Invalid signature", status_code=400)

    # 3) Get order and validate amount/currency (recommended)
    order = ORDERS.get(order_id)
    if not order:
        return PlainTextResponse("Unknown order_id", status_code=400)
    if order["amount"] != payhere_amount or order["currency"] != payhere_currency:
        return PlainTextResponse("Amount/currency mismatch", status_code=400)

    # 4) Idempotency: if already processed with same payment_id, just ACK
    if order.get("last_payment_id") == payment_id:
        return PlainTextResponse("OK")

    # 5) Update order
    order["last_payment_id"] = payment_id
    order["status"] = STATUS_MAP.get(status_code, "unknown")
    order["gateway_payload"] = {
        "method": method,
        "status_message": status_message,
        "custom_1": custom_1,
        "custom_2": custom_2,
        "card_holder_name": card_holder_name,
        "card_no": card_no,
        "card_expiry": card_expiry,
    }
    ORDERS[order_id] = order

    # 6) Always return a simple 200 body
    return PlainTextResponse("OK")

@app.get("/payhere/return")
def clear_chat_response(req: Request):
    print(req)
    print("Enter 2")
    return {"response":"Successfull"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
