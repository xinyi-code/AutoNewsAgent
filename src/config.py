from pydantic import BaseModel, Field
import os


class AppConfig(BaseModel):
    # Generic LLM (e.g., SiliconFlow OpenAI-compatible)
    llm_vendor: str = Field(default_factory=lambda: os.getenv("LLM_VENDOR", "deepseek"))
    llm_api_key: str = Field(default_factory=lambda: os.getenv("LLM_API_KEY", ""))
    llm_api_base: str = Field(default_factory=lambda: os.getenv("LLM_API_BASE", ""))
    llm_model: str = Field(default_factory=lambda: os.getenv("LLM_MODEL", ""))

    # Backward compatibility for DeepSeek direct
    deepseek_api_key: str = Field(default_factory=lambda: os.getenv("DEEPSEEK_API_KEY", ""))
    deepseek_api_base: str = Field(default_factory=lambda: os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com"))

    wechat_appid: str = Field(default_factory=lambda: os.getenv("WECHAT_APPID", ""))
    wechat_appsecret: str = Field(default_factory=lambda: os.getenv("WECHAT_APPSECRET", ""))
    wechat_token: str = Field(default_factory=lambda: os.getenv("WECHAT_TOKEN", ""))
    wechat_encoding_aes_key: str = Field(default_factory=lambda: os.getenv("WECHAT_ENCODING_AES_KEY", ""))
    wechat_thumb_media_id: str = Field(default_factory=lambda: os.getenv("WECHAT_THUMB_MEDIA_ID", ""))

    schedule_time: str = Field(default_factory=lambda: os.getenv("SCHEDULE_TIME", "08:00"))
    env: str = Field(default_factory=lambda: os.getenv("ENV", "dev"))


config = AppConfig()
