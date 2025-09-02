from src.prompt import grader_prompt_with_parser, query_prompt_with_parser
from src.logging import logger


def doc_grader_agent(llm):
    prompt, parser = grader_prompt_with_parser()
    logger.info("Initialize doc grader prompt and parser")

    doc_grader = prompt | llm | parser
    logger.info("Initialize doc grader agent")

    return doc_grader


def query_agent(llm):
    prompt, parser = query_prompt_with_parser()
    logger.info("Initialize health query prompt and parser")

    chain = prompt | llm | parser
    logger.info("Initialize query agent")

    return chain
