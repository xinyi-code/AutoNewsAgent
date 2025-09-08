from __future__ import annotations

from typing import List, Dict


def render_wechat_html(brief_and_analysis: str, title: str) -> str:
    # 基础 HTML，不包含图片
    html = f"""
    <h2>{title}</h2>
    <div style=\"font-size:16px; line-height:1.7;\">
    {brief_and_analysis.replace('\n', '<br/>')}
    </div>
    <hr/>
    <div style=\"color:#888; font-size:12px;\">本文由 AutoNewsAgent 自动生成，供内部审核。</div>
    """
    return html
