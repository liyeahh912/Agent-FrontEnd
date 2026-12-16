#!/usr/bin/env python3
"""
意图检测器模块
LLM驱动的智能意图检测，负责识别用户意图并返回相关知识库
"""

import os
from typing import List
from openai import OpenAI


class IntentDetector:
    """意图检测器 - LLM驱动的智能意图检测模块"""
    
    def __init__(self, client: OpenAI, model_name: str = "qwen3.5-plus"):
        self.client = client
        self.model_name = model_name
        
        # 知识库描述
        self.library_descriptions = {
            "finance": "财务数据，包括营收、利润、现金流、资产、负债等财务信息",
            "hr": "人力资源政策，如年假、远程办公、绩效考核、培训、福利待遇等人力资源信息",
            "tech": "技术文档，包含编程语言、框架、数据库、部署、监控等技术信息",
            "market_data": "电力市场数据，包括价格、成交量、趋势分析等市场信息",
            "trading_strategy": "交易策略文档，包括报价策略、报量策略、风险控制等交易信息",
            "settlement": "结算与复盘数据，包括盈亏计算、绩效分析、风险指标等结算信息",
            "data_collection_preprocessing": "数据采集与预处理模块，支持网页爬虫、API调用、文件上传、FTP/SFTP等多种数据源，提供数据清洗、特征工程、数据存储和标准化输出功能",
        }
    
    def detect_intent(self, query: str) -> List[str]:
        """LLM驱动的智能意图检测"""
        if not self.client:
            print("⚠️  LLM客户端未初始化，使用关键词匹配作为回退")
            return self._fallback_keyword_intent_detection(query)
        
        try:
            # 构建意图检测提示词
            system_prompt = """你是一个意图检测模块的LUM（LangGraph框架）

角色：你是一个意图检测模块的LUM

任务：你的任务是根据用户的提问和命令，识别出用户的意图，并检索知识库中能找到所需资源的RAG库。

上下文：你所找到的RAG库是要在接到另一个LUM上让它成为相应的专家的。

可用知识库：
1. finance - 财务数据，包括营收、利润、现金流、资产、负债等财务信息
2. hr - 人力资源政策，如年假、远程办公、绩效考核、培训、福利待遇等人力资源信息
3. tech - 技术文档，包含编程语言、框架、数据库、部署、监控等技术信息
4. market_data - 电力市场数据，包括价格、成交量、趋势分析等市场信息
5. trading_strategy - 交易策略文档，包括报价策略、报量策略、风险控制等交易信息
6. settlement - 结算与复盘数据，包括盈亏计算、绩效分析、风险指标等结算信息
7. data_collection_preprocessing - 数据采集与预处理模块，支持网页爬虫、API调用、文件上传、FTP/SFTP等多种数据源，提供数据清洗、特征工程、数据存储和标准化输出功能

请分析用户的查询，返回最相关的知识库名称列表。只返回知识库名称，用逗号分隔，不要添加任何解释。

示例：
用户查询："公司去年第三季度营收情况如何？"
返回："finance"

用户查询："请给我可视化一下电力市场价格趋势"
返回："market_data"

用户查询："从天气API采集最近7天的数据"
返回："data_collection_preprocessing"

用户查询："员工年假政策是怎样的？"
返回："hr"

用户查询："技术栈支持哪些数据库？"
返回："tech"

用户查询："5段报价策略的具体价格段是多少？"
返回："trading_strategy"

用户查询："每日盈亏计算基于什么？"
返回："settlement"

用户查询："电力市场日前价格波动范围是多少？"
返回："market_data"

用户查询："生成一份电力市场日报"
返回："market_data"

用户查询："验证数据质量"
返回："data_collection_preprocessing"

如果查询涉及多个领域，可以返回多个知识库，用逗号分隔。"""
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"用户查询：{query}"}
            ]
            
            # 调用LLM进行意图检测
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.1,  # 低温度以获得更确定性的结果
                max_tokens=100
            )
            
            # 解析LLM的响应
            llm_response = response.choices[0].message.content.strip()
            
            # 清理响应，移除可能的标点符号和多余空格
            libraries = []
            for lib in llm_response.split(','):
                lib = lib.strip().lower()
                # 移除可能的句号或其他标点
                lib = lib.rstrip('.').rstrip('。').rstrip('!').rstrip('！').rstrip('?').rstrip('？')
                
                # 验证知识库名称是否有效
                valid_libraries = ["finance", "hr", "tech", "market_data", "trading_strategy", "settlement", "data_collection_preprocessing"]
                if lib in valid_libraries and lib not in libraries:
                    libraries.append(lib)
            
            # 如果LLM没有返回有效结果，使用回退方法
            if not libraries:
                print("⚠️  LLM意图检测未返回有效结果，使用关键词匹配回退")
                return self._fallback_keyword_intent_detection(query)
            
            print(f"🎯 LLM意图检测: 查询='{query}' -> 激活库={libraries}")
            return libraries
            
        except Exception as e:
            print(f"❌ LLM意图检测失败: {e}，使用关键词匹配回退")
            return self._fallback_keyword_intent_detection(query)
    
    def _fallback_keyword_intent_detection(self, query: str) -> List[str]:
        """关键词匹配回退方法"""
        query_lower = query.lower()
        libraries = []

        # 关键词匹配
        if any(word in query_lower for word in ["财务", "营收", "利润", "现金流", "资产", "负债", "季度", "q3", "净利润率"]):
            libraries.append("finance")

        if any(word in query_lower for word in ["人力", "员工", "年假", "远程", "绩效", "培训", "福利", "政策", "hr"]):
            libraries.append("hr")

        if any(word in query_lower for word in ["技术", "编程", "框架", "数据库", "部署", "监控", "支持", "postgresql", "mysql"]):
            libraries.append("tech")

        if any(word in query_lower for word in ["市场", "价格", "成交量", "趋势", "分析", "预测", "电力", "日前", "波动", "可视化", "图表", "图形"]):
            libraries.append("market_data")

        if any(word in query_lower for word in ["策略", "交易", "报价", "报量", "风险", "控制", "5段", "价格段"]):
            libraries.append("trading_strategy")

        if any(word in query_lower for word in ["结算", "盈亏", "绩效", "复盘", "风险指标", "计算", "每日"]):
            libraries.append("settlement")

        # 数据采集与预处理相关关键词
        if any(word in query_lower for word in ["数据采集", "数据预处理", "爬虫", "网页爬取", "api", "文件上传", "ftp", "sftp", "数据清洗", "特征工程", "数据验证", "数据质量", "标准化", "格式转换"]):
            libraries.append("data_collection_preprocessing")

        # 去重
        libraries = list(set(libraries))

        print(f"🎯 关键词回退意图检测: 查询='{query}' -> 激活库={libraries}")
        return libraries
