#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2025/9/9 19:34
# @Author  : xinyi
# @File    : test_encode.py
# @Description    :


import requests
from bs4 import BeautifulSoup

PEOPLE_DAILY_HOME = "http://opinion.people.com.cn/GB/223228/index.html"


def fetch_homepage_html(timeout: int = 15) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }

    # 使用 stream=True 获取原始响应内容
    resp = requests.get(PEOPLE_DAILY_HOME, headers=headers, timeout=timeout, stream=True)
    resp.raise_for_status()

    # 手动处理编码
    # 方法1: 尝试从响应头获取编码
    if resp.encoding is None or resp.encoding == 'ISO-8859-1':
        # 方法2: 使用chardet检测编码
        try:
            import chardet
            encoding = chardet.detect(resp.content)['encoding']
            # 方法3: 对于中文网站，常见的是gbk或gb2312编码
            if encoding is None:
                encoding = 'gbk'
        except ImportError:
            # 如果没有安装chardet，默认使用gbk
            encoding = 'gbk'
    else:
        encoding = resp.encoding

    # 使用检测到的编码解码内容
    content = resp.content.decode(encoding, errors='replace')
    return content


# 更简单的方法：直接指定编码
def fetch_homepage_html_simple(timeout: int = 15) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    resp = requests.get(PEOPLE_DAILY_HOME, headers=headers, timeout=timeout)
    resp.raise_for_status()

    # 人民网通常使用gbk编码
    resp.encoding = 'gbk'
    return resp.text


# 使用BeautifulSoup处理编码
def fetch_homepage_html_with_soup(timeout: int = 15):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    resp = requests.get(PEOPLE_DAILY_HOME, headers=headers, timeout=timeout)
    resp.raise_for_status()

    # 使用BeautifulSoup自动检测编码
    soup = BeautifulSoup(resp.content, 'html.parser')

    # 提取标题
    title = soup.title.string if soup.title else "无标题"
    return title, soup.prettify()


# 测试函数
if __name__ == "__main__":
    try:
        # 使用简单方法
        html_content = fetch_homepage_html_simple()
        print("网页标题:", html_content[:500])  # 打印前500个字符

        # 使用BeautifulSoup方法
        title, formatted_html = fetch_homepage_html_with_soup()
        print(f"网页标题: {title}")

    except Exception as e:
        print(f"获取网页内容时出错: {e}")