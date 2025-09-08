# AutoNewsAgent

Python + LangGraph 自动获取人民日报每日新闻，使用 DeepSeek 生成简报+解读，发布到微信公众号草稿。

## 快速开始
1. 复制 `.env.example` 为 `.env` 并填入密钥
2. `pip install -r requirements.txt`
3. `python -m src.main`

## 说明
- 数据源：人民日报官网
- 频率：每天 08:00（可配置）
- 发布：微信公众号草稿（人工审核）
