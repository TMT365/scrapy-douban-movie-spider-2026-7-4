# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class DoubanTop250SpiderItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    ZH_CH_title=scrapy.Field()
    EN_title=scrapy.Field()
    Other_title=scrapy.Field()
    rating_num=scrapy.Field()
    people_rated_num=scrapy.Field()
    quote=scrapy.Field()
