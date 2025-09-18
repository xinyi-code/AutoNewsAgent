from __future__ import annotations

from typing import List, Dict
from loguru import logger


def parse_keywords(csv: str) -> List[str]:
    if not csv:
        return []
    normalized = (
        csv.replace(";", ",")
        .replace("；", ",")
        .replace("，", ",")
        .replace("、", ",")
        .lower()
    )
    parts = [p.strip() for p in normalized.split(",")]
    return [p for p in parts if p]


_SYNONYMS = {
    "时政": ["时政", "政治", "政务", "要闻", "要闻要论", "politics"],
    "要闻": ["要闻", "头条", "要讯", "headline"],
    "国际": ["国际", "国际新闻", "world", "国际频道"],
    "财经": ["财经", "金融", "经济", "finance", "economy"],
    "科技": ["科技", "tech", "科学", "科技频道"],
    "社会": ["社会", "society"],
}


def _expand_keywords(keywords: List[str]) -> List[str]:
    expanded: List[str] = []
    for k in keywords:
        expanded.append(k)
        for root, variants in _SYNONYMS.items():
            if k == root or k in variants:
                expanded.extend(variants)
    # 常见频道英文别名兜底
    expanded.extend(["politics", "world", "finance", "tech", "society"])
    # 去重
    deduped = []
    seen = set()
    for x in expanded:
        if x not in seen:
            deduped.append(x)
            seen.add(x)
    return deduped


def filter_by_keywords(items: List[Dict[str, str]], include: List[str], exclude: List[str]) -> List[Dict[str, str]]:
    if not items:
        return []

    def text_of(it: Dict[str, str]) -> str:
        return f"{it.get('title','')} {it.get('url','')}".lower()

    include_expanded = _expand_keywords(include) if include else []

    # 首次过滤：先排除，再应用包含
    filtered: List[Dict[str, str]] = []
    for it in items:
        t = text_of(it)
        if exclude and any(x in t for x in exclude):
            continue
        if include_expanded:
            if any(x in t for x in include_expanded):
                filtered.append(it)
        else:
            filtered.append(it)

    # 回退逻辑：若设置了包含关键词但结果为0，则仅应用排除规则，避免全量被过滤
    if include_expanded and not filtered:
        logger.warning("Keyword include produced 0 items. Falling back to exclude-only mode.")
        filtered = []
        for it in items:
            t = text_of(it)
            if exclude and any(x in t for x in exclude):
                continue
            filtered.append(it)

    return filtered
