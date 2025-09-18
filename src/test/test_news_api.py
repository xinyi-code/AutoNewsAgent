#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2025/9/9 19:58
# @Author  : xinyi
# @File    : test_news_api.py
# @Description    :

import requests

host = 'https://jisunews.market.alicloudapi.com'
path = '/news/get'
appcode = 'a4b0194b1c834ae4bdddc2e314bb5caf'
querys = 'channel=%E5%A4%B4%E6%9D%A1&num=10&start=0'
url = host + path + '?' + querys
print(f"url: {url}")

headers = {
    'Authorization': 'APPCODE ' + appcode,
    'Content-Type': 'application/json; charset=UTF-8'
}

try:
    # 发送GET请求，禁用SSL验证
    response = requests.get(url, headers=headers, verify=False)
    response.raise_for_status()  # 如果响应状态码不是200，抛出异常
    print(response.text)
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(f"Response content: {e.response.text}")