from __future__ import annotations

from loguru import logger
from typing import Optional, Dict, Any
from wechatpy import WeChatClient
from src.config import config


class WeChatDraftPublisher:
    def __init__(self) -> None:
        if not config.wechat_appid or not config.wechat_appsecret:
            logger.warning("WeChat credentials not set, publisher will be disabled (mock mode)")
            self.client = None
            return
        self.client = WeChatClient(config.wechat_appid, config.wechat_appsecret)

    def _call_draft_add(self, articles: Any) -> Dict[str, Any]:
        # wechatpy may not expose draft as a convenience API; call raw endpoint
        resp = self.client.post(
            url="https://api.weixin.qq.com/cgi-bin/draft/add",
            data={"articles": articles},
        )
        return resp

    def create_draft(self, title: str, content_html: str, author: str = "AutoNewsAgent", digest: str = "") -> Optional[str]:
        if not self.client:
            logger.info("Mock create_draft: no credentials, skipping upload")
            return None
        thumb_media_id = config.wechat_thumb_media_id
        if not thumb_media_id:
            logger.warning("WECHAT_THUMB_MEDIA_ID 未设置。公众号草稿需要封面图，建议先在素材管理中上传图片获取 media_id。当前将不创建草稿，仅打印HTML 预览。")
            return None
        articles = [
            {
                "title": title,
                "author": author,
                "digest": digest or title,
                "content": content_html,
                "content_source_url": "",
                "thumb_media_id": thumb_media_id,
                "need_open_comment": 0,
                "only_fans_can_comment": 0,
            }
        ]
        try:
            resp = self._call_draft_add(articles)
            media_id = resp.get("media_id")
            logger.info(f"WeChat draft created: {media_id}")
            return media_id
        except Exception:
            logger.exception("Failed to create WeChat draft")
            return None
