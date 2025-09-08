from __future__ import annotations

import os
from typing import List, Dict
from loguru import logger
from openai import OpenAI
from src.config import config


VENDOR_DEFAULTS = {
    "deepseek": {
        "base": "https://api.deepseek.com",
        "model": "deepseek-chat",
    },
    "qwen": {
        # For Qwen on SiliconFlow/OpenAI-compatible providers, base and model set via env
        # Example model: qwen2.5-72b-instruct or qwen-plus
        "base": "",
        "model": "qwen-plus",
    },
}


def _resolve_llm_settings():
    vendor = (config.llm_vendor or "deepseek").lower()
    defaults = VENDOR_DEFAULTS.get(vendor, VENDOR_DEFAULTS["deepseek"])

    api_key = (
        config.llm_api_key
        or os.getenv("LLM_API_KEY", "")
        or (config.deepseek_api_key if vendor == "deepseek" else "")
        or (os.getenv("DEEPSEEK_API_KEY", "") if vendor == "deepseek" else "")
    )
    base_url = (
        config.llm_api_base
        or os.getenv("LLM_API_BASE", "")
        or (config.deepseek_api_base if vendor == "deepseek" else "")
        or (os.getenv("DEEPSEEK_API_BASE", defaults["base"]) if vendor == "deepseek" else defaults["base"]) 
    )
    model = config.llm_model or os.getenv("LLM_MODEL", "") or defaults["model"]

    return vendor, api_key, base_url, model


def _get_client() -> OpenAI:
    vendor, api_key, base_url, _ = _resolve_llm_settings()
    if not api_key:
        logger.warning("LLM API key is not set; using mock output")
    client = OpenAI(api_key=api_key, base_url=base_url if base_url else None)
    return client


def _get_model_name() -> str:
    _, _, _, model = _resolve_llm_settings()
    return model


def _build_prompt(items: List[Dict[str, str]]) -> str:
    lines = [
        "你是资深时政编辑，基于人民日报当天新闻，输出‘简报+解读’。",
        "要求：",
        "1) 简报：用条目列出关键信息，每条14-30字，覆盖主要主题。",
        "2) 解读：总结趋势/意义/影响，避免主观臆测，保持客观克制。",
        "3) 语言：中文，简洁、克制、信息密度高。",
        "4) 不包含图片。",
        "5) 文末给出‘今日关注要点’3-5条。",
        "\n以下为候选新闻（标题与链接）：",
    ]
    for idx, it in enumerate(items, start=1):
        lines.append(f"{idx}. {it.get('title','').strip()} - {it.get('url','')}")
    lines.append("\n请生成：先‘简报’，后‘解读’，最后‘今日关注要点’。")
    return "\n".join(lines)


def summarize_news_brief(items: List[Dict[str, str]]) -> str:
    if not items:
        return "今日暂无新闻。"

    prompt = _build_prompt(items)

    # If no key at all, return a mock
    _, api_key, _, model = _resolve_llm_settings()
    if not api_key:
        return "【简报（示例）】\n- 示例新闻1\n- 示例新闻2\n\n【解读】\n- 示例解读要点\n\n【今日关注要点】\n- 示例要点1\n- 示例要点2"

    client = _get_client()
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是严谨的时政编辑，擅长结构化中文写作。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1200,
        )
        return (completion.choices[0].message.content or "").strip()
    except Exception:
        logger.exception("LLM 调用失败，返回占位内容")
        return "【简报（失败占位）】\n- 调用失败，稍后重试。\n\n【解读】\n- （空）\n\n【今日关注要点】\n- （空）"
