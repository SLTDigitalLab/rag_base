from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from src.logging import logger
import os
import pandas as pd
import shutil
from langchain.schema import Document
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate


def reset_vectorstore():
    try:
        shutil.rmtree("./vectorstore")
        logger.info("Reset vectorstore")
    except Exception as e:
        logger.error(f"Error: {str(e)}")


def remove_embeddings(filename: str, type: str):
    try:

        vector_store = Chroma(
            persist_directory="./vectorstore", collection_name=type)

        docs = vector_store.get(include=["metadatas", "documents"])

        ids_to_remove = [
            doc_id for doc_id, metadata in zip(docs["ids"], docs["metadatas"])
            if metadata.get("filename") == f"{str(filename)}"
        ]

        if ids_to_remove:
            vector_store.delete(ids=ids_to_remove)
            logger.info(
                f"Removed {len(ids_to_remove)} embeddings related to '{filename}'.")
        else:
            logger.info(f"No embeddings found for '{filename}'.")
    except Exception as e:
        logger.error(f"Error: {str(e)}")


def build_vectorstore(file_name, embedding_model, llm):
    try:
        file_path = os.path.join("./data", file_name)

        extension = os.path.splitext(file_name)[-1]
        logger.info(f"File extension: {str(extension)}")

        if extension == ".pdf":
            loader = PyPDFLoader(file_path)
        elif extension == ".txt":
            loader = TextLoader(file_path)
        elif extension == ".csv":
            loader = CSVLoader(file_path)
        else:
            raise ValueError(
                f"Unsupported file format: {extension}. Supported formats are: pdf, txt, csv.")

        docs = loader.load()

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=12000, chunk_overlap=1000)

        prompt = ChatPromptTemplate.from_messages(
            [("system",
              "Write a analysed summary of the following:\\n\\n{context}")]
        )

        chain = create_stuff_documents_chain(llm, prompt)
        result = chain.invoke({"context": docs})
        summary_document = Document(
            page_content=result,
            metadata={"source": file_path}
        )

        splits = text_splitter.split_documents(docs)
        splits.append(summary_document)
        logger.info("split documents into chunks")

        for doc in splits:
            doc.metadata.update({"filename": file_name})

        vectorstore = Chroma.from_documents(
            documents=splits, embedding=embedding_model, persist_directory="./vectorstore", collection_name="data")
        logger.info("Create or update vectorstore")
    except Exception as e:
        logger.error(f"Error: {str(e)}")


def build_doctorstore(file_name, embedding_model):
    try:
        file_path = os.path.join("doctors", file_name)

        df = pd.read_csv(file_path)

        documents = [
            Document(
                page_content=row["Specification"],
                metadata={
                    "name": row["Doctor Name"],
                    "contact": row["Contact Details"],
                    "filename": file_name
                }
            )
            for _, row in df.iterrows()
        ]

        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=embedding_model,
            persist_directory="./vectorstore",
            collection_name="doctors"
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")


def load_vectorstore(embedding_model, collection_name="data"):
    try:
        vectorstore = Chroma(persist_directory="./vectorstore",
                             embedding_function=embedding_model,
                             collection_name=collection_name)
        logger.info("Load vectorstore")
        return vectorstore
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return None
