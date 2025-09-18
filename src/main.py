from loguru import logger
from dotenv import load_dotenv
import os


def bootstrap_env() -> None:
    load_dotenv()
    logger.info("Environment variables loaded")


def main() -> None:
    bootstrap_env()
    logger.info("AutoNewsAgent starting via LangGraph...")
    from src.workflows.graph import run_via_graph

    media_id = run_via_graph(top_k=20)
    if media_id:
        logger.info(f"Draft created: {media_id}")
    else:
        logger.info("No draft created (missing credential or skipped)")


if __name__ == "__main__":
    main()
