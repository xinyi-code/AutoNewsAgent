from __future__ import annotations

from loguru import logger
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from dateutil import tz
from typing import List, Dict

from src.config import config
from src.filters.news_filters import parse_keywords, filter_by_keywords
from src.storage.state import get_seen_urls, mark_seen_urls

PEOPLE_DAILY_HOME = "https://www.people.com.cn/"
PEOPLE_DAILY_HOME = "http://opinion.people.com.cn/GB/8213/420650/index.html"

TOUTIAO_URL = 'https://jisunews.market.alicloudapi.com'
PATH = '/news/get'
QUERYS = 'channel=%E5%A4%B4%E6%9D%A1&num=10&start=0'
URL = TOUTIAO_URL + PATH + '?' + QUERYS


def fetch_news_api_html(timeout: int = 15) -> str:
    headers = {
        'Authorization': 'APPCODE ' + config.appcode,
        'Content-Type': 'application/json; charset=UTF-8'
    }

    try:
        # 发送GET请求，禁用SSL验证
        response = requests.get(URL, headers=headers, verify=False)
        response.raise_for_status()  # 如果响应状态码不是200，抛出异常
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response content: {e.response.text}")


    return response.text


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


def fetch_article_snippet(url: str, timeout: int = 15, max_len: int = 600) -> str:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
            "Accept-Language": "zh-CN,zh;q=0.9",
        }
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        # 通用正文选择器集合（尽量覆盖常见结构）
        candidates = []
        for sel in [
            "div#rwb_zw p",
            "div.article p",
            "div#articleContent p",
            "div.rm_txt_con p",
            "article p",
            "p",
        ]:
            ps = soup.select(sel)
            if ps and len(ps) >= 3:
                candidates = ps
                break
        if not candidates:
            candidates = soup.find_all("p")
        texts = []
        for p in candidates:
            t = (p.get_text() or "").strip()
            if len(t) < 8:
                continue
            # 过滤常见导航/版权等
            if any(x in t for x in ["人民网版权所有", "人民日报社", "责任编辑", "点击进入", "热点推荐"]):
                continue
            texts.append(t)
            if sum(len(x) for x in texts) >= max_len:
                break
        snippet = "\n".join(texts)
        return snippet[:max_len]
    except Exception:
        logger.exception(f"fetch_article_snippet failed for {url}")
        return ""


def get_today_news_list() -> List[Dict[str, str]]:
    """获取当天新闻列表（粗粒度，MVP），并进行配置化过滤与增量去重。
    """
    html = fetch_news_api_html()
    links = extract_news_links(html)

    # 栏目/关键词过滤
    if config.filter_enabled:
        include = parse_keywords(config.filter_include_keywords)
        exclude = parse_keywords(config.filter_exclude_keywords)
        before = len(links)
        links = filter_by_keywords(links, include, exclude)
        logger.info(f"Filter enabled: {before} -> {len(links)} after keyword filtering")

    # 增量去重（按URL）
    if config.incremental_enabled:
        seen_urls = set(get_seen_urls())
        before = len(links)
        links = [it for it in links if it["url"] not in seen_urls]
        after = len(links)
        logger.info(f"Incremental dedup: {before} -> {after} new items")
        # 将本次新URL标记为已见
        mark_seen_urls([it["url"] for it in links])

    return links
