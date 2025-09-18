import requests
import ssl

host = 'https://jisunews.market.alicloudapi.com'
path = '/news/channel'
appcode = 'a4b0194b1c834ae4bdddc2e314bb5caf'

url = host + path

headers = {
    'Authorization': 'APPCODE ' + appcode,
    'Content-Type': 'application/json; charset=UTF-8'
}

# 创建会话并禁用SSL验证
session = requests.Session()
session.verify = False

try:
    response = session.get(url, headers=headers)
    response.raise_for_status()  # 如果响应状态码不是200，抛出异常
    print(response.text)
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")