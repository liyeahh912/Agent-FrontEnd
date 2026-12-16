#!/usr/bin/env python3
"""
会话级RAG缓存智能Agent主类
整合所有模块：意图检测、专家LLM、知识池管理、工具管理等
"""

import os
import sys
import time
import uuid
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# 导入模块
try:
    from knowledge_pool_manager import KnowledgePoolManager
    from intent_detector import IntentDetector
    from expert_llm import ExpertLLM
    from tool_manager import ToolManager
    from visualization_tools import VisualizationTools
    from data_collection_tools import DataCollectionTools
except ImportError:
    # 如果相对导入失败，尝试绝对导入
    from modules.knowledge_pool_manager import KnowledgePoolManager
    from modules.intent_detector import IntentDetector
    from modules.expert_llm import ExpertLLM
    from modules.tool_manager import ToolManager
    from modules.visualization_tools import VisualizationTools
    from modules.data_collection_tools import DataCollectionTools


class SessionRAGAgent:
    """会话级RAG缓存智能Agent（模块化版本）"""
    
    def __init__(self, openai_api_key: str = None, openai_base_url: str = None, openai_model_name: str = "qwen3.5-plus"):
        # 初始化OpenAI客户端
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=openai_api_key or os.getenv("OPENAI_API_KEY"),
                base_url=openai_base_url or os.getenv("OPENAI_BASE_URL")
            )
            print("✅ OpenAI客户端初始化成功")
        except ImportError:
            print("❌ 无法导入OpenAI客户端")
            self.client = None
        
        # 初始化各个模块
        self.knowledge_pool = KnowledgePoolManager()
        self.intent_detector = IntentDetector(self.client, openai_model_name) if self.client else None
        self.expert_llm = ExpertLLM(self.client, openai_model_name) if self.client else None
        self.tool_manager = ToolManager()
        self.visualization_tools = VisualizationTools()
        self.data_collection_tools = DataCollectionTools()
        
        # 会话状态
        self.session_cache = {}  # 会话ID -> 已加载的库
        self.history = {}  # 会话ID -> 对话历史
        
        # 设置query_knowledge_base工具函数
        self.tool_manager.set_query_knowledge_base_function(self._query_knowledge_base)
        
        # 从知识库加载工具定义
        self.tool_manager.load_tools_from_knowledge_bases(self.knowledge_pool)
        
        print(f"📊 知识池统计: 加载了 {len(self.knowledge_pool.get_all_kb_names())} 个知识库")
        print(f"🛠️  工具统计: 加载了 {len(self.tool_manager.get_all_tools())} 个工具")
    
    def _query_knowledge_base(self, kb_name: str, query: str) -> str:
        """查询知识库"""
        documents = self.knowledge_pool.get_kb_documents(kb_name)
        if not documents:
            return f"📚 知识库 '{kb_name}' 为空或不存在"
        
        # 智能关键词匹配
        results = []
        query_lower = query.lower()
        
        # 提取查询中的关键词（过滤掉停用词）
        stop_words = {"的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好", "自己", "这"}
        query_words = query_lower.split()
        query_keywords = set([word for word in query_words if word not in stop_words and len(word) > 1])
        
        # 为每个知识库添加特定的匹配规则
        kb_specific_rules = {
            "finance": {
                "keywords": ["营收", "利润", "现金流", "资产", "负债", "季度", "q3", "净利润率", "收入", "盈利"],
                "boost_score": 2
            },
            "hr": {
                "keywords": ["年假", "假期", "休假", "政策", "员工", "福利", "人力", "hr"],
                "boost_score": 2
            },
            "tech": {
                "keywords": ["数据库", "支持", "技术栈", "postgresql", "mysql", "mongodb", "redis", "elasticsearch"],
                "boost_score": 2
            },
            "market_data": {
                "keywords": ["价格", "波动", "范围", "日前", "电力市场", "mwh", "成交量", "趋势", "可视化", "图表"],
                "boost_score": 3  # 可视化相关关键词额外加分
            },
            "trading_strategy": {
                "keywords": ["策略", "报价", "5段", "价格段", "报量", "交易", "风险"],
                "boost_score": 2
            },
            "settlement": {
                "keywords": ["盈亏", "计算", "每日", "绩效", "风险", "指标", "结算", "复盘"],
                "boost_score": 2
            },
            "data_collection_preprocessing": {
                "keywords": ["数据采集", "数据预处理", "爬虫", "网页爬取", "api", "文件上传", "ftp", "sftp", "数据清洗", "特征工程", "数据验证", "数据质量", "标准化", "格式转换", "fetch", "process", "query", "validate", "report"],
                "boost_score": 3  # 数据采集相关关键词额外加分
            }
        }
        
        for item in documents:
            item_lower = item.lower()
            score = 0
            
            # 1. 直接关键词匹配
            for keyword in query_keywords:
                if keyword in item_lower:
                    # 关键词越长，匹配分数越高
                    score += len(keyword) * 2
            
            # 2. 知识库特定规则匹配
            if kb_name in kb_specific_rules:
                rules = kb_specific_rules[kb_name]
                for keyword in rules["keywords"]:
                    if keyword in query_lower or keyword in item_lower:
                        score += rules["boost_score"]
            
            # 3. 部分匹配（针对中文复合词）
            for keyword in query_keywords:
                if len(keyword) >= 2:
                    # 检查是否包含关键词的任意连续子串
                    for i in range(len(item_lower) - 1):
                        for j in range(i + 2, min(i + len(keyword) + 2, len(item_lower) + 1)):
                            substring = item_lower[i:j]
                            if substring in keyword or keyword in substring:
                                score += 1
            
            if score > 0:
                results.append((score, item))
        
        # 按分数排序
        results.sort(key=lambda x: x[0], reverse=True)
        
        if results:
            # 只取前3个最相关的结果
            top_results = [item for _, item in results[:3]]
            return f"📚 从 {kb_name} 知识库找到 {len(top_results)} 条相关信息：\n" + "\n".join([f"- {r}" for r in top_results])
        else:
            # 如果没有找到，返回知识库的前几条信息作为示例
            sample_items = documents[:2]
            return f"📚 在 {kb_name} 知识库中没有找到直接相关信息，以下是该知识库的示例内容：\n" + "\n".join([f"- {item}" for item in sample_items])
    
    def process_query(self, query: str, session_id: str = None) -> Dict[str, Any]:
        """处理用户查询"""
        try:
            if session_id is None:
                session_id = str(uuid.uuid4())[:8]
        except Exception as e:
            print(f"❌ UUID生成错误: {e}")
            import traceback
            traceback.print_exc()
            session_id = f"session_{int(time.time())}"
        
        print(f"\n{'='*60}")
        print(f"📨 处理查询 (会话: {session_id}): {query}")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        # 1. 检测意图
        required_libraries = []
        if self.intent_detector:
            required_libraries = self.intent_detector.detect_intent(query)
        else:
            # 如果没有意图检测器，使用关键词匹配
            required_libraries = self._fallback_keyword_intent_detection(query)
        
        # 2. 更新会话缓存
        if session_id not in self.session_cache:
            self.session_cache[session_id] = []
        
        current_loaded = self.session_cache[session_id]
        
        # 释放不需要的库
        to_release = [lib for lib in current_loaded if lib not in required_libraries]
        for lib in to_release:
            if lib in current_loaded:
                current_loaded.remove(lib)
                print(f"🗑️  释放知识库: {lib}")
        
        # 加载需要的库
        for lib in required_libraries:
            if lib not in current_loaded:
                current_loaded.append(lib)
                print(f"📚 加载知识库: {lib}")
        
        self.session_cache[session_id] = current_loaded
        
        # 3. 查询知识库
        kb_context = ""
        tool_calls_count = 0
        
        for lib in current_loaded:
            kb_result = self._query_knowledge_base(lib, query)
            if "找到" in kb_result:
                tool_calls_count += 1
            kb_context += f"\n{lib}知识库:\n{kb_result}\n"
        
        # 4. 确定可用工具
        available_tools = []
        if "market_data" in current_loaded:
            # 如果market_data知识库被激活，提供可视化工具
            available_tools = ["visualize_price_trend", "visualize_volume_trend", "generate_market_report"]
        
        if "data_collection_preprocessing" in current_loaded:
            # 如果data_collection_preprocessing知识库被激活，提供数据采集工具
            data_tools = ["fetch_data", "process_data", "query_data", "validate_data_quality", "generate_data_report", "transform_data_format"]
            available_tools.extend(data_tools)
            available_tools = list(set(available_tools))  # 去重
        
        # 5. 调用专家LLM（带工具支持）
        if self.expert_llm:
            answer = self.expert_llm.call_llm_with_tools(
                query, 
                kb_context, 
                available_tools,
                self.tool_manager.get_all_tools()
            )
        else:
            answer = "LLM客户端未初始化，无法处理查询"
        
        # 6. 更新历史
        if session_id not in self.history:
            self.history[session_id] = []
        
        self.history[session_id].append({
            "user": query,
            "assistant": answer,
            "timestamp": datetime.now().isoformat()
        })
        
        processing_time = time.time() - start_time
        
        # 构建响应
        response = {
            "session_id": session_id,
            "query": query,
            "answer": answer,
            "processing_time": f"{processing_time:.2f}秒",
            "loaded_libraries": current_loaded,
            "tool_calls_count": tool_calls_count + (1 if available_tools and any(tool in query.lower() for tool in ["可视化", "图表", "图形", "报告"]) else 0),
            "available_tools": available_tools,
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"✅ 处理完成: {processing_time:.2f}秒")
        print(f"📊 结果: 加载了 {len(current_loaded)} 个库，调用了 {response['tool_calls_count']} 个工具")
        if available_tools:
            print(f"🛠️  可用工具: {', '.join(available_tools)}")
        print(f"{'='*60}")
        
        return response
    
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
    
    def get_session_history(self, session_id: str) -> List[Dict[str, str]]:
        """获取会话历史"""
        return self.history.get(session_id, [])
    
    def clear_session_cache(self, session_id: str = None):
        """清除会话缓存"""
        if session_id:
            if session_id in self.session_cache:
                del self.session_cache[session_id]
            if session_id in self.history:
                del self.history[session_id]
            print(f"🧹 已清除会话 {session_id} 的缓存")
        else:
            self.session_cache.clear()
            self.history.clear()
            print("🧹 已清除所有会话缓存")
    
    def list_available_knowledge_bases(self):
        """列出可用知识库"""
        self.knowledge_pool.list_knowledge_bases()
    
    def list_available_tools(self):
        """列出可用工具"""
        self.tool_manager.list_tools()
