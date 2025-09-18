#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2025/9/9 16:22
# @Author  : xinyi
# @File    : test_news_crawl.py
# @Description    :

from typing import TypedDict, List, Dict, Optional
from src.crawler.people_daily import get_today_news_list, fetch_homepage_html
from src.crawler.people_daily import get_today_news_list, fetch_homepage_html
from src.workflows.graph import fetch_article_snippet


def test_fetch_homepage_html():
    html = fetch_homepage_html()

    return html


def test_fetch_news_api_html():
    """测试头条新闻接口

    """
    html = fetch_homepage_html()

    return html


def test_get_today_news_list():
    links = get_today_news_list()

    return links


def test_fetch_article_snippet(top_items):
    snippets: List[str] = []
    for it in top_items:
        s = fetch_article_snippet(it.get("url", ""))
        snippets.append(s)
    print(f"[node_fetch_details] collected {sum(1 for s in snippets if s)} snippets")
    return {"snippets": snippets}


if __name__ == "__main__":

    result = test_fetch_homepage_html()
    # result = test_fetch_news_api_html()
    # items = test_get_today_news_list()
    # result = test_fetch_article_snippet(items[:6])
    print(result)
