from __future__ import annotations

from loguru import logger
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from dateutil import tz
from typing import List, Dict


PEOPLE_DAILY_HOME = "https://www.people.com.cn/"


def fetch_homepage_html(timeout: int = 15) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    resp = requests.get(PEOPLE_DAILY_HOME, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def extract_news_links(html: str) -> List[Dict[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    items: List[Dict[str, str]] = []

    # 粗粒度提取：抓取首页常见栏目中的链接与标题
    for a in soup.select("a[href]"):
        title = (a.get_text() or "").strip()
        href = a.get("href")
        if not title or not href:
            continue
        if href.startswith("//"):
            href = "https:" + href
        if href.startswith("/"):
            href = PEOPLE_DAILY_HOME.rstrip("/") + href
        # 基本过滤：仅保留people.com.cn域名
        if "people.com.cn" not in href:
            continue
        # 标题长度与噪声过滤
        if len(title) < 4:
            continue
        items.append({"title": title, "url": href})

    # 去重（按url）
    seen = set()
    deduped: List[Dict[str, str]] = []
    for it in items:
        if it["url"] in seen:
            continue
        seen.add(it["url"])
        deduped.append(it)

    logger.info(f"Extracted {len(deduped)} candidate links from homepage")
    return deduped


def get_today_news_list() -> List[Dict[str, str]]:
    """获取当天新闻列表（粗粒度，MVP）。
    说明：人民日报官网结构复杂，MVP先从首页抓取足量候选新闻，后续可针对频道页做扩展。
    """
    html = fetch_homepage_html()
    links = extract_news_links(html)
    # MVP 暂不按日期严格过滤；后续可进入详情页解析日期再过滤
    return links
