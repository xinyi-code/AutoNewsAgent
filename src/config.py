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

    # WeChat
    wechat_appid: str = Field(default_factory=lambda: os.getenv("WECHAT_APPID", ""))
    wechat_appsecret: str = Field(default_factory=lambda: os.getenv("WECHAT_APPSECRET", ""))
    wechat_token: str = Field(default_factory=lambda: os.getenv("WECHAT_TOKEN", ""))
    wechat_encoding_aes_key: str = Field(default_factory=lambda: os.getenv("WECHAT_ENCODING_AES_KEY", ""))
    wechat_thumb_media_id: str = Field(default_factory=lambda: os.getenv("WECHAT_THUMB_MEDIA_ID", ""))

    # Filtering & Incremental
    filter_enabled: bool = Field(default_factory=lambda: os.getenv("FILTER_ENABLED", "false").lower() == "true")
    filter_include_keywords: str = Field(default_factory=lambda: os.getenv("FILTER_INCLUDE", ""))
    filter_exclude_keywords: str = Field(default_factory=lambda: os.getenv("FILTER_EXCLUDE", ""))

    incremental_enabled: bool = Field(default_factory=lambda: os.getenv("INCREMENTAL_ENABLED", "true").lower() == "true")
    state_path: str = Field(default_factory=lambda: os.getenv("STATE_PATH", os.path.join("data", "state.json")))

    # Schedule & env
    schedule_time: str = Field(default_factory=lambda: os.getenv("SCHEDULE_TIME", "08:00"))
    env: str = Field(default_factory=lambda: os.getenv("ENV", "dev"))

    appcode : str = Field(default_factory=lambda: os.getenv("APPCODE", ""))


config = AppConfig()
