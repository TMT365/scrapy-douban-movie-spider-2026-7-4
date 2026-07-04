# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import json,os

class DoubanTop250SpiderPipeline:
    def open_spider(self):
        dir_path="../Data"
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        self.file=open("../Data/items.jsonl","w",encoding="utf-8")

    def process_item(self, item, spider):
        line = json.dumps(ItemAdapter(item).asdict(),ensure_ascii=False)+"\n"
        self.file.write(line)
        return item

    def close_spider(self):
        self.file.close()
