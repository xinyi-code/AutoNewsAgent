from __future__ import annotations

from loguru import logger
from typing import Dict, Any, List

from src.crawler.people_daily import get_today_news_list
from src.llm.deepseek_client import summarize_news_brief
from src.render.html import render_wechat_html
from src.publisher.wechat_publisher import WeChatDraftPublisher
import sys

DEFAULT_TOP_K = 10


def run_news_flow(top_k: int = DEFAULT_TOP_K) -> None:
    logger.info("Running news flow (MVP)...")
    news_items = get_today_news_list()
    logger.info(f"Fetched {len(news_items)} homepage items")
    # print(news_items)

    # 取前若干条进行生成（默认20条）
    top_items = news_items[:top_k]
    content = summarize_news_brief(top_items)

    title = "人民日报每日简报与解读"
    html = render_wechat_html(content, title)

    # 打印预览
    logger.info("Generated article preview below:\n" + content)

    # 创建公众号草稿（若未配置凭据，将跳过）
    publisher = WeChatDraftPublisher()
    media_id = publisher.create_draft(title=title, content_html=html, digest="人民日报每日简报与解读")
    if media_id:
        logger.info(f"Draft created successfully: {media_id}")
    else:
        logger.info("Draft not created (missing credentials or failure)")
