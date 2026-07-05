import os
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_groq import ChatGroq
from prompts.researcher_prompt import researcher_prompt
from tools.tavily_tool import tavily_search_tool
from tools.scraper_tool import scraper_tool
from tools.youtube_tool import youtube_transcript_tool
from utils.logger import get_logger

logger = get_logger(__name__)


def build_researcher_agent(temperature: float = 0.3) -> AgentExecutor:
    """
    Builds a ReAct agent specialized in researching YouTube video topics.
    Uses Tavily search, BeautifulSoup scraping, and YouTube transcript tools.
    """
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=temperature,
    )

    tools = [tavily_search_tool, scraper_tool, youtube_transcript_tool]

    agent = create_react_agent(
        llm=llm,
        tools=tools,
        prompt=researcher_prompt,
    )

    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=8,
        max_execution_time=120,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )

    logger.info("Researcher agent initialized")
    return executor


def run_research(topic: str) -> str:
    executor = build_researcher_agent()
    result = executor.invoke({"input": topic})
    return result["output"]
