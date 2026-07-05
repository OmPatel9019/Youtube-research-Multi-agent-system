import os
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from prompts.writer_prompt import writer_prompt
from utils.logger import get_logger

logger = get_logger(__name__)


def build_script_writer_chain(temperature: float = 0.7):
    """
    Builds an LCEL chain (not a ReAct agent, since writing is a pure
    generation task with no tool calls needed) for script writing.
    """
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=temperature,
    )

    def inject_defaults(inputs: dict) -> dict:
        inputs.setdefault("tone", "engaging, documentary-style, conversational")
        inputs.setdefault("target_length", "1200")
        inputs.setdefault("target_minutes", "8")
        inputs.setdefault("instructions", "None")
        return inputs

    chain = (
        RunnableLambda(inject_defaults)
        | writer_prompt
        | llm
        | StrOutputParser()
    )

    logger.info("Script writer LCEL chain initialized")
    return chain


def run_script_writing(research_brief: str, tone: str = None,
                        target_length: str = None, instructions: str = None) -> str:
    chain = build_script_writer_chain()
    payload = {"research_brief": research_brief}
    if tone:
        payload["tone"] = tone
    if target_length:
        payload["target_length"] = target_length
    if instructions:
        payload["instructions"] = instructions

    return chain.invoke(payload)
