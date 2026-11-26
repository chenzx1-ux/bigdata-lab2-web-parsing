# 大数据采集与处理 · 实验2 网页解析

基于 `requests` + `BeautifulSoup`（`lxml` 解析器）的两个网页爬取案例：

| 案例 | 内容 | 目标网址 | 输出 |
| --- | --- | --- | --- |
| 案例1 | 中国大学排名爬取存储（教材 4.2 节 P73） | <http://www.bspider.top/gaosan/> | `data/school.csv`（820 条） |
| 案例2 | 百度新闻热点要闻爬取（教材 4.3 节 P77） | <http://www.bspider.top/baidunews/> | `data/baidunews.csv`（127 条） |

- 课程：大数据采集与处理
- 班级：软件1242　姓名：陈钟翔
- 运行环境：Windows 10/11 + Python 3.x

## 目录结构

```
bigdata-lab2-web-parsing/
├── README.md
├── requirements.txt
├── src/
│   ├── case1_university_ranking.py   # 案例1：中国大学排名爬取
│   └── case2_baidu_news.py           # 案例2：百度新闻热点要闻爬取
└── data/
    ├── school.csv                    # 案例1 运行后生成
    └── baidunews.csv                 # 案例2 运行后生成
```

## 环境准备

```bash
pip install -r requirements.txt
```

## 运行方式

```bash
python src/case1_university_ranking.py
python src/case2_baidu_news.py
```

脚本会在控制台打印抓取进度与结果预览，并把数据写入 `data/` 目录（目录不存在时自动创建）。

## 案例1：中国大学排名爬取

**任务**：抓取“高三网”中国大学排名一览表，字段包括学校名称、总分、全国排名、星级排名、办学层次，保存为 CSV。

**页面分析**：排名数据位于 `table > tbody` 中，每个 `tr` 为一行、每个 `td` 为一个单元格。
先用 CSS 选择器 `table > tbody > tr` 取出全部数据行（外层查找），再对每行 `select("td")` 二次查找单元格：

```python
for row in soup.select("table > tbody > tr"):
    td_html = row.select("td")
    row_data = [td.get_text(strip=True) for td in td_html]
```

**实现要点**：

1. `get_html()`：`requests.get()` 携带 `User-Agent` 请求头，`r.encoding = r.apparent_encoding` 解决中文乱码，
   `r.raise_for_status()` 校验状态码，`try/except requests.exceptions.RequestException` 捕获超时、连接失败等异常；
2. `parser()`：`BeautifulSoup(html, "lxml")` 解析，跳过 `class="firstRow"` 表头行，按列序提取 6 个字段；
3. `save_csv()`：`open(..., "w", newline="", encoding="utf-8-sig")` + `csv.writer`，`utf-8-sig` 带 BOM，Excel 直接打开不乱码；
4. `main()`：串联“获取 → 解析 → 存储”三个步骤。

**运行结果**：

```
正在抓取：http://www.bspider.top/gaosan/
解析完成：共获取 820 条高校排名记录
数据已保存至：...\data\school.csv
----------------------------------------------------------------------------
名次  学校名称            总分    全国排名  星级排名  办学层次
1     北京大学            100     1         8★        世界一流大学
2     清华大学            99.81   2         8★        世界一流大学
3     浙江大学            80.72   4         8★        世界一流大学
4     复旦大学            79.75   3         8★        世界一流大学
5     南京大学            76.85   5         8★        世界一流大学
6     上海交通大学        76.09   6         8★        世界一流大学
7     武汉大学            75.75   10        7★        世界知名高水平大学
8     中国人民大学        73.75   9         8★        世界一流大学
9     中国科学技术大学    73.36   8         8★        世界一流大学
10    吉林大学            72.26   19        7★        世界知名高水平大学
----------------------------------------------------------------------------
耗时：1.59 秒
```

CSV 共 821 行（1 行表头 + 820 行数据），文件编码 UTF-8 with BOM。

## 案例2：百度新闻热点要闻爬取

**任务**：抓取百度新闻首页“热点要闻”中的新闻标题及详情页链接，保存为 CSV。

**页面分析**：“热点要闻”模块由两部分组成——

- 热点新闻：`div.hotnews` 内的 `li > a`；
- 焦点新闻：`ul.focuslistnews` 内的 `li > a`。

对应 CSS 选择器为 `.hotnews li a` 与 `.focuslistnews li a`。部分条目的 `href` 为 `#`（无详情页），
需要过滤；同一标题可能重复出现，按“标题 + 链接”去重。

**实现要点**：

1. 复用 `get_html()` 的请求、编码与异常处理逻辑；
2. `parser()` 遍历两种结构，`a.get_text(" ", strip=True)` 取标题并把换行合并为空格，
   `urlparse(href).scheme` 判断是否为真实 http(s) 链接，`set` 去重；
3. CSV 字段为：序号、新闻类型、新闻标题、详情页链接。

**运行结果**：

```
正在抓取：http://www.bspider.top/baidunews/
解析完成：共获取 127 条新闻（热点新闻 5 条，焦点新闻 122 条）
数据已保存至：...\data\baidunews.csv
----------------------------------------------------------------------------------------------------
序号  类型        标题                                        详情页链接
1     热点新闻    焦点访谈：领航 命运与共勇担当               https://news.cctv.com/2021/08/06/ARTIaTlQy24X3APMpJq1zp1N210806.shtml
2     热点新闻    潮评 | 疫情当前，没有旁观者                 http://opinion.zjol.com.cn/cp/sptt/202108/t20210805_22914943.shtml
3     热点新闻    新华国际时评：美政客“名言”背后的伪善        http://www.xinhuanet.com/world/2021-08/06/c_1127736692.htm
4     热点新闻    专题                                        https://mbd.baidu.com/newspage/data/mdpage?tag=8&id=7682
5     热点新闻    美国敲诈中国 将世界引向深渊                 http://baijiahao.baidu.com/s?id=1707294448173037465
6     焦点新闻    王者之师！中国乒乓球男团夺冠                http://baijiahao.baidu.com/s?id=1707348509376515685
7     焦点新闻    第37金！皮划艇-徐诗晓/孙梦雅500米...        https://baijiahao.baidu.com/s?id=1707401850622040104&wfr=content
...
----------------------------------------------------------------------------------------------------
耗时：1.54 秒
```

## 关键知识点

- `requests` 发送 GET 请求、`timeout` 超时设置、`raise_for_status()`、`apparent_encoding` 自动识别编码；
- `BeautifulSoup(html, "lxml")` 解析 HTML，`select()` 使用 CSS 选择器定位元素；
- **外层查找 + 二次查找**：先定位数据行 `table > tbody > tr`，再逐行定位单元格 `td`；
- `csv` 模块写文件：`newline=""` 避免 Windows 下产生空行，`utf-8-sig` 兼容 Excel；
- 异常处理：网络请求异常统一捕获，避免程序直接崩溃。

## 说明

- 目标站点 `www.bspider.top` 为课程教学用镜像，页面数据为固定快照（2021 年数据），仅用于课程实验；
- 若网站页面结构发生变化，需要相应调整 CSS 选择器；
- 本项目仅用于课程学习，请勿用于商业用途或高频抓取。
