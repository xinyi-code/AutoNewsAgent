from __future__ import annotations

from typing import TypedDict, List, Dict, Optional
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from langgraph.graph import StateGraph, START, END

# from src.crawler.people_daily import get_today_news_list, fetch_article_snippet
from src.crawler.people_daily import get_today_news_list, fetch_article_snippet
from src.llm.deepseek_client import summarize_news_brief
from src.render.html import render_wechat_html
from src.publisher.wechat_publisher import WeChatDraftPublisher


class NewsState(TypedDict, total=False):
    items: List[Dict[str, str]]
    top_items: List[Dict[str, str]]
    snippets: List[str]
    article_text: str
    html: str
    media_id: Optional[str]
    top_k: int


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def node_fetch_news(state: NewsState) -> NewsState:
    logger.info("[node_fetch_news] fetching homepage items...")
    items = get_today_news_list()
    return {"items": items}


def node_select_top(state: NewsState) -> NewsState:
    top_k = int(state.get("top_k", 20))
    items = state.get("items", [])
    logger.info(f"[node_select_top] selecting top {top_k} of {len(items)} items")
    return {"top_items": items[:top_k]}


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=6))
def node_fetch_details(state: NewsState) -> NewsState:
    top_items = state.get("top_items", [])
    snippets: List[str] = []
    for it in top_items:
        s = fetch_article_snippet(it.get("url", ""))
        snippets.append(s)
    logger.info(f"[node_fetch_details] collected {sum(1 for s in snippets if s)} snippets")
    return {"snippets": snippets}


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=6))
def node_generate(state: NewsState) -> NewsState:
    # 将标题+片段一起传入生成，更有上下文
    enriched: List[Dict[str, str]] = []
    for it, snip in zip(state.get("top_items", []), state.get("snippets", [])):
        enriched.append({"title": it.get("title", ""), "url": it.get("url", ""), "snippet": snip})
    text = summarize_news_brief(enriched)  # 保持函数名不变，但已支持更多上下文
    return {"article_text": text}


def node_render(state: NewsState) -> NewsState:
    title = "人民日报每日简报与解读"
    html = render_wechat_html(state.get("article_text", ""), title)
    return {"html": html}


def node_publish(state: NewsState) -> NewsState:
    publisher = WeChatDraftPublisher()
    media_id = publisher.create_draft(
        title="每日简报与解读",
        content_html=state.get("html", ""),
        digest="每日简报与解读",
    )
    return {"media_id": media_id}


def build_graph():
    graph = StateGraph(NewsState)
    graph.add_node("fetch", node_fetch_news)
    graph.add_node("select_top", node_select_top)
    graph.add_node("details", node_fetch_details)
    graph.add_node("generate", node_generate)
    graph.add_node("render", node_render)
    graph.add_node("publish", node_publish)

    graph.add_edge(START, "fetch")
    graph.add_edge("fetch", "select_top")
    graph.add_edge("select_top", "details")
    graph.add_edge("details", "generate")
    graph.add_edge("generate", "render")
    graph.add_edge("render", "publish")
    graph.add_edge("publish", END)

    return graph.compile()


def run_via_graph(top_k: int = 20) -> Optional[str]:
    compiled = build_graph()
    state: NewsState = {"top_k": top_k}
    final_state = compiled.invoke(state)
    return final_state.get("media_id")
