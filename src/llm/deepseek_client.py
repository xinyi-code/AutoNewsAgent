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
        "你是资深时政编辑，基于人民日报当天新闻生成‘专业时政简报+深度解读’。",
        "严格要求：",
        "- 简报：以要点列出事实，避免形容词堆砌，每条18-40字；",
        "- 解读：从政策背景、现实影响、风险点、趋势四个维度展开；",
        "- 逻辑结构：标题>导语>简报>解读>今日关注要点；",
        "- 文风：客观、克制、信息密度高，不主观臆测，不带情绪；",
        "- 引用：不直接复制原文长句，必要时做意译；",
        "- 输出中文，不包含图片；",
        "\n【候选新闻（标题/链接/片段）】",
    ]
    for idx, it in enumerate(items, start=1):
        title = (it.get('title','') or '').strip()
        url = it.get('url','')
        snip = (it.get('snippet','') or '').strip()
        if snip:
            lines.append(f"{idx}. {title} | {url}\n片段：{snip}")
        else:
            lines.append(f"{idx}. {title} | {url}")
    lines.append(
        "\n请生成结构化输出：\n"
        "# 标题（不超过20字）\n"
        "【导语】2-3句，总结今日大势\n"
        "【简报】5-10条要点\n"
        "【解读】政策背景/影响/风险/趋势\n"
        "【今日关注要点】3-5条\n"
    )
    return "\n".join(lines)


def summarize_news_brief(items: List[Dict[str, str]]) -> str:
    if not items:
        return "今日暂无新闻。"

    prompt = _build_prompt(items)

    # If no key at all, return a mock
    _, api_key, _, model = _resolve_llm_settings()
    if not api_key:
        return (
            "# 标题\n人民日报今日简报（示例）\n\n"
            "【导语】示例导语\n\n"
            "【简报】\n- 示例新闻1\n- 示例新闻2\n\n"
            "【解读】\n- 示例解读要点\n\n"
            "【今日关注要点】\n- 示例要点1\n- 示例要点2"
        )

    client = _get_client()
    model = _get_model_name()
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是严谨的时政编辑，擅长结构化中文写作。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1600,
        )
        return (completion.choices[0].message.content or "").strip()
    except Exception:
        logger.exception("LLM 调用失败，返回占位内容")
        return "【简报（失败占位）】\n- 调用失败，稍后重试。\n\n【解读】\n- （空）\n\n【今日关注要点】\n- （空）"
