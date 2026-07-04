# 豆瓣Top250电影爬虫

基于 Scrapy 框架编写的分布式友好型爬虫，自动抓取豆瓣电影Top250榜单的完整信息。

## 功能特性

- **自动分页爬取**：利用 `CrawlSpider` 自动发现并跟进所有分页链接
- **动态代理轮换**：集成站大爷短效代理池，响应式更换被封IP
- **反爬对抗**：
  - 识别 403/418/429/503 等反爬状态码并切换代理重试
  - 处理超时、连接失败、TunnelError 等网络异常并重试
  - 禁用自动重定向避免进入抱歉页面
- **JSONL 持久化**：爬取结果以 JSON Lines 格式实时写入文件
- **分布式友好**：使用字符串形式 callback，支持 scrapy-redis 序列化

## 项目结构

```
douban_top250_spider/
├── Data/
│   └── items.jsonl          # 爬取结果（250条，JSON Lines格式）
├── ProxyPool/
│   ├── __init__.py
│   └── proxy_pool.py        # 站大爷短效代理API封装
├── douban_top250_spider/
│   ├── __init__.py
│   ├── items.py             # Item数据模型定义
│   ├── middlewares.py        # 动态代理中间件
│   ├── pipelines.py          # JSONL文件输出管道
│   ├── settings.py           # Scrapy全局配置
│   └── spiders/
│       ├── __init__.py
│       └── douban_top250_spiders.py  # 爬虫主逻辑
├── run.py                   # 启动入口
└── scrapy.cfg               # Scrapy部署配置
```

## 依赖环境

```bash
pip install scrapy itemadapter requests
```

测试环境：Python 3.x + Scrapy 2.16.0

## 快速开始

```bash
cd /path/to/douban_top250_spider
python run.py
```

或直接使用 scrapy 命令：

```bash
scrapy crawl douban_top250
```

## 爬取字段

| 字段 | 说明 |
|------|------|
| `ZH_CH_title` | 中文标题 |
| `EN_title` | 英文标题 |
| `Other_title` | 其他译名 |
| `rating_num` | 评分（如 "9.7"） |
| `people_rated_num` | 评价人数 |
| `quote` | 经典台词 |

## 输出示例

```json
{"ZH_CH_title": "肖申克的救赎", "EN_title": " The Shawshank Redemption", "Other_title": " 月黑高飞(港) / 刺激1995(台)", "rating_num": "9.7", "people_rated_num": "2836117", "quote": "怯懦囚禁灵魂，希望还你自由。"}
```

## 核心组件

### 1. 爬虫 (spiders/douban_top250_spiders.py)

- 继承自 `CrawlSpider`，通过 `LinkExtractor` 自动发现分页链接
- `parse_start_url` 处理首页，`parse_movie_list` 解析每页25部电影
- XPath 精确定位每个电影块，提取6个字段

### 2. 动态代理中间件 (middlewares.py)

`DynamicProxyMiddleware` 是本项目的核心反爬组件：

```
process_request  → 为每个请求绑定当前代理IP
process_response → 检测到反爬状态码(403/418/429/503)时抛出异常触发重试
process_exception → 网络异常时获取新代理并重新调度请求
```

### 3. 代理池 (ProxyPool/proxy_pool.py)

封装站大爷（zdopen.com）短效代理API：
- `BindIP()` — 绑定终端IP到白名单
- `GetIP()` — 提取一个短效代理IP（1-3分钟存活）
- `GetTodayRequestTotal()` — 查询今日用量
- `ClearBindIP()` — 清除已绑定的终端IP

> ⚠️ 代理API凭证硬编码在 `middlewares.py` 中，使用前请替换为你自己的站大爷 API Key。

### 4. 数据管道 (pipelines.py)

- `open_spider` — 创建 `Data/` 目录并打开 `items.jsonl`
- `process_item` — 将 Item 序列化为 JSON 字符串并追加写入文件
- `close_spider` — 爬虫结束时关闭文件

## 关键配置 (settings.py)

```python
ROBOTSTXT_OBEY = False              # 不遵守 robots.txt
CONCURRENT_REQUESTS_PER_DOMAIN = 1  # 单域名并发1
DOWNLOAD_DELAY = 1                  # 请求间隔1秒
COOKIES_ENABLED = False             # 不启用Cookie
REDIRECT_ENABLED = False            # 禁用自动重定向
DOWNLOAD_TIMEOUT = 15               # 超时15秒
RETRY_ENABLED = True
RETRY_TIMES = 3                     # 重试3次

DOWNLOADER_MIDDLEWARES = {
    'douban_top250_spider.middlewares.DynamicProxyMiddleware': 543,
    'scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware': 750,
}

ITEM_PIPELINES = {
    "douban_top250_spider.pipelines.DoubanTop250SpiderPipeline": 300,
}

FEED_EXPORT_ENCODING = "utf-8"
```

## CrawlSpider 运行机制

```
1. 自动请求 start_urls
2. LinkExtractor 提取页面内所有符合规则的链接
3. follow=True 自动跟进分页链接，加入调度队列
4. 每个分页页面交给 callback="parse_movie_list" 解析
5. 所有电影Item汇入 pipelines 写入文件
```

⚠️ **注意**：不要手动覆盖 `start()` 方法，否则会中断 CrawlSpider 的自动分页链路。

## 数据规模

- 目标：豆瓣Top250电影（10页，每页25部）
- 输出文件：`Data/items.jsonl`，约 48KB
- 完整运行约需 2-3 分钟（包含请求间隔和代理切换）
