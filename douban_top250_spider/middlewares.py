# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html

from scrapy import signals

# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
# middlewares.py
from scrapy.exceptions import IgnoreRequest
from twisted.internet.error import TimeoutError, ConnectionRefusedError, ConnectError
from scrapy.core.downloader.handlers.http11 import TunnelError
from ProxyPool.proxy_pool import ProxyPools

class DoubanTop250SpiderSpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    async def process_start(self, start):
        # Called with an async iterator over the spider start() method or the
        # matching method of an earlier spider middleware.
        async for item_or_request in start:
            yield item_or_request

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class DoubanTop250SpiderDownloaderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.

        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)

#动态代理
class DynamicProxyMiddleware:

    def __init__(self):
        #self.__Proxypool=ProxyPools(api="202607031222065489",apikey="c5m6kbmv")
        self.__Proxypool=ProxyPools(api="202607021622125083",apikey="42784249")
        self.__Proxypool.BindIP()
        print(f"✅ 动态代理中间件启动,已绑定终端白名单：{self.__Proxypool.GetBindIPList()}")
        self.Get()

    def Get(self):
        self.__proxy=self.__Proxypool.GetIP()
        self.__Proxypool.GetTodayRequestTotal()

    def process_request(self,request,spider):

        if self.__proxy:
            request.meta['proxy']=self.__proxy
            spider.logger.info(f"\n[\n🚀 请求 {request.url} \n使用代理: {self.__proxy}\n]\n")
        else:
            spider.logger.warning("代理池无可用IP，放弃本次请求，避免裸IP直连")
            # 抛出异常，直接丢弃请求，不会裸IP访问
            raise IgnoreRequest("无有效代理，终止该请求")
        return None

    def process_response(self,request,response,spider):
        """处理响应：如果触发反爬，抛出异常进入重试流程"""
        if response.status in [403,418,429,503]:

            spider.logger.warning(f"代理 {request.meta.get('proxy')} 触发反爬 (状态码: {response.status})，准备剔除并重试")

            raise IgnoreRequest(f"代理触发反爬，状态码: {response.status}")

        return response

    def process_exception(self, request, exception, spider):
        """
        3. 处理异常（超时、连接失败、代理拒绝）：这是“动态IP失效”最常见的场景
        """
        # 只有当异常是网络连接类问题时，才换代理重试
        if isinstance(exception, (TimeoutError, ConnectionError, TunnelError)) or "Proxy" in str(exception) or "Timeout" in str(exception):
            
            spider.logger.warning(f"\n[\n⛔ 代理 {request.meta.get('proxy')} \n连接失效 (异常: {type(exception).__name__})，剔除并重试\n]\n")
            
            # 【核心逻辑】返回一个新的 Request，让 Scrapy 重新调度
            # 当重试时，会再次进入 process_request，自动拿到一个新代理
            self.Get()
            new_request = request.copy()
            new_request.dont_filter = True  # 必须加这句，否则重试的URL会被去重过滤器过滤掉！

            return new_request
        
        # 如果是其他异常，暂时不处理，交给Scrapy默认逻辑
        return None
