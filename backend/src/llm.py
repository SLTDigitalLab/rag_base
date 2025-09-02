import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from src.logging import logger

load_dotenv('.env')


def openai_llm():
    try:
        os.environ['OPENAI_API_KEY'] = os.getenv('OPENAI_KEY')
        llm = ChatOpenAI(model="gpt-4o", temperature=0)
        logger.info("Initialize OpenAI LLM")
        return llm
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return None



def openai_embedding():
    try:
        embedding_model = OpenAIEmbeddings(model='text-embedding-3-small')
        logger.info("Initialize OpenAI embedding")
        return embedding_model
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return None


