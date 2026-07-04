import scrapy
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor
import json
from ..items import DoubanTop250SpiderItem as DbItem

class douban_top250_spider(CrawlSpider):
    name="douban_top250"
    allowed_domains=["movie.douban.com"]
    # 当然可用写
    start_urls=["https://movie.douban.com/top250?start=0&filter="]
    
    rules=[
            #CrawlSpider的Rule中的callback是不会处理start_urls的，需要使用自带的回调方法----parse_start_url(self,response)
            Rule(LinkExtractor(restrict_xpaths="//div[@class='paginator']/span[@class='next']/a",allow=(r'\?start=\d+&filter=',)),callback="parse_movie_list",follow=True)

        ]
    #**CrawlSpider 运行流程**
    #1. 自动请求 `start_urls`；
    #2. 拿到 response 后，先执行所有 `LinkExtractor` 提取页面内符合规则的链接；
    #3. 把提取到的分页链接入调度队列，自动跟进（`follow=True`）；
    #4. 页面数据交给 `callback="parse"` 解析。
    #2. 你手动写 `async start` + `yield Request(callback=self.parse)` 会直接跳过**第 2 步提取分页链接**，所以永远不会抓下一页。
    #3. `callback="parse"` 字符串写法是兼容 scrapy-redis 的规范，和分页失效无关，但必须配合框架原生启动逻辑才能生效。
    
    #CrawlSpider 正确用法：**不要手动 yield Request**，框架自动根据 start_urls 发起请求、自动走 Rule；手动指定 callback 会切断自动分页链路。

    #使用显示重写async def start(self) 会导致原有的CrawlSpider逻辑被中止

    """
    async def start(self):
        #async def start(self) 
        #def start_request(self)
        url="https://movie.douban.com/top250?start=0&filter="
        '''
            如果你用 scrapy-redis 做分布式：
            `callback=self.parse` ❌ 报错，无法序列化保存请求到 redis
            `callback="parse"` ✅ 正常，字符串可以序列化存储
        '''
        yield scrapy.Request(url,callback=self.parse)
   """ 
    def parse_start_url(self,response):
        """处理 start_urls 页面 """
        return self.parse_movie_list(response)

    def parse_movie_list(self,response):
        print("页面HTML长度：", len(response.text))
        print("匹配电影数量：", len(response.xpath("//ol/li/div[@class='item']")))
        for item_div in response.xpath("//ol/li/div[@class='item']"):

            item=DbItem()

            item["ZH_CH_title"]=item_div.xpath("./div[@class='info']/div[@class='hd']/a/span[@class='title'][1]/text()").get(default="Non-exist").strip()
            item["EN_title"]=item_div.xpath("./div[@class='info']/div[@class='hd']/a/span[@class='title'][2]/text()").get(default="Non-exist").replace('\xa0',' ').strip(' /')
            item["Other_title"]=item_div.xpath("./div[@class='info']/div[@class='hd']/a/span[@class='other']/text()").get(default="Non-exist").replace('\xa0',' ').strip(' /')

            item["rating_num"]=item_div.xpath("./div[@class='info']/div[@class='bd']/div/span[@class='rating_num']/text()").get(default="Non-exist").strip()
            #people_rated_num=response.xpath("//div[@class='bd']/div/span[last()]/text()").re(r"^\d+")
            item["people_rated_num"] = item_div.xpath('./div[@class="info"]/div[@class="bd"]/div/span[contains(text(),"人评价")]/text()').re_first(r"\d+") or "0"

            item["quote"]=item_div.xpath("./div[@class='info']/div[@class='bd']/p[@class='quote']/span/text()").get(default="Non-exist").strip()
            """
            movie_dict={
                    "ZH_CH_title":ZH_CH_title,
                    "EN_title":EN_title,
                    "Other_title":Other_title,
                    "rating_num":rating_num,
                    "people_rated_num":people_rated_num,
                    "quote":quote
                }

            json_dict=json.dumps(movie_dict,indent=4,ensure_ascii=False)
            """
            yield item
