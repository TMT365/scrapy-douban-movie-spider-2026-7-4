#站大爷短效优质代理（学生版提取IP）
#使用方法：在终端命令行输入----【python3 proxy_pool.py api apikey count adr timespan type】
#必须传入参数：api\apikey\timespan\type\

#URL http://www.zdopen.com/ShortProxy/GetIP/
#api：实例ID；
#akey：实例的akey，由该实例的密码通过16位MD5加密得出；
#count(可选)：提取数量, 不能超过该实例的"单提限量"，默认值等于"单提限量"；
#adr(可选)：ip的地理位置筛选关键词，多关键词以半角逗号隔开，字符串使用UrlEncode编码；
#timespan：IP剩余存活时间，赋值范围为0-5，比如3，表示3-6分钟，注意选择最低存活时间越长，连续提取结果中的IP重复率可能越高；
#type：返回类型，1表示"Text文本"，2表示"XML"，3表示"JSON"

#返回内容的标签或字段类型可在产品管理里通过设置提取格式来定制；
#类型为Text文本的定制标签如下：
#{ip}：ip地址；
#{port}：端口；
#{adr}：地理位置；
#{timeout}：预计剩余存活时间(秒)；
#{cometime}：上线时间(秒)。
#类型为XML或JSON格式的响应字段如下：
#code：错误编号；
#msg：描述信息；
#data：数据体；
#count：代理IP数量；
#proxy_list：代理IP列表；
#ip：ip地址；
#port：端口；
#adr：地理位置；
#timeout：预计剩余存活时间(秒)；
#cometime：上线时间(秒)。

#10001：获取成功；
#12001：akey错误；
#12002：调用频率过快，请至少10秒调用一次；
#12003：参数不完整或有错误；
#12004：该实例不存在或已过期；
#12005：该实例已过期；
#12006：该实例已被冻结或禁用；
#12007：该实例当前授权模式为"终端IP授权"，但尚未绑定使用者终端IP；
#12008：该实例使用额度已经超限；
#12009：该参数条件下当前没有任何代理IP；
#12010：该设备尚未被授权调用本API接口。

#自动内置16位MD5的转换方法
#自动绑定终端IP，并清空上一次的终端IP白名单列表
#

#绑定终端IP URL 	http://www.zdopen.com/ShortProxy/BindIP/
#api：实例ID；
#akey：实例的akey，由该实例的密码通过16位MD5加密得出；
#i：第几个客户端IP，不允许超出允许绑定数量。

#响应为json格式。响应字段如下：
#code: 错误编号；
#msg: 描述信息。

#10001：绑定成功；
#13001：akey错误；
#13002：参数不完整或有错误；
#13003：该实例不存在；
#13004：该实例已过期；
#13005：该实例已被冻结或禁用；
#13006：绑定机位超出允许绑定数量。

#清除绑定的终端 URL http://www.zdopen.com/ShortProxy/ClearBindIP/
#api：实例ID；
#akey：实例的akey，由该实例的密码通过16位MD5加密得出。

#响应为json格式。响应字段如下：
#code: 错误编号；
#msg: 描述信息。

#10001：清除成功；
#13001：akey错误；
#13002：参数不完整或有错误；
#13003：该实例不存在；
#13004：该实例已过期；
#13005：该实例已被冻结或禁用

#获取所有绑定的终端IP URL	http://www.zdopen.com/ShortProxy/GetBindIPList/
#api：实例ID；
#akey：实例的akey，由该实例的密码通过16位MD5加密得出。

#响应为json格式。响应字段如下：
#code: 错误编号；
#msg: 描述信息；
#list: ip列表

#10001：获取成功；
#13001：akey错误；
#13002：参数不完整或有错误；
#13003：该实例不存在；
#13004：该实例已过期；
#13005：该实例已被冻结或禁用；
#13006：当前未绑定任何IP地址。

#获取今日连接消耗总数的API接口  URL http://www.zdopen.com/ShortProxy/GetTodayRequestTotal/
#api：实例ID；
#akey：实例的akey，由该实例的密码通过16位MD5加密得出

