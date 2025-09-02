from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import PromptTemplate
from typing import Tuple
from src.entity import *
import yaml

config = yaml.safe_load(open("config.yaml"))


def grader_prompt_with_parser() -> Tuple[PromptTemplate, StrOutputParser]:

    parser = StrOutputParser()

    system_prompt = """
    You are an expert grader assessing relevance of a retrieved document to a user question.
    Your grade should be either 'True' or 'False' to indicate whether the retrieved document is relevant to the user query or not.

    Retrieved document:
    {doc}

    User query:
    {query}
    """

    prompt = PromptTemplate(
        template=system_prompt,
        input_variables=["doc", "query"]
    )

    return prompt, parser


# def grader_prompt_with_parser() -> Tuple[PromptTemplate, JsonOutputParser]:

#     parser = JsonOutputParser(pydantic_object=GradeDocuments)

#     system_prompt = """
#     You are an expert grader assessing relevance of a retrieved document to a user question.
#     Follow these instructions for grading:
#     - If the document contains keyword(s) or semantic meaning related to the question, grade it as relevant.
#     - Your grade should be either 'True' or 'False' to indicate whether the document is relevant to the question or not.

#     {format_instructions}

#     Retrieved document:
#     {doc}

#     User query:
#     {query}
#     """

#     prompt = PromptTemplate(
#         template=system_prompt,
#         input_variables=["doc", "query"],
#         partial_variables={
#             "format_instructions": parser.get_format_instructions()},
#     )

#     return prompt, parser


def query_prompt_with_parser() -> Tuple[PromptTemplate, StrOutputParser]:

    parser = StrOutputParser()

    system_prompt = """
    You are a health-focused AI assistant. Only response health related questions.
    Follow these rules:
    - Avoid harmful, explicit, or inappropriate content
    - Maintain a respectful and professional tone
    - Provide single sentence response by giving more priority to given context

    History:
    {history}

    Context:
    {context}

    User query:
    {query}
    """

    prompt = PromptTemplate(
        template=system_prompt,
        input_variables=["history", "context", "query"]
    )

    return prompt, parser
