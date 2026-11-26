# -*- coding: utf-8 -*-
"""
实验2 案例2：百度新闻热点要闻爬取（教材 4.3 节，P77）

目标网址：http://www.bspider.top/baidunews/
实现步骤：
    1. requests 发送 GET 请求获取百度新闻首页 HTML 源码，设置编码并捕获网络访问异常；
    2. BeautifulSoup（lxml 解析器）解析网页，按页面结构分别定位
       “热点新闻”（div.hotnews）与“焦点新闻”（ul.focuslistnews）两个区域，
       用 CSS 选择器提取新闻标题与详情页链接；
    3. 去重后保存为 CSV 文件（新闻类型、新闻标题、详情页链接）。

运行方式：
    python src/case2_baidu_news.py
输出文件：
    data/baidunews.csv
"""

import csv
import os
import sys
import time
import unicodedata
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

# 目标网页地址
URL = "http://www.bspider.top/baidunews/"

# 请求头：模拟浏览器访问
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}

# 输出文件路径：<项目根目录>/data/baidunews.csv
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "baidunews.csv")

# CSV 表头
CSV_HEADER = ["序号", "新闻类型", "新闻标题", "详情页链接"]

# 页面结构：CSS 选择器 -> 新闻类型
SECTIONS = [
    (".hotnews li a", "热点新闻"),        # “热点要闻”左侧热点新闻列表
    (".focuslistnews li a", "焦点新闻"),  # “焦点新闻”列表
]


def get_html(url, timeout=10):
    """GET 请求通用函数：返回网页文本，失败时返回 None。"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)  # 发送请求
        r.encoding = r.apparent_encoding                        # 设置编码，避免中文乱码
        r.raise_for_status()                                    # 状态码非 200 抛出异常
        return r.text                                           # 返回网页文本内容
    except requests.exceptions.RequestException as error:
        print(f"[错误] 访问 {url} 失败：{error}")
        return None


def _is_detail_link(href):
    """判断链接是否为真实的新闻详情页（过滤 “#” 等空链接）。"""
    if not href:
        return False
    href = href.strip()
    if href in ("#", "") or href.lower().startswith("javascript:"):
        return False
    return urlparse(href).scheme in ("http", "https")


def parser(html):
    """解析函数：返回 [(新闻类型, 标题, 链接), ...]，按链接和标题去重。"""
    soup = BeautifulSoup(html, "lxml")   # 将 HTML 转换为 soup 对象
    out_list = []                        # 解析结果列表
    seen = set()                         # 用于去重

    for selector, news_type in SECTIONS:
        # CSS 选择器定位区域内的所有 <a> 标签
        for a in soup.select(selector):
            # 二次查找：取 <a> 的文本作为标题，并把换行、连续空格合并为一个空格
            title = " ".join(a.get_text(" ", strip=True).split())
            href = (a.get("href") or "").strip()
            if not title or not _is_detail_link(href):
                continue
            key = (title, href)
            if key in seen:                      # 跳过重复条目
                continue
            seen.add(key)
            out_list.append((news_type, title, href))

    return out_list


def _display_width(text):
    """计算字符串的显示宽度：中文等全角字符按 2 列、其余按 1 列。"""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def _pad(text, width):
    """按显示宽度右侧补空格，使控制台表格对齐。"""
    return text + " " * max(0, width - _display_width(text))


def save_csv(item, path):
    """存储函数：把列表数据写入 CSV 文件（utf-8-sig 编码，Excel 打开不乱码）。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        csv_write = csv.writer(f)
        csv_write.writerow(CSV_HEADER)          # 先写入表头
        for index, (news_type, title, href) in enumerate(item, start=1):
            csv_write.writerow([index, news_type, title, href])


def main():
    """主函数：整合网页获取、网页解析、数据存储三个步骤。"""
    start = time.time()
    print(f"正在抓取：{URL}")
    html = get_html(URL)
    if not html:
        print("网页获取失败，程序退出。")
        sys.exit(1)

    out_list = parser(html)
    if not out_list:
        print("未解析到任何数据，请检查网页结构是否发生变化。")
        sys.exit(1)

    save_csv(out_list, DATA_FILE)

    hot = sum(1 for t, _, _ in out_list if t == "热点新闻")
    focus = len(out_list) - hot
    print(f"解析完成：共获取 {len(out_list)} 条新闻（热点新闻 {hot} 条，焦点新闻 {focus} 条）")
    print(f"数据已保存至：{os.path.abspath(DATA_FILE)}")
    print("-" * 96)
    print(_pad("序号", 6) + _pad("类型", 12) + _pad("标题", 36) + "详情页链接")
    for index, (news_type, title, href) in enumerate(out_list[:12], start=1):
        short_title = title if len(title) <= 16 else title[:16] + "..."
        short_href = href if len(href) <= 40 else href[:40] + "…"
        print(_pad(str(index), 6) + _pad(news_type, 12) + _pad(short_title, 36) + short_href)
    print("-" * 96)
    print(f"耗时：{time.time() - start:.2f} 秒")


if __name__ == "__main__":
    main()
