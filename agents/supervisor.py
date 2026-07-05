import os
from enum import Enum
from typing import TypedDict, Optional
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agents.researcher_agent import run_research
from agents.script_writer_agent import run_script_writing
from utils.logger import get_logger

logger = get_logger(__name__)


class PipelineStage(str, Enum):
    RESEARCH = "research"
    WRITE = "write"
    DONE = "done"


class PipelineState(TypedDict):
    topic: str
    tone: Optional[str]
    target_length: Optional[str]
    instructions: Optional[str]
    research_brief: Optional[str]
    final_script: Optional[str]
    stage: str


ROUTER_PROMPT = ChatPromptTemplate.from_template(
    """You are a supervisor orchestrating a YouTube content pipeline with two
specialist agents:

1. RESEARCHER - gathers facts, angles, and sources on a topic
2. WRITER - turns a research brief into a full YouTube script

Given the current pipeline state, decide the next step.

Current state:
- Has research brief: {has_research}
- Has final script: {has_script}

Respond with ONLY one word: "research", "write", or "done".
"""
)


class Supervisor:
    """
    Multi-agent orchestrator. Routes work between the Researcher agent
    (ReAct + tools) and the Script Writer agent (LCEL chain), maintaining
    shared state across the pipeline.
    """

    def __init__(self):
        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0,
        )
        self.router_chain = ROUTER_PROMPT | self.llm | StrOutputParser()

    def _decide_next_stage(self, state: PipelineState) -> str:
        decision = self.router_chain.invoke({
            "has_research": bool(state.get("research_brief")),
            "has_script": bool(state.get("final_script")),
        }).strip().lower()

        if "research" in decision:
            return PipelineStage.RESEARCH
        elif "write" in decision:
            return PipelineStage.WRITE
        return PipelineStage.DONE

    def run(self, topic: str, tone: str = None, target_length: str = None,
            instructions: str = None) -> PipelineState:
        state: PipelineState = {
            "topic": topic,
            "tone": tone,
            "target_length": target_length,
            "instructions": instructions,
            "research_brief": None,
            "final_script": None,
            "stage": PipelineStage.RESEARCH,
        }

        max_steps = 4
        steps = 0

        while state["stage"] != PipelineStage.DONE and steps < max_steps:
            steps += 1

            if state["stage"] == PipelineStage.RESEARCH:
                logger.info(f"[Supervisor] Dispatching to RESEARCHER for topic: {topic}")
                brief = run_research(topic)
                state["research_brief"] = brief
                state["stage"] = self._decide_next_stage(state)

            elif state["stage"] == PipelineStage.WRITE:
                logger.info("[Supervisor] Dispatching to SCRIPT WRITER")
                script = run_script_writing(
                    research_brief=state["research_brief"],
                    tone=state["tone"],
                    target_length=state["target_length"],
                    instructions=state["instructions"],
                )
                state["final_script"] = script
                state["stage"] = self._decide_next_stage(state)

            else:
                break

        state["stage"] = PipelineStage.DONE
        logger.info("[Supervisor] Pipeline complete")
        return state
