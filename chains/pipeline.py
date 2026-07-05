"""
LCEL-based end-to-end pipeline definition.

This wraps the Supervisor's orchestration logic into a single Runnable so it
can be composed with other chains, batched, streamed, or invoked with
.invoke() / .ainvoke() / .batch() like any other LCEL component.
"""

from langchain_core.runnables import RunnableLambda
from agents.supervisor import Supervisor
from utils.logger import get_logger

logger = get_logger(__name__)

_supervisor = Supervisor()


def _run_pipeline(inputs: dict) -> dict:
    topic = inputs.get("topic")
    if not topic:
        raise ValueError("`topic` is required in pipeline input")

    result_state = _supervisor.run(
        topic=topic,
        tone=inputs.get("tone"),
        target_length=inputs.get("target_length"),
        instructions=inputs.get("instructions"),
    )

    return {
        "topic": topic,
        "research_brief": result_state["research_brief"],
        "final_script": result_state["final_script"],
    }


# Exposed as a Runnable - supports .invoke(), .batch(), .stream() etc.
youtube_pipeline = RunnableLambda(_run_pipeline)


def run_pipeline(topic: str, tone: str = None, target_length: str = None,
                  instructions: str = None) -> dict:
    """Convenience wrapper for direct calls."""
    return youtube_pipeline.invoke({
        "topic": topic,
        "tone": tone,
        "target_length": target_length,
        "instructions": instructions,
    })
