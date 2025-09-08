from loguru import logger
from dotenv import load_dotenv
import os


def bootstrap_env() -> None:
    load_dotenv()
    logger.info("Environment variables loaded")


def main() -> None:
    bootstrap_env()
    logger.info("AutoNewsAgent starting...")
    # Lazy imports to keep startup light
    from src.workflows.news_flow import run_news_flow

    run_news_flow()


if __name__ == "__main__":
    main()
