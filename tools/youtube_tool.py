import re
from langchain.tools import tool
from utils.logger import get_logger

logger = get_logger(__name__)

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    TRANSCRIPT_AVAILABLE = True
except ImportError:
    TRANSCRIPT_AVAILABLE = False


def _extract_video_id(url_or_id: str) -> str:
    patterns = [
        r"(?:v=|/)([0-9A-Za-z_-]{11}).*",
        r"^([0-9A-Za-z_-]{11})$"
    ]
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)
    return url_or_id


@tool("youtube_transcript_fetcher", return_direct=False)
def youtube_transcript_tool(video_url_or_id: str) -> str:
    """
    Fetch the transcript/captions of a YouTube video given its URL or video ID.
    Use this to analyze competitor videos, extract talking points, or study
    pacing/structure of successful videos in the niche.
    Input should be a YouTube URL or an 11-character video ID.
    """
    if not TRANSCRIPT_AVAILABLE:
        return "youtube_transcript_api not installed. Run: pip install youtube-transcript-api"

    try:
        video_id = _extract_video_id(video_url_or_id)
        logger.info(f"Fetching transcript for video ID: {video_id}")

        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        full_text = " ".join(entry["text"] for entry in transcript_list)

        if len(full_text) > 6000:
            full_text = full_text[:6000] + "...[truncated]"

        return full_text

    except Exception as e:
        logger.error(f"Transcript fetch failed: {e}")
        return f"Could not fetch transcript: {str(e)}. Video may have captions disabled."