#响应为json格式。响应字段如下：
#code: 错误编号；
#msg: 描述信息。

#10001：获取成功；
#14001：akey错误；
#14002：参数不完整或有错误；
#14003：该实例不存在；
#14004：该实例已过期；
#14005：该实例已被冻结或禁用。

import requests
import json
import hashlib

class ProxyPools():
    
    def __init__(self,**kwargs):
        #**kwargs的类型是字典
        try:
            self.__api=kwargs['api']
            self.__apikey=kwargs['apikey']
        except KeyError as e:
            raise ValueError(f"缺少必要参数：{e}") from e
        else:
            self.__encryption()
            
    
    def __encryption(self,encoding="utf-8"):
        #字符串转bytes（哈希只能处理字节）
        data=self.__apikey.encode(encoding)
        #2.创建md5对象并更新数据
        md5_obj=hashlib.md5(data)
        #3.获取16位字节二进制字符串
        self.__MD5_apikey=md5_obj.hexdigest()[8:24]

        return True

    def BindIP(self,i=1):
        url="http://www.zdopen.com/ShortProxy/BindIP/"
        #不用自己手动拼接
        #self.__Bind_IP_Url=f"{url}?api={self.__api}&apikey={self.__MD5_apikey}&i={i}")
        #GET的params方法拼接
        '''
        params={
                "api":self.__api,
                "apikey":self.__MD5_apikey,
                "i":i
            }
        response=requests.get(url,params=params)
        '''
        #POST方法data
        params={
                "api":self.__api,
                "akey":self.__MD5_apikey,
                "i":i
            }
        response=requests.get(url,params=params)
        #看结果编码，是否成功
        content=response.json()
        print(json.dumps(content,indent=4,ensure_ascii=False))
        if content["code"]=="10001" :
            return True
        else:
            return False
    
    def GetIP(self,count=1,adr="",timespan=1,type=3):
        '''获取当个代理IP，而且每次获取都会少一个额度'''

        url="http://www.zdopen.com/ShortProxy/GetIP/"
        params={
                "api":self.__api,
                "akey":self.__MD5_apikey,
                "count":count,
                "timespan":timespan,
                "type":type
            }
        response=requests.get(url,params=params)
        content=response.json()
        
        print(json.dumps(content,indent=4,ensure_ascii=False))
        if content["code"]=="10001" :
            self.__ip=f"http://{content["data"]["proxy_list"][0]["ip"]}:{content["data"]["proxy_list"][0]["port"]}"
            return self.__ip
        else:
            return None
    
    def ClearBindIP(self):
        url="http://www.zdopen.com/ShortProxy/ClearBindIP/"
        params={
                "api":self.__api,
                "akey":self.__MD5_apikey
            }
        response=requests.get(url,params=params)
        content=response.json()
        print(json.dumps(content,indent=4,ensure_ascii=False))
        if content["code"]=="10001" :
            return True
        else:
            return False

    def GetBindIPList(self):
        url="http://www.zdopen.com/ShortProxy/GetBindIPList/"
        params={
                "api":self.__api,
                "akey":self.__MD5_apikey
            }
        response=requests.get(url,params=params)
        content=response.json()
        print(json.dumps(content,indent=4,ensure_ascii=False))

        if content["code"]=="10001":
            self.__BindIPList=content["list"][:]
            return self.__BindIPList
        else:
            return None
    
    def GetTodayRequestTotal(self):
        url="http://www.zdopen.com/ShortProxy/GetTodayRequestTotal/"
        params={
                "api":self.__api,
                "akey":self.__MD5_apikey
            }
        response=requests.get(url,params=params)
        content=response.json()
        print(json.dumps(content,indent=4,ensure_ascii=False))
    
    def Get_Property(self):
        print ( {
            "api":self.__api,
            "akey":self.__MD5_apikey,
        })
    
        
if __name__=="__main__":
    test=ProxyPools(api="202607021622125083",apikey="42784249")
    test.Get_Property()
    test.GetBindIPList()
    test.ClearBindIP()
    test.BindIP()
    #test.GetIP()
    test.GetTodayRequestTotal()
