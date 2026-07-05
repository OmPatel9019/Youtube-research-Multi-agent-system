import re
import json
from typing import Any, Dict, List


def clean_text(text: str) -> str:
    """Strip excessive whitespace/newlines from scraped or LLM text."""
    if not text:
        return ""
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def truncate_text(text: str, max_chars: int = 4000) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "...[truncated]"


def extract_json_block(text: str) -> Dict[str, Any]:
    """Extract a JSON object embedded in LLM output (handles ```json fences)."""
    fence_match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw": text, "parse_error": True}


def format_search_results(results: List[Dict[str, Any]]) -> str:
    """Format Tavily results into a readable block for LLM context."""
    formatted = []
    for i, r in enumerate(results, 1):
        title = r.get("title", "Untitled")
        url = r.get("url", "")
        content = clean_text(r.get("content", ""))
        formatted.append(f"[{i}] {title}\nURL: {url}\nSnippet: {truncate_text(content, 500)}\n")
    return "\n".join(formatted)
