# -*- coding: utf-8 -*-
"""
实验2 案例1：中国大学排名爬取存储（教材 4.2 节，P73）

目标网址：http://www.bspider.top/gaosan/
实现步骤：
    1. requests 发送 GET 请求获取网页 HTML 源码，设置编码并捕获网络访问异常；
    2. BeautifulSoup（lxml 解析器）解析网页，使用 CSS 选择器 table>tbody>tr
       定位表格行，再对每行二次查找 td 单元格；
    3. 将解析结果保存为 CSV 文件（学校名称、总分、全国排名、星级排名、办学层次）。

运行方式：
    python src/case1_university_ranking.py
输出文件：
    data/school.csv
"""

import csv
import os
import sys
import time
import unicodedata

import requests
from bs4 import BeautifulSoup

# 目标网页地址
URL = "http://www.bspider.top/gaosan/"

# 请求头：模拟浏览器访问，避免部分站点拒绝默认的 python-requests UA
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}

# 输出文件路径：<项目根目录>/data/school.csv
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "school.csv")

# CSV 表头
CSV_HEADER = ["名次", "学校名称", "总分", "全国排名", "星级排名", "办学层次"]


def get_html(url, timeout=10):
    """GET 请求通用函数：返回网页文本，失败时返回 None。"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)  # 发送请求
        r.encoding = r.apparent_encoding                        # 根据内容推测并设置编码，避免中文乱码
        r.raise_for_status()                                    # 状态码不是 200 时抛出异常
        return r.text                                           # 返回网页文本内容
    except requests.exceptions.RequestException as error:
        print(f"[错误] 访问 {url} 失败：{error}")
        return None


def parser(html):
    """解析函数：返回 [[名次, 学校名称, 总分, 全国排名, 星级排名, 办学层次], ...]。"""
    soup = BeautifulSoup(html, "lxml")          # 将 HTML 转换为 soup 对象
    out_list = []                               # 解析结果的列表

    # CSS 选择器定位表格中所有数据行（外层查找）
    for row in soup.select("table > tbody > tr"):
        if "firstRow" in (row.get("class") or []):   # 跳过表头行
            continue
        td_html = row.select("td")                   # 二次查找：取出该行的所有单元格
        if len(td_html) < 6:                         # 容错：列数不足的行直接跳过
            continue
        row_data = [
            td_html[0].get_text(strip=True),         # 名次
            td_html[1].get_text(strip=True),         # 学校名称
            td_html[2].get_text(strip=True),         # 总分
            td_html[3].get_text(strip=True),         # 全国排名
            td_html[4].get_text(strip=True),         # 星级排名
            td_html[5].get_text(strip=True),         # 办学层次
        ]
        out_list.append(row_data)                    # 将解析的每行数据插入输出列表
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
        csv_write.writerow(CSV_HEADER)   # 先写入表头
        csv_write.writerows(item)        # 一次性写入多行数据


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

    print(f"解析完成：共获取 {len(out_list)} 条高校排名记录")
    print(f"数据已保存至：{os.path.abspath(DATA_FILE)}")
    widths = [6, 20, 8, 10, 10, 16]
    header = ["名次", "学校名称", "总分", "全国排名", "星级排名", "办学层次"]
    print("-" * 76)
    print("".join(_pad(h, w) for h, w in zip(header, widths)))
    for row in out_list[:10]:            # 控制台只预览前 10 条
        print("".join(_pad(cell, w) for cell, w in zip(row, widths)))
    print("-" * 76)
    print(f"耗时：{time.time() - start:.2f} 秒")


if __name__ == "__main__":
    main()
