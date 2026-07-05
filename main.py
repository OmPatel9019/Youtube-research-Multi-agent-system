"""
YouTube Research & Script Writer - Multi-Agent System
Entry point CLI.

Usage:
    python main.py "The Dark History of the Byzantine Empire"
    python main.py "Why your brain sabotages your savings" --tone dramatic --length 1500
"""

import os
import sys
import argparse
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from chains.pipeline import run_pipeline
from utils.logger import get_logger

logger = get_logger("main")


def validate_env():
    missing = []
    if not os.getenv("GROQ_API_KEY"):
        missing.append("GROQ_API_KEY")
    if not os.getenv("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")
    if missing:
        print(f"ERROR: Missing required environment variables: {', '.join(missing)}")
        print("Please set them in your .env file.")
        sys.exit(1)


def save_output(topic: str, research_brief: str, script: str) -> str:
    os.makedirs("outputs", exist_ok=True)
    safe_name = "".join(c if c.isalnum() or c in " -_" else "" for c in topic)[:60].strip()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"outputs/{safe_name}_{timestamp}.md"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# YouTube Script: {topic}\n\n")
        f.write("## Research Brief\n\n")
        f.write(research_brief + "\n\n")
        f.write("## Final Script\n\n")
        f.write(script + "\n")

    return filename


def main():
    parser = argparse.ArgumentParser(description="YouTube Research & Script Writer Multi-Agent System")
    parser.add_argument("topic", type=str, help="The video topic to research and write a script for")
    parser.add_argument("--tone", type=str, default=None, help="Script tone (e.g. dramatic, casual, educational)")
    parser.add_argument("--length", type=str, default=None, help="Target word count")
    parser.add_argument("--instructions", type=str, default=None, help="Additional writer instructions")

    args = parser.parse_args()

    validate_env()

    print(f"\n{'='*60}")
    print(f"  YouTube Research & Script Agent System")
    print(f"  Topic: {args.topic}")
    print(f"{'='*60}\n")

    print(">> Running multi-agent pipeline (Researcher -> Writer)...\n")

    result = run_pipeline(
        topic=args.topic,
        tone=args.tone,
        target_length=args.length,
        instructions=args.instructions,
    )

    print("\n" + "="*60)
    print("  RESEARCH BRIEF")
    print("="*60)
    print(result["research_brief"])

    print("\n" + "="*60)
    print("  FINAL SCRIPT")
    print("="*60)
    print(result["final_script"])

    output_path = save_output(args.topic, result["research_brief"], result["final_script"])
    print(f"\n[SUCCESS] Saved output to: {output_path}\n")


if __name__ == "__main__":
    main()
