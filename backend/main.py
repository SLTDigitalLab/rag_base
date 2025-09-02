import json
from langchain.memory import ConversationBufferWindowMemory
from src.db import *
from src.llm import *
from src.vectorstore import load_vectorstore
from src.entity import *
from src.logging import logger
from src.agent import query_agent



def chat_history(cursor, user_id: str, chat_session_id: str):
    rows = retrive_chat(cursor, user_id, chat_session_id)

    chat_history = [
        ChatHistoryResponse(
            chat_session_id=row[0], user_id=row[1],
            queries=row[2], responses=row[3], created_at=row[4].isoformat()
        ) for row in rows
    ]
    return chat_history


def chat_list_history(cursor, user_id: str):
    rows = retrieve_chat_list(cursor, user_id)

    chat_history = [
        ChatHistoryResponse(
            chat_session_id=row[0], user_id=row[1],
            queries=row[2], responses=row[3], created_at=row[4].isoformat()
        ) for row in rows
    ]
    return chat_history


def create_memory(queries, responses):
    memory = ConversationBufferWindowMemory(
        k=5,
        return_messages=True,
        memory_key="history"
    )

    for q, r in zip(queries, responses):
        memory.save_context({"query": q}, {"output": r})
    return memory


def retrieve_docs(embedding_model, query):
    vectorstore = load_vectorstore(embedding_model)

    retriever = vectorstore.as_retriever(search_type="similarity_score_threshold",
                                         search_kwargs={"k": 3,
                                                        "score_threshold": 0.1})
    docs = retriever.get_relevant_documents(query)
    return docs



def postprocess_response(raw_response):
    if "</think>\n\n" in raw_response:
        filtered_response = raw_response.split("</think>\n\n")[-1]
    else:
        filtered_response = raw_response
    return filtered_response


async def health_query(cursor, chat_session_id, query, llm, embedding_model):
    session = retrive_chat_history(
        cursor, chat_session_id)

    queries, responses = session if session else ([], [])

    memory = create_memory(queries, responses)

    docs = retrieve_docs(embedding_model, query)

    context = "\n\n".join([doc.page_content for doc in docs])

    agent = query_agent(llm)

    raw_response = await agent.ainvoke({
        "query": query,
        "history": memory.load_memory_variables({})["history"],
        "context": context,
    })

    filtered_response = postprocess_response(raw_response)

    queries.append(query)
    responses.append(filtered_response)

    if session:
        update_chat_history(cursor, json.dumps(queries), json.dumps(
            responses), chat_session_id, user_id)
    else:
        create_chat_history(cursor, chat_session_id, user_id, json.dumps(
            queries), json.dumps(responses))

    return filtered_response




def clear_chat_list(cursor, user_id):
    res = clear_chat_list_from_db(cursor, user_id)

    return res


def clear_chat(cursor, user_id, chat_session_id):
    logger.info("Enter to CLEAR CHAT - MAIN")
    res = clear_chat_from_db(cursor, user_id, chat_session_id)

    return res
